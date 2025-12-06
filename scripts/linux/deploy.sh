#!/bin/bash

# LLM API Gateway Deployment Script
# This script handles deployment and configuration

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
NGINX_SITE="llm-gateway"
DOMAIN="your-domain.com"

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

# Deploy configuration files
deploy_configuration() {
    print_info "Deploying configuration files..."
    
    # Create necessary directories
    mkdir -p /etc/llm-gateway
    mkdir -p /etc/nginx/sites-available
    mkdir -p /etc/nginx/sites-enabled
    mkdir -p /etc/logrotate.d
    mkdir -p /etc/systemd/system
    
    # Copy systemd service files
    cp config/services/llm-gateway.service /etc/systemd/system/
    cp config/services/llamacpp-server.service /etc/systemd/system/
    cp config/services/ollama.service /etc/systemd/system/
    cp config/services/llm-gateway-monitor.service /etc/systemd/system/
    
    # Copy Nginx configuration
    cp config/nginx/llm-gateway.conf /etc/nginx/sites-available/
    
    # Copy logrotate configuration
    cp config/logrotate/llm-gateway /etc/logrotate.d/
    
    # Copy environment configuration
    cp config/.env.example $INSTALL_DIR/.env
    
    # Set permissions
    chmod 644 /etc/systemd/system/llm-gateway*.service
    chmod 644 /etc/nginx/sites-available/llm-gateway.conf
    chmod 644 /etc/logrotate.d/llm-gateway
    chmod 600 $INSTALL_DIR/.env
    
    print_success "Configuration files deployed"
}

# Configure Nginx
configure_nginx() {
    print_info "Configuring Nginx..."
    
    # Enable site
    ln -sf /etc/nginx/sites-available/llm-gateway.conf /etc/nginx/sites-enabled/
    
    # Remove default site
    rm -f /etc/nginx/sites-enabled/default
    
    # Test Nginx configuration
    nginx -t
    
    # Reload Nginx
    systemctl reload nginx
    
    print_success "Nginx configured"
}

# Configure SSL
configure_ssl() {
    print_info "Configuring SSL..."
    
    # Install Certbot if not present
    if ! command -v certbot &> /dev/null; then
        apt install -y certbot python3-certbot-nginx
    fi
    
    # Obtain SSL certificate
    certbot --nginx -d $DOMAIN --non-interactive --agree-tos --email admin@$DOMAIN
    
    # Set up auto-renewal
    echo "0 12 * * * /usr/bin/certbot renew --quiet" | crontab -
    
    print_success "SSL configured"
}

# Setup monitoring
setup_monitoring() {
    print_info "Setting up monitoring..."
    
    # Create monitoring script
    cat > $INSTALL_DIR/scripts/monitor.py << 'EOF'
#!/usr/bin/env python3
import asyncio
import aiohttp
import json
import logging
import time
from datetime import datetime
import os
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/llm-gateway/monitor.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class LLMGatewayMonitor:
    def __init__(self):
        self.api_url = os.getenv('API_URL', 'http://localhost:3000')
        self.health_check_interval = int(os.getenv('HEALTH_CHECK_INTERVAL', '30'))
        
    async def check_health(self):
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.api_url}/health", timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        logger.info(f"Health check passed: {data}")
                        return True
                    else:
                        logger.error(f"Health check failed: HTTP {response.status}")
                        return False
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False
    
    async def check_model_services(self):
        services = {
            'ollama': os.getenv('OLLAMA_URL', 'http://localhost:11434'),
            'llamacpp': os.getenv('LLAMA_CPP_URL', 'http://localhost:8080')
        }
        
        for service, url in services.items():
            try:
                async with aiohttp.ClientSession() as session:
                    if service == 'ollama':
                        async with session.get(f"{url}/api/tags", timeout=5) as response:
                            if response.status == 200:
                                logger.info(f"{service} service is healthy")
                            else:
                                logger.error(f"{service} service returned HTTP {response.status}")
                    else:  # llama.cpp
                        async with session.get(f"{url}/health", timeout=5) as response:
                            if response.status == 200:
                                logger.info(f"{service} service is healthy")
                            else:
                                logger.error(f"{service} service returned HTTP {response.status}")
            except Exception as e:
                logger.error(f"{service} service check failed: {e}")
    
    async def monitor(self):
        logger.info("Starting LLM Gateway Monitor")
        
        while True:
            try:
                await self.check_health()
                await self.check_model_services()
                await asyncio.sleep(self.health_check_interval)
            except KeyboardInterrupt:
                logger.info("Monitor stopped by user")
                break
            except Exception as e:
                logger.error(f"Monitor error: {e}")
                await asyncio.sleep(5)

if __name__ == "__main__":
    monitor = LLMGatewayMonitor()
    asyncio.run(monitor.monitor())
EOF
    
    # Make script executable
    chmod +x $INSTALL_DIR/scripts/monitor.py
    
    # Set ownership
    chown -R $SERVICE_USER:$SERVICE_USER $INSTALL_DIR/scripts
    
    print_success "Monitoring setup completed"
}

# Setup backup
setup_backup() {
    print_info "Setting up backup..."
    
    # Create backup script
    cat > /usr/local/bin/llm-gateway-backup << 'EOF'
#!/bin/bash

BACKUP_DIR="/opt/backups/llm-gateway"
DATE=$(date +%Y%m%d_%H%M%S)
INSTALL_DIR="/opt/llm-api-gateway"

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup database
if command -v pg_dump &> /dev/null; then
    pg_dump -h localhost -U llm_user llm_db > "$BACKUP_DIR/db_backup_$DATE.sql"
    echo "Database backup completed: db_backup_$DATE.sql"
fi

# Backup configuration
tar -czf "$BACKUP_DIR/config_backup_$DATE.tar.gz" -C "$INSTALL_DIR" .env scripts/

# Backup logs
tar -czf "$BACKUP_DIR/logs_backup_$DATE.tar.gz" /var/log/llm-gateway/

# Remove old backups (keep last 7 days)
find "$BACKUP_DIR" -name "*.sql" -mtime +7 -delete
find "$BACKUP_DIR" -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
EOF
    
    # Make script executable
    chmod +x /usr/local/bin/llm-gateway-backup
    
    # Add to crontab
    (crontab -l 2>/dev/null; echo "0 2 * * * /usr/local/bin/llm-gateway-backup") | crontab -
    
    print_success "Backup setup completed"
}

# Reload systemd services
reload_services() {
    print_info "Reloading systemd services..."
    
    systemctl daemon-reload
    systemctl enable llm-gateway
    systemctl enable llamacpp-server
    systemctl enable ollama
    systemctl enable llm-gateway-monitor
    
    print_success "Systemd services reloaded"
}

# Main deployment function
main() {
    echo "========================================"
    echo "LLM API Gateway Deployment"
    echo "========================================"
    echo ""
    
    # Check if installation exists
    if [ ! -d "$INSTALL_DIR" ]; then
        print_error "Installation directory not found: $INSTALL_DIR"
        print_info "Please run the install script first"
        exit 1
    fi
    
    # Get domain from user
    read -p "Enter your domain (e.g., your-domain.com): " DOMAIN
    if [ -z "$DOMAIN" ]; then
        print_error "Domain is required"
        exit 1
    fi
    
    # Update Nginx configuration with domain
    sed -i "s/your-domain.com/$DOMAIN/g" /etc/nginx/sites-available/llm-gateway.conf
    
    deploy_configuration
    configure_nginx
    configure_ssl
    setup_monitoring
    setup_backup
    reload_services
    
    echo ""
    echo "========================================"
    echo "Deployment completed successfully!"
    echo "========================================"
    echo ""
    echo "Configuration:"
    echo "  Domain: https://$DOMAIN"
    echo "  API: https://$DOMAIN/api"
    echo "  Docs: https://$DOMAIN/docs"
    echo "  Monitoring: https://monitoring.$DOMAIN"
    echo ""
    echo "Management commands:"
    echo "  llm-gateway-start    - Start services"
    echo "  llm-gateway-stop     - Stop services"
    echo "  llm-gateway-restart  - Restart services"
    echo "  llm-gateway-status   - Check status"
    echo "  llm-gateway-backup   - Create backup"
    echo ""
    echo "Logs:"
    echo "  API: journalctl -u llm-gateway -f"
    echo "  Monitor: journalctl -u llm-gateway-monitor -f"
    echo "  Nginx: journalctl -u nginx -f"
    echo ""
}

# Run main function
main "$@"