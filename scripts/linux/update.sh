#!/bin/bash

# LLM API Gateway Update Script
# This script updates the LLM API Gateway installation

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

# Check if installation exists
if [ ! -d "$INSTALL_DIR" ]; then
    print_error "Installation directory not found: $INSTALL_DIR"
    print_info "Please run the install script first"
    exit 1
fi

# Backup current installation
backup_installation() {
    print_info "Creating backup of current installation..."
    
    BACKUP_DIR="/opt/backups/llm-gateway-$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$BACKUP_DIR"
    
    # Backup configuration
    cp "$INSTALL_DIR/.env" "$BACKUP_DIR/" 2>/dev/null || true
    cp -r "$INSTALL_DIR/logs" "$BACKUP_DIR/" 2>/dev/null || true
    
    # Backup database
    if command -v pg_dump &> /dev/null; then
        pg_dump -h localhost -U llm_user llm_db > "$BACKUP_DIR/database_backup.sql" 2>/dev/null || true
    fi
    
    print_success "Backup created: $BACKUP_DIR"
}

# Update system packages
update_system_packages() {
    print_info "Updating system packages..."
    
    if command -v apt &> /dev/null; then
        apt update
        apt upgrade -y
    elif command -v dnf &> /dev/null; then
        dnf update -y
    elif command -v yum &> /dev/null; then
        yum update -y
    fi
    
    print_success "System packages updated"
}

# Update Python dependencies
update_python_dependencies() {
    print_info "Updating Python dependencies..."
    
    cd "$INSTALL_DIR"
    sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/pip install --upgrade pip
    sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/pip install -r requirements.txt --upgrade
    sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/pip install -r requirements-llamacpp.txt --upgrade
    
    print_success "Python dependencies updated"
}

# Update Node.js dependencies
update_node_dependencies() {
    print_info "Updating Node.js dependencies..."
    
    cd "$INSTALL_DIR"
    sudo -u $SERVICE_USER npm update
    
    print_success "Node.js dependencies updated"
}

# Update source code
update_source_code() {
    print_info "Updating source code..."
    
    cd "$INSTALL_DIR"
    sudo -u $SERVICE_USER git pull origin main
    
    print_success "Source code updated"
}

# Update Ollama models
update_ollama_models() {
    print_info "Updating Ollama models..."
    
    # Update existing models
    sudo -u $SERVICE_USER ollama pull llama2:latest
    sudo -u $SERVICE_USER ollama pull codellama:latest
    sudo -u $SERVICE_USER ollama pull mistral:latest
    
    print_success "Ollama models updated"
}

# Update llama.cpp
update_llamacpp() {
    print_info "Updating llama.cpp..."
    
    # Rebuild llama.cpp
    cd /tmp
    sudo -u $SERVICE_USER git clone https://github.com/ggerganov/llama.cpp.git
    cd llama.cpp
    
    sudo -u $SERVICE_USER mkdir build
    cd build
    sudo -u $SERVICE_USER cmake .. -DLLAMA_CURL=ON
    sudo -u $SERVICE_USER make -j$(nproc)
    
    # Install to system
    make install
    
    # Clean up
    rm -rf /tmp/llama.cpp
    
    print_success "llama.cpp updated"
}

# Restart services
restart_services() {
    print_info "Restarting services..."
    
    systemctl restart llm-gateway
    systemctl restart llamacpp-server
    
    print_success "Services restarted"
}

# Verify update
verify_update() {
    print_info "Verifying update..."
    
    # Check if services are running
    if systemctl is-active --quiet llm-gateway; then
        print_success "LLM Gateway service is running"
    else
        print_error "LLM Gateway service is not running"
    fi
    
    if systemctl is-active --quiet llamacpp-server; then
        print_success "llama.cpp server is running"
    else
        print_error "llama.cpp server is not running"
    fi
    
    # Test API endpoint
    sleep 5
    if curl -s http://localhost:3000/health > /dev/null; then
        print_success "API Gateway is responding"
    else
        print_error "API Gateway is not responding"
    fi
}

# Main update function
main() {
    echo "========================================"
    echo "LLM API Gateway Update Script"
    echo "========================================"
    echo ""
    
    backup_installation
    update_system_packages
    update_python_dependencies
    update_node_dependencies
    update_source_code
    update_ollama_models
    update_llamacpp
    restart_services
    verify_update
    
    echo ""
    echo "========================================"
    echo "Update completed successfully!"
    echo "========================================"
    echo ""
    echo "Backup location: Check /opt/backups/"
    echo "Service status: llm-gateway-status"
    echo "Logs: journalctl -u llm-gateway -f"
    echo ""
}

# Run main function
main "$@"