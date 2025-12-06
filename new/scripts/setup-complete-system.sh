#!/bin/bash

# LLM API Gateway Complete Setup Script
# This script sets up the entire system including all components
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
SERVICE_USER="llm-gateway"
PROJECT_NAME="LLM API Gateway"
VERSION="1.0.0"

# Helper functions
print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}    ${PROJECT_NAME} Setup Script${NC}"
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

check_command() {
    if command -v "$1" &> /dev/null; then
        print_success "$2 is installed"
        return 0
    else
        print_error "$2 is not installed"
        return 1
    fi
}

# System requirements check
check_system_requirements() {
    print_header
    print_info "Checking system requirements..."
    
    local missing_deps=()
    
    # Check Python
    if ! check_command python3; then
        missing_deps+=("python3")
    fi
    
    # Check Node.js
    if ! check_command node; then
        missing_deps+=("node")
    fi
    
    # Check Git
    if ! check_command git; then
        missing_deps+=("git")
    fi
    
    # Check PostgreSQL
    if ! check_command psql; then
        missing_deps+=("postgresql-client")
    fi
    
    # Check Redis
    if ! check_command redis-cli; then
        missing_deps+=("redis-tools")
    fi
    
    if [ ${#missing_deps[@]} -gt 0 ]; then
        print_error "Missing dependencies: ${missing_deps[*]}"
        print_info "Please install missing dependencies and run the script again"
        exit 1
    else
        print_success "All system requirements met"
    fi
}

# Create directories
create_directories() {
    print_step "Creating directories..."
    
    sudo mkdir -p "$INSTALL_DIR"/{logs,config,data,backups}
    sudo mkdir -p "$INSTALL_DIR"/{models,uploads,temp}
    
    # Create service user
    if ! id "$SERVICE_USER" &>/dev/null 2>&1; then
        sudo useradd -r -s /bin/false -d "$INSTALL_DIR" "$SERVICE_USER"
        print_success "Created service user: $SERVICE_USER"
    fi
    
    # Set ownership
    sudo chown -R "$SERVICE_USER:$SERVICE_USER" "$INSTALL_DIR"
    print_success "Set directory ownership"
}

# Install dependencies
install_dependencies() {
    print_step "Installing Python dependencies..."
    
    cd "$INSTALL_DIR"
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_success "Created virtual environment"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip
    
    # Install requirements
    pip install -r requirements.txt
    pip install -r requirements-llamacpp.txt
    
    print_success "Python dependencies installed"
}

# Database setup
setup_database() {
    print_step "Setting up database..."
    
    # Create database if it doesn't exist
    sudo -u postgres psql -c "CREATE DATABASE llm_db;" || true
    
    # Run database schema
    if [ -f "prisma/admin_panel_schema.sql" ]; then
        sudo -u postgres psql -d llm_db -f prisma/admin_panel_schema.sql
        print_success "Database schema applied"
    else
        print_error "Database schema file not found"
    fi
    
    # Generate Prisma client
    cd "$INSTALL_DIR"
    npx prisma generate
    print_success "Prisma client generated"
    
    # Run database migrations
    npx prisma db push
    print_success "Database migrations completed"
}

# Setup configuration files
setup_configuration() {
    print_step "Setting up configuration files..."
    
    # Create .env file from template
    if [ ! -f "$INSTALL_DIR/.env" ]; then
        cp .env.example "$INSTALL_DIR/.env"
        print_success "Created .env file from template"
    fi
    
    # Generate secure JWT secret
    JWT_SECRET=$(openssl rand -hex 32)
    sed -i "s|JWT_SECRET=.*|JWT_SECRET=$JWT_SECRET|g" "$INSTALL_DIR/.env"
    
    # Update database URL in .env
    sed -i "s|DATABASE_URL=.*|DATABASE_URL=postgresql://llm_user:llm_password@localhost:5432/llm_db|g" "$INSTALL_DIR/.env"
    
    print_success "Configuration files updated"
}

# Build llama.cpp
build_llamacpp() {
    print_step "Building llama.cpp..."
    
    cd "$INSTALL_DIR"
    
    # Clone llama.cpp if not exists
    if [ ! -d "llama.cpp" ]; then
        git clone https://github.com/ggerganov/llama.cpp.git
        print_success "Cloned llama.cpp repository"
    fi
    
    cd llama.cpp
    
    # Build llama.cpp
    mkdir -p build
    cd build
    cmake .. -DLLAMA_CURL=ON
    make -j$(nproc)
    
    print_success "llama.cpp built successfully"
}

# Download models
download_models() {
    print_step "Downloading models..."
    
    mkdir -p "$INSTALL_DIR/models"
    
    # Download models using curl
    local models=(
        "https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/resolve/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf"
        "https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF/resolve/main/llama-2-7b-chat.Q4_K_M.gguf"
        "https://huggingface.co/microsoft/DialoGPT-large/resolve/main/DialoGPT-large.Q4_K_M.gguf"
    )
    
    for model_url in "${models[@]}"; do
        print_info "Downloading: $(basename "$model_url")"
        curl -L -o "$INSTALL_DIR/models/$(basename "$model_url")" "$model_url"
        sleep 2
    done
    
    print_success "Models downloaded"
}

# Create systemd services
create_systemd_services() {
    print_step "Creating systemd services..."
    
    # Create service files
    sudo tee /etc/systemd/system/llm-gateway.service > /dev/null << EOF
[Unit]
Description=LLM API Gateway
After=network.target postgresql.service redis.service
Wants=postgresql.service redis.service

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_USER
WorkingDirectory=$INSTALL_DIR
Environment=PATH=$INSTALL_DIR/venv/bin
EnvironmentFile=$INSTALL_DIR/.env
ExecStart=$INSTALL_DIR/venv/bin/python -m uvicorn src.app.main:app --host 0.0.0.0 --port 3000
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

    sudo tee /etc/systemd/system/llamacpp-server.service > /dev/null << EOF
[Unit]
Description=llama.cpp Server
After=network.target

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_USER
WorkingDirectory=$INSTALL_DIR
Environment=PATH=$INSTALL_DIR/llama.cpp/build
ExecStart=$INSTALL_DIR/llama.cpp/build/llama-server -m models/mistral-7b-instruct-v0.2.Q4_K_M.gguf --host 0.0.0.0 --port 8080 --ctx-size 4096
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

    # Reload systemd and enable services
    sudo systemctl daemon-reload
    sudo systemctl enable llm-gateway
    sudo systemctl enable llamacpp-server
    
    print_success "Systemd services created"
}

# Setup monitoring
setup_monitoring() {
    print_step "Setting up monitoring..."
    
    # Create monitoring script
    cat > "$INSTALL_DIR/scripts/monitor.sh" << 'EOF'
#!/bin/bash
# LLM Gateway Monitoring Script
LOG_FILE="$INSTALL_DIR/logs/monitor.log"
PID_FILE="$INSTALL_DIR/logs/llm-gateway.pid"

check_service() {
    local service_name=\$1
    if systemctl is-active --quiet "\$service_name"; then
        echo "[\$(date '+%Y-%m-%d %H:%M:%S')] ✓ \$service_name is running"
    else
        echo "[\$(date '+%Y-%m-%d %H:%M:%S')] ✗ \$service_name is not running"
    fi
}

check_resources() {
    echo "=== System Resources ==="
    echo "CPU Usage: \$(top -bn1 | grep "Cpu(s)" | head -1)"
    echo "Memory Usage: \$(free -h)"
    echo "Disk Usage: \$(df -h / | head -1)"
    echo "Network Connections: \$(netstat -an | grep :3000 | wc -l)"
    echo "========================"
}

# Main monitoring loop
while true; do
    check_service "llm-gateway"
    check_service "llamacpp-server"
    check_resources
    sleep 30
done
EOF

    chmod +x "$INSTALL_DIR/scripts/monitor.sh"
    
    # Create log rotation configuration
    sudo tee /etc/logrotate.d/llm-gateway > /dev/null << EOF
$INSTALL_DIR/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 $SERVICE_USER $SERVICE_USER
    postrotate
    /usr/sbin/service llm-gateway reload 2>/dev/null || true
}
EOF
    
    print_success "Monitoring setup completed"
}

# Create admin interface
create_admin_interface() {
    print_step "Creating admin interface..."
    
    # Create admin directory structure
    mkdir -p "$INSTALL_DIR/src/app/admin"
    
    # Copy admin components
    cp -r src/app/admin/* "$INSTALL_DIR/src/app/admin/" 2>/dev/null || true
    
    print_success "Admin interface created"
}

# Start services
start_services() {
    print_step "Starting services..."
    
    # Start PostgreSQL
    sudo systemctl start postgresql
    
    # Start Redis
    sudo systemctl start redis-server
    
    # Start LLM Gateway
    sudo systemctl start llm-gateway
    
    # Start llama.cpp server
    sudo systemctl start llamacpp-server
    
    # Start monitoring
    nohup "$INSTALL_DIR/scripts/monitor.sh" > "$INSTALL_DIR/logs/monitor.log" 2>&1 &
    echo $! > "$INSTALL_DIR/logs/llm-gateway.pid"
    
    print_success "All services started"
}

# Create startup script
create_startup_script() {
    print_step "Creating startup script..."
    
    cat > "$INSTALL_DIR/scripts/start-all.sh" << 'EOF'
#!/bin/bash
# LLM Gateway Startup Script
INSTALL_DIR="$INSTALL_DIR"

echo "Starting LLM API Gateway..."

# Start all services
systemctl start postgresql
systemctl start redis-server
systemctl start llm-gateway
systemctl start llamacpp-server

# Start monitoring
nohup "$INSTALL_DIR/scripts/monitor.sh" > "$INSTALL_DIR/logs/monitor.log" 2>&1 &
echo $! > "$INSTALL_DIR/logs/llm-gateway.pid"

echo "All services started successfully"
echo "Admin interface: http://localhost:3000/admin"
echo "API Gateway: http://localhost:3000"
echo "API Documentation: http://localhost:3000/docs"
echo "llama.cpp Server: http://localhost:8080"
EOF

    chmod +x "$INSTALL_DIR/scripts/start-all.sh"
    
    print_success "Startup script created"
}

# Create stop script
create_stop_script() {
    print_step "Creating stop script..."
    
    cat > "$INSTALL_DIR/scripts/stop-all.sh" << 'EOF'
#!/bin/bash
# LLM Gateway Stop Script

echo "Stopping LLM API Gateway services..."

# Stop services
systemctl stop llm-gateway
systemctl stop llamacpp-server

# Kill monitoring
if [ -f "$INSTALL_DIR/logs/llm-gateway.pid" ]; then
    kill \$(cat "$INSTALL_DIR/logs/llm-gateway.pid")
    rm -f "$INSTALL_DIR/logs/llm-gateway.pid"
fi

echo "All services stopped"
EOF

    chmod +x "$INSTALL_DIR/scripts/stop-all.sh"
    
    print_success "Stop script created"
}

# Main installation function
main() {
    print_header
    print_info "Starting ${PROJECT_NAME} v${VERSION} installation..."
    
    # Check if running as root
    if [[ $EUID -ne 0 ]]; then
        print_error "This script must be run as root (use sudo)"
        exit 1
    fi
    
    # Check system requirements
    check_system_requirements
    
    # Create directories
    create_directories
    
    # Install dependencies
    install_dependencies
    
    # Setup database
    setup_database
    
    # Setup configuration
    setup_configuration
    
    # Build llama.cpp
    build_llamacpp
    
    # Download models
    download_models
    
    # Create systemd services
    create_systemd_services
    
    # Setup monitoring
    setup_monitoring
    
    # Create admin interface
    create_admin_interface
    
    # Create management scripts
    create_startup_script
    create_stop_script
    
    print_header
    print_success "Installation completed successfully!"
    print_info ""
    print_info "Next steps:"
    print_info "1. Update configuration in $INSTALL_DIR/.env"
    print_info "2. Start services: $INSTALL_DIR/scripts/start-all.sh"
    print_info "3. Access admin interface: http://localhost:3000"
    print_info "4. Access API documentation: http://localhost:3000/docs"
    print_info "5. Monitor system: $INSTALL_DIR/scripts/monitor.sh"
    print_info ""
    print_info "Service Management:"
    print_info "  Start all:   $INSTALL_DIR/scripts/start-all.sh"
    print_info "  Stop all:    $INSTALL_DIR/scripts/stop-all.sh"
    print_info "  Monitor:     $INSTALL_DIR/scripts/monitor.sh"
    print_info ""
    print_info "API Endpoints:"
    print_info "  API Gateway:  http://localhost:3000"
    print_info "  Admin API:   http://localhost:3000/admin"
    print_info "  Client API:  http://localhost:3000/api-keys"
    print_info "  Models API:  http://localhost:3000/models"
    print_info "  Usage Stats: http://localhost:3000/stats"
    print_info ""
    print_info "License Information:"
    print_info "This system is licensed under the MIT License"
    print_info "You are free to use, modify, and distribute"
    print_info "For commercial support, contact: support@llm-gateway.com"
}

# Check if user wants to start services now
read -p "Do you want to start all services now? (y/N): " -n 1 -r -e "\n[Yy]*" response
    if [[ $response =~ ^[Yy] ]]; then
        start_services
    fi
}

# Run main function
main "$@"