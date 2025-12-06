#!/bin/bash

# LLM API Gateway Test Script
# This script tests the LLM API Gateway installation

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
TEST_RESULT=0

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

# Test installation directory
test_installation_directory() {
    print_info "Testing installation directory..."
    
    if [ -d "$INSTALL_DIR" ]; then
        print_success "Installation directory exists: $INSTALL_DIR"
    else
        print_error "Installation directory not found: $INSTALL_DIR"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
}

# Test service user
test_service_user() {
    print_info "Testing service user..."
    
    if id "$SERVICE_USER" &>/dev/null; then
        print_success "Service user exists: $SERVICE_USER"
    else
        print_error "Service user not found: $SERVICE_USER"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
}

# Test virtual environment
test_virtual_environment() {
    print_info "Testing virtual environment..."
    
    if [ -d "$INSTALL_DIR/venv" ]; then
        print_success "Virtual environment exists"
        
        # Test if Python is accessible
        if [ -f "$INSTALL_DIR/venv/bin/python" ]; then
            print_success "Python binary is accessible"
            
            # Test if required packages are installed
            if sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/python -c "import fastapi" 2>/dev/null; then
                print_success "FastAPI is installed"
            else
                print_error "FastAPI is not installed"
                TEST_RESULT=$((TEST_RESULT + 1))
            fi
            
            if sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/python -c "import asyncpg" 2>/dev/null; then
                print_success "asyncpg is installed"
            else
                print_error "asyncpg is not installed"
                TEST_RESULT=$((TEST_RESULT + 1))
            fi
            
            if sudo -u $SERVICE_USER $INSTALL_DIR/venv/bin/python -c "import redis" 2>/dev/null; then
                print_success "redis is installed"
            else
                print_error "redis is not installed"
                TEST_RESULT=$((TEST_RESULT + 1))
            fi
        else
            print_error "Python binary not found"
            TEST_RESULT=$((TEST_RESULT + 1))
        fi
    else
        print_error "Virtual environment not found"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
}

# Test configuration files
test_configuration_files() {
    print_info "Testing configuration files..."
    
    if [ -f "$INSTALL_DIR/.env" ]; then
        print_success "Environment file exists"
    else
        print_error "Environment file not found"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
    
    if [ -f "$INSTALL_DIR/requirements.txt" ]; then
        print_success "Requirements file exists"
    else
        print_error "Requirements file not found"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
    
    if [ -f "$INSTALL_DIR/examples/api-gateway/main.py" ]; then
        print_success "API gateway main file exists"
    else
        print_error "API gateway main file not found"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
}

# Test system dependencies
test_system_dependencies() {
    print_info "Testing system dependencies..."
    
    # Test Python
    if command -v python3 &> /dev/null; then
        print_success "Python is installed: $(python3 --version)"
    else
        print_error "Python is not installed"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
    
    # Test Node.js
    if command -v node &> /dev/null; then
        print_success "Node.js is installed: $(node --version)"
    else
        print_error "Node.js is not installed"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
    
    # Test Git
    if command -v git &> /dev/null; then
        print_success "Git is installed: $(git --version)"
    else
        print_error "Git is not installed"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
    
    # Test PostgreSQL
    if command -v psql &> /dev/null; then
        print_success "PostgreSQL is installed"
    else
        print_error "PostgreSQL is not installed"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
    
    # Test Redis
    if command -v redis-cli &> /dev/null; then
        print_success "Redis is installed"
    else
        print_error "Redis is not installed"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
}

# Test Ollama
test_ollama() {
    print_info "Testing Ollama..."
    
    if command -v ollama &> /dev/null; then
        print_success "Ollama is installed: $(ollama --version)"
        
        # Test if Ollama service is running
        if systemctl is-active --quiet ollama; then
            print_success "Ollama service is running"
            
            # Test if Ollama API is accessible
            if curl -s http://localhost:11434/api/tags > /dev/null; then
                print_success "Ollama API is accessible"
            else
                print_warning "Ollama API is not accessible"
            fi
        else
            print_warning "Ollama service is not running"
        fi
    else
        print_warning "Ollama is not installed"
    fi
}

# Test llama.cpp
test_llamacpp() {
    print_info "Testing llama.cpp..."
    
    if command -v llama-server &> /dev/null; then
        print_success "llama.cpp is installed"
        
        # Test if llama.cpp server is running
        if systemctl is-active --quiet llamacpp-server; then
            print_success "llama.cpp server is running"
            
            # Test if llama.cpp API is accessible
            if curl -s http://localhost:8080/health > /dev/null; then
                print_success "llama.cpp API is accessible"
            else
                print_warning "llama.cpp API is not accessible"
            fi
        else
            print_warning "llama.cpp server is not running"
        fi
    else
        print_warning "llama.cpp is not installed"
    fi
}

# Test database connectivity
test_database_connectivity() {
    print_info "Testing database connectivity..."
    
    if command -v psql &> /dev/null; then
        if sudo -u postgres psql -h localhost -U llm_user -d llm_db -c "SELECT 1;" &>/dev/null; then
            print_success "Database connection successful"
        else
            print_error "Database connection failed"
            TEST_RESULT=$((TEST_RESULT + 1))
        fi
    else
        print_warning "PostgreSQL not available for testing"
    fi
}

# Test Redis connectivity
test_redis_connectivity() {
    print_info "Testing Redis connectivity..."
    
    if command -v redis-cli &> /dev/null; then
        if redis-cli ping &>/dev/null; then
            print_success "Redis connection successful"
        else
            print_error "Redis connection failed"
            TEST_RESULT=$((TEST_RESULT + 1))
        fi
    else
        print_warning "Redis not available for testing"
    fi
}

# Test API Gateway service
test_api_gateway_service() {
    print_info "Testing API Gateway service..."
    
    if systemctl is-active --quiet llm-gateway; then
        print_success "API Gateway service is running"
        
        # Test if API is accessible
        if curl -s http://localhost:3000/health > /dev/null; then
            print_success "API Gateway is accessible"
            
            # Test health endpoint
            HEALTH_RESPONSE=$(curl -s http://localhost:3000/health)
            if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
                print_success "Health check passed"
            else
                print_warning "Health check returned unexpected response"
            fi
        else
            print_error "API Gateway is not accessible"
            TEST_RESULT=$((TEST_RESULT + 1))
        fi
    else
        print_error "API Gateway service is not running"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
}

# Test API endpoints
test_api_endpoints() {
    print_info "Testing API endpoints..."
    
    # Test models endpoint
    if curl -s http://localhost:3000/models > /dev/null; then
        print_success "Models endpoint is accessible"
    else
        print_error "Models endpoint is not accessible"
        TEST_RESULT=$((TEST_RESULT + 1))
    fi
    
    # Test metrics endpoint
    if curl -s http://localhost:3000/metrics > /dev/null; then
        print_success "Metrics endpoint is accessible"
    else
        print_warning "Metrics endpoint is not accessible"
    fi
}

# Test log directory
test_log_directory() {
    print_info "Testing log directory..."
    
    if [ -d "/var/log/llm-gateway" ]; then
        print_success "Log directory exists"
        
        # Check if logs are being written
        if [ -f "/var/log/llm-gateway/api-gateway.log" ]; then
            print_success "Log files are being written"
        else
            print_warning "Log files may not be written yet"
        fi
    else
        print_warning "Log directory not found"
    fi
}

# Test management scripts
test_management_scripts() {
    print_info "Testing management scripts..."
    
    if [ -f "/usr/local/bin/llm-gateway-status" ]; then
        print_success "Management scripts are installed"
    else
        print_warning "Management scripts not found"
    fi
}

# Main test function
main() {
    echo "========================================"
    echo "LLM API Gateway Test Script"
    echo "========================================"
    echo ""
    
    test_installation_directory
    test_service_user
    test_virtual_environment
    test_configuration_files
    test_system_dependencies
    test_ollama
    test_llamacpp
    test_database_connectivity
    test_redis_connectivity
    test_api_gateway_service
    test_api_endpoints
    test_log_directory
    test_management_scripts
    
    echo ""
    echo "========================================"
    echo "Test Results"
    echo "========================================"
    echo ""
    
    if [ $TEST_RESULT -eq 0 ]; then
        print_success "All tests passed!"
        echo ""
        print_info "Your LLM API Gateway installation appears to be working correctly."
        print_info "You can access the web interface at: http://localhost:3000"
        print_info "API documentation is available at: http://localhost:3000/docs"
    else
        print_error "$TEST_RESULT test(s) failed"
        echo ""
        print_info "Please check the errors above and fix any issues."
        print_info "You may need to:"
        print_info "- Start services: llm-gateway-start"
        print_info "- Check logs: journalctl -u llm-gateway -f"
        print_info "- Reinstall: /opt/llm-api-gateway/scripts/linux/install.sh"
    fi
    
    echo ""
    echo "Useful commands:"
    echo "  llm-gateway-status    - Check service status"
    echo "  llm-gateway-start     - Start services"
    echo "  llm-gateway-stop      - Stop services"
    echo "  journalctl -u llm-gateway -f    - View logs"
    echo ""
}

# Run main function
main "$@"