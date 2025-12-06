#!/bin/bash

# LLM API Gateway Server Management Script
# This script manages all services for the LLM API Gateway system
# Author: Developer Zone
# Version: 1.0

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
INSTALL_DIR="/opt/llm-api-gateway"
SERVICE_NAME="LLM API Gateway"
VERSION="1.0.0"
LOG_DIR="$INSTALL_DIR/logs"
PID_DIR="$INSTALL_DIR/run"

# Service configuration
GATEWAY_SERVICE="llm-gateway"
LLAMACPP_SERVICE="llamacpp-server"
POSTGRES_SERVICE="postgresql"
REDIS_SERVICE="redis-server"

# Helper functions
print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}    ${SERVICE_NAME} Server Management${NC}"
    echo -e "${BLUE}    Version: ${VERSION}${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

print_step() {
    echo -e "${CYAN}→${NC} $1"
}

check_service_status() {
    local service_name=$1
    if systemctl is-active --quiet "$service_name"; then
        print_success "$service_name is running"
        return 0
    else
        print_error "$service_name is not running"
        return 1
    fi
}

get_service_status() {
    local service_name=$1
    systemctl is-active --quiet "$service_name" && echo "active" || echo "inactive"
}

# Service management functions
start_service() {
    local service_name=$1
    print_step "Starting $service_name..."
    
    case "$service_name" in
        "$GATEWAY_SERVICE")
            sudo systemctl start "$GATEWAY_SERVICE"
            ;;
        "$LLAMACPP_SERVICE")
            sudo systemctl start "$LLAMACPP_SERVICE"
            ;;
        "$POSTGRES_SERVICE")
            sudo systemctl start "$POSTGRES_SERVICE"
            ;;
        "$REDIS_SERVICE")
            sudo systemctl start "$REDIS_SERVICE"
            ;;
        *)
            print_error "Unknown service: $service_name"
            return 1
            ;;
    esac
    
    if check_service_status "$service_name"; then
        print_success "$service_name started successfully"
    else
        print_error "Failed to start $service_name"
        return 1
    fi
}

stop_service() {
    local service_name=$1
    print_step "Stopping $service_name..."
    
    sudo systemctl stop "$service_name"
    
    if ! check_service_status "$service_name"; then
        print_success "$service_name stopped successfully"
    else
        print_error "Failed to stop $service_name"
        return 1
    fi
}

restart_service() {
    local service_name=$1
    print_step "Restarting $service_name..."
    
    sudo systemctl restart "$service_name"
    
    if check_service_status "$service_name"; then
        print_success "$service_name restarted successfully"
    else
        print_error "Failed to restart $service_name"
        return 1
    fi
}

enable_service() {
    local service_name=$1
    print_step "Enabling $service_name..."
    
    sudo systemctl enable "$service_name"
    print_success "$service_name enabled for auto-start"
}

disable_service() {
    local service_name=$1
    print_step "Disabling $service_name..."
    
    sudo systemctl disable "$service_name"
    print_success "$service_name disabled"
}

get_service_logs() {
    local service_name=$1
    local lines=${2:-50}
    
    print_step "Getting logs for $service_name (last $lines lines)..."
    sudo journalctl -u "$service_name" -n "$lines" --no-pager
}

# System status functions
show_all_status() {
    print_header
    print_info "Service Status Overview:"
    echo ""
    
    # Core services
    echo -e "${CYAN}Core Services:${NC}"
    echo "  Gateway: $(get_service_status "$GATEWAY_SERVICE")"
    echo "  llama.cpp: $(get_service_status "$LLAMACPP_SERVICE")"
    echo "  PostgreSQL: $(get_service_status "$POSTGRES_SERVICE")"
    echo "  Redis: $(get_service_status "$REDIS_SERVICE")"
    echo ""
    
    # Resource usage
    echo -e "${CYAN}Resource Usage:${NC}"
    echo "  CPU Usage: $(top -bn1 | grep "Cpu(s)" | head -1 | awk '{print $2}')"
    echo "  Memory Usage: $(free -h | awk 'NR==2{printf "Memory: %.1f%%", $3/$2 * 100}')"
    echo "  Disk Usage: $(df -h / | awk 'NR==1{print "Disk: " $5}')"
    echo "  Network: $(netstat -an | grep :3000 | wc -l | awk '{print "Connections: " $1}')"
    echo ""
}

# Port status
echo -e "${CYAN}Port Status:${NC}"
    echo "  API Gateway: $(ss -tlnp :3000 | head -1 | wc -l)"
    echo "  llama.cpp: $(ss -tlnp :8080 | head -1 | wc -l)"
    echo ""
}

# Health checks
health_check() {
    print_header
    print_info "Performing health checks..."
    
    local gateway_healthy=false
    local llamacpp_healthy=false
    
    # Check API Gateway
    if curl -s http://localhost:3000/health >/dev/null 2>&1; then
        gateway_healthy=true
        print_success "API Gateway health check passed"
    else
        print_error "API Gateway health check failed"
    fi
    
    # Check llama.cpp server
    if curl -s http://localhost:8080/health >/dev/null 2>&1; then
        llamacpp_healthy=true
        print_success "llama.cpp server health check passed"
    else
    print_error "llama.cpp server health check failed"
    fi
    
    if [ "$gateway_healthy" = true ] && [ "$llamacpp_healthy" = true ]; then
        print_success "All services are healthy"
        return 0
    else
        print_error "Some services are unhealthy"
        return 1
    fi
}

# Configuration management
update_config() {
    local config_file="$INSTALL_DIR/.env"
    
    if [ -f "$config_file" ]; then
        print_info "Current configuration:"
        cat "$config_file"
        echo ""
        print_info "To update configuration, edit: $config_file"
    else
        print_error "Configuration file not found: $config_file"
    fi
}

# Backup functions
create_backup() {
    local backup_dir="$INSTALL_DIR/backups"
    local timestamp=$(date +%Y%m%d_%H%M%S)
    
    print_step "Creating system backup..."
    
    mkdir -p "$backup_dir/$timestamp"
    
    # Backup database
    sudo -u postgres pg_dump llm_db > "$backup_dir/$timestamp/database.sql"
    
    # Backup configuration
    cp "$INSTALL_DIR/.env" "$backup_dir/$timestamp/.env"
    
    # Backup models directory
    cp -r "$INSTALL_DIR/models" "$backup_dir/$timestamp/models/"
    
    # Backup logs
    cp -r "$INSTALL_DIR/logs" "$backup_dir/$timestamp/logs/"
    
    print_success "Backup created: $backup_dir/$timestamp"
}

# Cleanup functions
cleanup_logs() {
    print_step "Cleaning up old logs..."
    
    # Keep last 7 days of logs
    find "$LOG_DIR" -type f -name "*.log" -mtime +7 -delete
    print_success "Old logs cleaned up"
}

cleanup_temp() {
    print_step "Cleaning up temporary files..."
    
    rm -rf "$INSTALL_DIR/temp"
    print_success "Temporary files cleaned up"
}

# Monitoring functions
start_monitoring() {
    print_step "Starting monitoring..."
    
    # Create monitoring directory
    mkdir -p "$PID_DIR"
    
    # Start monitoring in background
    nohup "$INSTALL_DIR/scripts/monitor.sh" > "$LOG_DIR/monitor.log" 2>&1 &
    echo $! > "$PID_DIR/monitor.pid"
    
    print_success "Monitoring started"
}

stop_monitoring() {
    print_step "Stopping monitoring..."
    
    if [ -f "$PID_DIR/monitor.pid" ]; then
        kill $(cat "$PID_DIR/monitor.pid")
        rm -f "$PID_DIR/monitor.pid"
    fi
    
    print_success "Monitoring stopped"
}

# Service management menu
service_menu() {
    while true; do
        clear
        print_header
        echo -e "${PURPLE}Service Management Menu${NC}"
        echo ""
        echo -e "${CYAN}1.${NC} Start All Services"
        echo -e "${CYAN}2.${NC} Stop All Services"
        echo -e "${CYAN}3.${NC} Restart All Services"
        echo -e "${CYAN}4.${NC} Enable Auto-Start"
        echo -e "${CYAN}5.${NC} Disable Auto-Start"
        echo -e "${CYAN}6.${NC} Show Service Status"
        echo -e "${CYAN}7.${NC} Health Check"
        echo -e "${CYAN}8.${NC} Resource Usage"
        echo -e "${CYAN}9.${NC} Configuration Management"
        echo -e "${CYAN}10.${NC} Backup System"
        echo -e "${CYAN}11.${NC} Cleanup Logs"
        echo -e "${CYAN}12.${NC} Start/Stop Monitoring"
        echo -e "${CYAN}0.${NC} Exit"
        echo ""
        
        read -p "Select an option: " choice
        
        case $choice in
            1)
                start_all_services
                ;;
            2)
                stop_all_services
                ;;
            3)
                restart_all_services
                ;;
            4)
                enable_auto_start
                ;;
            5)
                disable_auto_start
                ;;
            6)
                show_all_status
                ;;
            7)
                health_check
                ;;
            8)
                show_resource_usage
                ;;
            9)
                update_config
                ;;
            10)
                create_backup
                ;;
            11)
                cleanup_logs
                ;;
            12)
                start_monitoring
                ;;
            13)
                stop_monitoring
                ;;
            0)
                print_info "Exiting..."
                exit 0
                ;;
            *)
                print_error "Invalid option"
                ;;
        esac
    done
}

# Main function
main() {
    print_header
    print_info "Starting ${SERVICE_NAME} Server Management v${VERSION}"
    
    # Check if running as root
    if [[ $EUID -ne 0 ]]; then
        print_error "This script must be run as root (use sudo)"
        exit 1
    fi
    
    # Create necessary directories
    mkdir -p "$LOG_DIR" "$PID_DIR"
    
    # Display menu
    service_menu
}

# Run main function if script is executed directly
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main
fi