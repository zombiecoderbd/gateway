#!/bin/bash

# LLM API Gateway Uninstall Script
# This script removes the LLM API Gateway installation

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
INSTALL_DIR="/opt/llm-api-gateway"
SERVICE_USER="llm-gateway"

# Helper functions
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   print_error "This script must be run as root (use sudo)"
   exit 1
fi

# Confirm uninstallation
confirm_uninstall() {
    echo "========================================"
    echo "LLM API Gateway Uninstall Script"
    echo "========================================"
    echo ""
    print_warning "This will completely remove the LLM API Gateway installation."
    print_warning "All data, configurations, and services will be removed."
    echo ""
    read -p "Are you sure you want to continue? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_info "Uninstallation cancelled."
        exit 0
    fi
}

# Stop services
stop_services() {
    print_info "Stopping services..."
    
    # Stop and disable services
    systemctl stop llm-gateway 2>/dev/null || true
    systemctl stop llamacpp-server 2>/dev/null || true
    systemctl stop ollama 2>/dev/null || true
    
    systemctl disable llm-gateway 2>/dev/null || true
    systemctl disable llamacpp-server 2>/dev/null || true
    systemctl disable ollama 2>/dev/null || true
    
    print_success "Services stopped"
}

# Remove systemd services
remove_systemd_services() {
    print_info "Removing systemd services..."
    
    # Remove service files
    rm -f /etc/systemd/system/llm-gateway.service
    rm -f /etc/systemd/system/llamacpp-server.service
    
    # Reload systemd
    systemctl daemon-reload
    
    print_success "Systemd services removed"
}

# Remove management scripts
remove_management_scripts() {
    print_info "Removing management scripts..."
    
    rm -f /usr/local/bin/llm-gateway-start
    rm -f /usr/local/bin/llm-gateway-stop
    rm -f /usr/local/bin/llm-gateway-status
    rm -f /usr/local/bin/llm-gateway-restart
    
    print_success "Management scripts removed"
}

# Remove installation directory
remove_installation() {
    print_info "Removing installation directory..."
    
    if [ -d "$INSTALL_DIR" ]; then
        rm -rf "$INSTALL_DIR"
        print_success "Installation directory removed"
    else
        print_warning "Installation directory not found"
    fi
}

# Remove service user
remove_service_user() {
    print_info "Removing service user..."
    
    if id "$SERVICE_USER" &>/dev/null; then
        userdel -r "$SERVICE_USER" 2>/dev/null || true
        print_success "Service user removed"
    else
        print_warning "Service user not found"
    fi
}

# Remove log directory
remove_log_directory() {
    print_info "Removing log directory..."
    
    if [ -d "/var/log/llm-gateway" ]; then
        rm -rf "/var/log/llm-gateway"
        print_success "Log directory removed"
    else
        print_warning "Log directory not found"
    fi
}

# Remove models directory
remove_models_directory() {
    print_info "Removing models directory..."
    
    if [ -d "/opt/llm-models" ]; then
        rm -rf "/opt/llm-models"
        print_success "Models directory removed"
    else
        print_warning "Models directory not found"
    fi
}

# Remove database (optional)
remove_database() {
    echo ""
    read -p "Do you want to remove the database? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Removing database..."
        
        # Drop database and user
        sudo -u postgres psql << EOF
DROP DATABASE IF EXISTS llm_db;
DROP USER IF EXISTS llm_user;
\q
EOF
        
        print_success "Database removed"
    else
        print_info "Database not removed"
    fi
}

# Remove Ollama (optional)
remove_ollama() {
    echo ""
    read -p "Do you want to remove Ollama? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Removing Ollama..."
        
        # Stop Ollama service
        systemctl stop ollama 2>/dev/null || true
        systemctl disable ollama 2>/dev/null || true
        
        # Remove Ollama
        if command -v ollama &> /dev/null; then
            rm -f /usr/local/bin/ollama
            rm -rf /usr/local/share/ollama
            rm -rf $HOME/.ollama
        fi
        
        print_success "Ollama removed"
    else
        print_info "Ollama not removed"
    fi
}

# Remove firewall rules (optional)
remove_firewall_rules() {
    echo ""
    read -p "Do you want to remove firewall rules? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        print_info "Removing firewall rules..."
        
        if command -v ufw &> /dev/null; then
            # Ubuntu/Debian
            ufw delete allow 3000/tcp 2>/dev/null || true
            ufw delete allow 8080/tcp 2>/dev/null || true
            ufw delete allow 11434/tcp 2>/dev/null || true
        elif command -v firewall-cmd &> /dev/null; then
            # CentOS/RHEL
            firewall-cmd --permanent --remove-port=3000/tcp 2>/dev/null || true
            firewall-cmd --permanent --remove-port=8080/tcp 2>/dev/null || true
            firewall-cmd --permanent --remove-port=11434/tcp 2>/dev/null || true
            firewall-cmd --reload 2>/dev/null || true
        fi
        
        print_success "Firewall rules removed"
    else
        print_info "Firewall rules not removed"
    fi
}

# Clean up remaining files
cleanup_remaining_files() {
    print_info "Cleaning up remaining files..."
    
    # Remove any remaining configuration files
    rm -f /etc/llm-gateway 2>/dev/null || true
    rm -f /etc/default/llm-gateway 2>/dev/null || true
    
    # Remove any remaining systemd files
    rm -f /etc/systemd/system/llm-gateway* 2>/dev/null || true
    systemctl daemon-reload
    
    print_success "Cleanup completed"
}

# Final verification
verify_uninstall() {
    print_info "Verifying uninstallation..."
    
    # Check if services still exist
    if systemctl list-unit-files | grep -q "llm-gateway"; then
        print_warning "Some systemd services may still exist"
    else
        print_success "All systemd services removed"
    fi
    
    # Check if installation directory still exists
    if [ -d "$INSTALL_DIR" ]; then
        print_warning "Installation directory may still exist"
    else
        print_success "Installation directory removed"
    fi
    
    # Check if service user still exists
    if id "$SERVICE_USER" &>/dev/null; then
        print_warning "Service user may still exist"
    else
        print_success "Service user removed"
    fi
}

# Main uninstall function
main() {
    confirm_uninstall
    stop_services
    remove_systemd_services
    remove_management_scripts
    remove_installation
    remove_service_user
    remove_log_directory
    remove_models_directory
    remove_database
    remove_ollama
    remove_firewall_rules
    cleanup_remaining_files
    verify_uninstall
    
    echo ""
    echo "========================================"
    echo "Uninstallation completed!"
    echo "========================================"
    echo ""
    print_info "The LLM API Gateway has been removed from your system."
    print_info "You may want to:"
    print_info "- Remove any remaining backup files in /opt/backups/"
    print_info "- Remove any remaining Python packages if desired"
    print_info "- Remove any remaining Node.js packages if desired"
    echo ""
}

# Run main function
main "$@"