#!/bin/bash

# LLM API Gateway Linux Installer
# This script installs the LLM API Gateway on Linux systems

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
INSTALL_DIR="/opt/llm-api-gateway"
PYTHON_VERSION="3.11"
NODE_VERSION="18"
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

# Detect Linux distribution
detect_distro() {
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        DISTRO=$ID
        DISTRO_VERSION=$VERSION_ID
    else
        print_error "Cannot detect Linux distribution"
        exit 1
    fi
    
    print_info "Detected distribution: $DISTRO $DISTRO_VERSION"
}

# Install system packages
install_system_packages() {
    print_info "Installing system packages..."
    
    case $DISTRO in
        ubuntu|debian)
            apt update
            apt install -y curl wget git build-essential software-properties-common \
                python3.11 python3.11-dev python3-pip python3-venv \
                nodejs npm postgresql postgresql-contrib redis-server \
                cmake pkg-config libssl-dev
            ;;
        centos|rhel|fedora)
            if command -v dnf &> /dev/null; then
                dnf update -y
                dnf groupinstall -y "Development Tools"
                dnf install -y curl wget git cmake python3.11 python3.11-devel python3-pip \
                    nodejs npm postgresql-server postgresql-contrib redis \
                    pkgconfig openssl-devel
            else
                yum update -y
                yum groupinstall -y "Development Tools"
                yum install -y curl wget git cmake python3.11 python3.11-devel python3-pip \
                    nodejs npm postgresql-server postgresql-contrib redis \
                    pkgconfig openssl-devel
            fi
            ;;
        *)
            print_error "Unsupported distribution: $DISTRO"
            exit 1
            ;;
    esac
    
    print_success "System packages installed"
}

# Set Python 3.11 as default
setup_python() {
    print_info "Setting up Python $PYTHON_VERSION..."
    
    # Create alternatives for Python
    update-alternatives --install /usr/bin/python python /usr/bin/python3.11 1
    update-alternatives --install /usr/bin/pip pip /usr/bin/pip3 1
    
    # Verify Python installation
    python --version
    pip --version
    
    print_success "Python $PYTHON_VERSION configured"
}

# Install Node.js
install_nodejs() {
    print_info "Installing Node.js $NODE_VERSION..."
    
    # Install Node.js using NodeSource repository
    curl -fsSL https://deb.nodesource.com/setup_${NODE_VERSION}.x | bash -
    apt install -y nodejs
    
    # Verify Node.js installation
    node --version
    npm --version
    
    print_success "Node.js $NODE_VERSION installed"
}

# Create service user
create_service_user() {
    print_info "Creating service user: $SERVICE_USER"
    
    if ! id "$SERVICE_USER" &>/dev/null; then
        useradd -r -s /bin/false -d $INSTALL_DIR $SERVICE_USER
        print_success "Service user created"
    else
        print_warning "Service user already exists"
    fi
}

# Create installation directory
create_install_directory() {
    print_info "Creating installation directory: $INSTALL_DIR"
    
    mkdir -p $INSTALL_DIR
    chown $SERVICE_USER:$SERVICE_USER $INSTALL_DIR
    
    print_success "Installation directory created"
}

# Clone repository
clone_repository() {
    print_info "Cloning repository..."
    
    cd $INSTALL_DIR
    sudo -u $SERVICE_USER git clone https://github.com/your-org/llm-api-gateway.git .
    
    print_success "Repository cloned"
}

# Create Python virtual environment
create_venv() {
    print_info "Creating Python virtual environment..."
    
    cd $INSTALL_DIR
    sudo -u $SERVICE_USER python -m venv venv
    sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/pip install --upgrade pip
    
    print_success "Virtual environment created"
}

# Install Python dependencies
install_python_dependencies() {
    print_info "Installing Python dependencies..."
    
    cd $INSTALL_DIR
    sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/pip install -r requirements.txt
    sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/pip install -r requirements-llamacpp.txt
    
    print_success "Python dependencies installed"
}

# Install Node.js dependencies
install_node_dependencies() {
    print_info "Installing Node.js dependencies..."
    
    cd $INSTALL_DIR
    sudo -u $SERVICE_USER npm install
    
    print_success "Node.js dependencies installed"
}

# Setup PostgreSQL
setup_postgresql() {
    print_info "Setting up PostgreSQL..."
    
    # Start and enable PostgreSQL
    systemctl start postgresql
    systemctl enable postgresql
    
    # Create database and user
    sudo -u postgres psql << EOF
CREATE DATABASE llm_db;
CREATE USER llm_user WITH PASSWORD 'llm_password';
GRANT ALL PRIVILEGES ON DATABASE llm_db TO llm_user;
ALTER USER llm_user CREATEDB;
\q
EOF
    
    print_success "PostgreSQL configured"
}

# Setup Redis
setup_redis() {
    print_info "Setting up Redis..."
    
    # Configure Redis
    sed -i 's/# requirepass foobared/requirepass redis_password/' /etc/redis/redis.conf
    sed -i 's/bind 127.0.0.1 ::1/bind 127.0.0.1/' /etc/redis/redis.conf
    
    # Start and enable Redis
    systemctl start redis-server
    systemctl enable redis-server
    
    print_success "Redis configured"
}

# Install Ollama
install_ollama() {
    print_info "Installing Ollama..."
    
    # Install Ollama
    curl -fsSL https://ollama.com/install.sh | sh
    
    # Start and enable Ollama
    systemctl start ollama
    systemctl enable ollama
    
    # Download models
    sudo -u $SERVICE_USER ollama pull llama2
    sudo -u $SERVICE_USER ollama pull codellama
    sudo -u $SERVICE_USER ollama pull mistral
    
    print_success "Ollama installed and models downloaded"
}

# Install llama.cpp
install_llamacpp() {
    print_info "Installing llama.cpp..."
    
    # Create models directory
    mkdir -p /opt/llm-models
    chown $SERVICE_USER:$SERVICE_USER /opt/llm-models
    
    # Clone and build llama.cpp
    cd /tmp
    sudo -u $SERVICE_USER git clone https://github.com/ggerganov/llama.cpp.git
    cd llama.cpp
    
    # Build
    sudo -u $SERVICE_USER mkdir build
    cd build
    sudo -u $SERVICE_USER cmake .. -DLLAMA_CURL=ON
    sudo -u $SERVICE_USER make -j$(nproc)
    
    # Install to system
    make install
    
    # Download a model
    cd /opt/llm-models
    sudo -u $SERVICE_USER wget https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/resolve/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf
    
    # Clean up
    rm -rf /tmp/llama.cpp
    
    print_success "llama.cpp installed"
}

# Create environment file
create_env_file() {
    print_info "Creating environment file..."
    
    cd $INSTALL_DIR
    
    if [ ! -f .env ]; then
        sudo -u $SERVICE_USER cp .env.example .env
        
        print_warning "Please edit $INSTALL_DIR/.env with your configuration"
        print_info "Key settings to configure:"
        print_info "- DATABASE_URL=postgresql://llm_user:llm_password@localhost:5432/llm_db"
        print_info "- REDIS_URL=redis://localhost:6379"
        print_info "- OLLAMA_URL=http://localhost:11434"
        print_info "- LLAMA_CPP_URL=http://localhost:8080"
        print_info "- JWT_SECRET=your-super-secret-jwt-key"
    else
        print_warning "Environment file already exists"
    fi
    
    print_success "Environment file created"
}

# Create log directory
create_log_directory() {
    print_info "Creating log directory..."
    
    mkdir -p /var/log/llm-gateway
    chown $SERVICE_USER:$SERVICE_USER /var/log/llm-gateway
    
    print_success "Log directory created"
}

# Initialize database
initialize_database() {
    print_info "Initializing database..."
    
    cd $INSTALL_DIR
    sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/python examples/api-gateway/init_db.py
    
    print_success "Database initialized"
}

# Create systemd services
create_systemd_services() {
    print_info "Creating systemd services..."
    
    # API Gateway service
    cat > /etc/systemd/system/llm-gateway.service << EOF
[Unit]
Description=LLM API Gateway
After=network.target postgresql.service redis.service ollama.service
Wants=postgresql.service redis.service ollama.service

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_USER
WorkingDirectory=$INSTALL_DIR
Environment=PATH=$INSTALL_DIR/venv/bin
EnvironmentFile=$INSTALL_DIR/.env
ExecStart=$INSTALL_DIR/venv/bin/python examples/api-gateway/main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

    # llama.cpp server service
    cat > /etc/systemd/system/llamacpp-server.service << EOF
[Unit]
Description=llama.cpp Server
After=network.target

[Service]
Type=simple
User=$SERVICE_USER
Group=$SERVICE_USER
ExecStart=/usr/local/bin/llama-server -m /opt/llm-models/mistral-7b-instruct-v0.2.Q4_K_M.gguf --port 8080 --host 0.0.0.0
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

    # Reload systemd
    systemctl daemon-reload
    
    print_success "Systemd services created"
}

# Create management scripts
create_management_scripts() {
    print_info "Creating management scripts..."
    
    # Start script
    cat > /usr/local/bin/llm-gateway-start << 'EOF'
#!/bin/bash
echo "Starting LLM API Gateway services..."
systemctl start llm-gateway
systemctl start llamacpp-server
echo "Services started. Check status with: systemctl status llm-gateway"
EOF

    # Stop script
    cat > /usr/local/bin/llm-gateway-stop << 'EOF'
#!/bin/bash
echo "Stopping LLM API Gateway services..."
systemctl stop llm-gateway
systemctl stop llamacpp-server
echo "Services stopped."
EOF

    # Status script
    cat > /usr/local/bin/llm-gateway-status << 'EOF'
#!/bin/bash
echo "LLM API Gateway Service Status:"
echo "=============================="
systemctl status llm-gateway --no-pager
echo ""
echo "llama.cpp Server Status:"
echo "========================"
systemctl status llamacpp-server --no-pager
EOF

    # Restart script
    cat > /usr/local/bin/llm-gateway-restart << 'EOF'
#!/bin/bash
echo "Restarting LLM API Gateway services..."
systemctl restart llm-gateway
systemctl restart llamacpp-server
echo "Services restarted."
EOF

    # Make scripts executable
    chmod +x /usr/local/bin/llm-gateway-*
    
    print_success "Management scripts created"
}

# Setup firewall
setup_firewall() {
    print_info "Setting up firewall..."
    
    if command -v ufw &> /dev/null; then
        # Ubuntu/Debian
        ufw allow 22/tcp
        ufw allow 80/tcp
        ufw allow 443/tcp
        ufw allow 3000/tcp
        ufw allow 8080/tcp
        ufw allow 11434/tcp
        ufw --force enable
    elif command -v firewall-cmd &> /dev/null; then
        # CentOS/RHEL
        firewall-cmd --permanent --add-service=ssh
        firewall-cmd --permanent --add-port=80/tcp
        firewall-cmd --permanent --add-port=443/tcp
        firewall-cmd --permanent --add-port=3000/tcp
        firewall-cmd --permanent --add-port=8080/tcp
        firewall-cmd --permanent --add-port=11434/tcp
        firewall-cmd --reload
    else
        print_warning "No firewall detected. Please configure manually."
    fi
    
    print_success "Firewall configured"
}

# Enable and start services
enable_services() {
    print_info "Enabling and starting services..."
    
    # Enable services
    systemctl enable llm-gateway
    systemctl enable llamacpp-server
    
    # Start services
    systemctl start llm-gateway
    systemctl start llamacpp-server
    
    print_success "Services enabled and started"
}

# Verify installation
verify_installation() {
    print_info "Verifying installation..."
    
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
    
    # Test model services
    if curl -s http://localhost:11434/api/tags > /dev/null; then
        print_success "Ollama service is responding"
    else
        print_error "Ollama service is not responding"
    fi
    
    if curl -s http://localhost:8080/health > /dev/null; then
        print_success "llama.cpp server is responding"
    else
        print_error "llama.cpp server is not responding"
    fi
}

# Main installation function
main() {
    echo "========================================"
    echo "LLM API Gateway Linux Installer"
    echo "========================================"
    echo ""
    
    detect_distro
    install_system_packages
    setup_python
    install_nodejs
    create_service_user
    create_install_directory
    clone_repository
    create_venv
    install_python_dependencies
    install_node_dependencies
    setup_postgresql
    setup_redis
    install_ollama
    install_llamacpp
    create_env_file
    create_log_directory
    initialize_database
    create_systemd_services
    create_management_scripts
    setup_firewall
    enable_services
    verify_installation
    
    echo ""
    echo "========================================"
    echo "Installation completed successfully!"
    echo "========================================"
    echo ""
    echo "Installation directory: $INSTALL_DIR"
    echo "Service user: $SERVICE_USER"
    echo ""
    echo "Management commands:"
    echo "  llm-gateway-start    - Start services"
    echo "  llm-gateway-stop     - Stop services"
    echo "  llm-gateway-restart  - Restart services"
    echo "  llm-gateway-status   - Check service status"
    echo ""
    echo "Web interface:"
    echo "  API Gateway: http://localhost:3000"
    echo "  API Docs: http://localhost:3000/docs"
    echo ""
    echo "Next steps:"
    echo "1. Edit $INSTALL_DIR/.env with your configuration"
    echo "2. Test the installation with: curl http://localhost:3000/health"
    echo "3. Check logs with: journalctl -u llm-gateway -f"
    echo ""
}

# Run main function
main "$@"