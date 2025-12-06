# LLM API Gateway - Production Deployment Guide
# This document provides comprehensive instructions for deploying the system in production
# Author: Developer Zone
# Version: 1.0

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Installation Guide](#installation-guide)
3. [Configuration](#configuration)
4. [Service Management](#service-management)
5. [Security Configuration](#security-configuration)
6. [Monitoring and Logging](#monitoring-and-logging)
7. [Backup and Recovery](#backup-and-recovery)
8. [Performance Optimization](#performance-optimization)
9. [Troubleshooting](#troubleshooting)
10. [API Documentation](#api-documentation)
11. [License Information](#license-information)

---

## System Requirements

### Hardware Requirements

#### Minimum Requirements
- **CPU**: 4 cores, 2.4+ GHz
- **RAM**: 16GB minimum, 32GB recommended
- **Storage**: 100GB SSD minimum, 500GB recommended
- **Network**: 1Gbps internet connection

#### Recommended Requirements
- **CPU**: 8 cores, 3.0+ GHz
- **RAM**: 32GB minimum, 64GB recommended
- **Storage**: 500GB SSD minimum, 2TB recommended
- **Network**: 10Gbps internet connection
- **Load Balancer**: Separate server for high availability

#### Software Requirements
- **Operating System**: Ubuntu 20.04+ / CentOS 8+ / RHEL 8+
- **Docker**: Docker Engine 24.0+ (if using Docker deployment)
- **Python**: Python 3.11+
- **Node.js**: Node.js 18+
- **PostgreSQL**: PostgreSQL 15+
- **Redis**: Redis 7.2+

---

## Installation Guide

### Quick Start

```bash
# Clone the repository
git clone https://github.com/your-org/llm-api-gateway.git
cd llm-api-gateway

# Run the complete setup script
sudo ./scripts/setup-complete-system.sh

# Start all services
./scripts/manage-services.sh
```

### Manual Installation

#### 1. System Preparation
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install -y python3.11 python3.11-dev python3-pip python3-venv nodejs npm postgresql postgresql-contrib redis-server git curl wget build-essential cmake

# Create system user
sudo useradd -r -s /bin/false llm-gateway
sudo usermod -aG llm-gateway docker
```

#### 2. Application Setup
```bash
# Create installation directory
sudo mkdir -p /opt/llm-api-gateway
sudo chown llm-gateway:llm-gateway /opt/llm-api-gateway

# Clone repository
sudo -u llm-gateway git clone https://github.com/your-org/llm-api-gateway.git /opt/llm-api-gateway/

# Install Python dependencies
cd /opt/llm-api-gateway
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Setup database
sudo -u postgres createdb llm_db
sudo -u postgres psql -d llm_db -f prisma/admin_panel_schema.sql

# Generate Prisma client
npx prisma generate
npx prisma db push

# Build llama.cpp
cd /opt/llm-api-gateway
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp
mkdir build && cd build
cmake .. -DLLAMA_CURL=ON
make -j$(nproc)

# Download models
mkdir -p /opt/llm-api-gateway/models
# Add your model download commands here
```

#### 3. Configuration
```bash
# Create environment file
cp .env.example .env

# Generate secure secrets
JWT_SECRET=$(openssl rand -hex 32)
DATABASE_PASSWORD=$(openssl rand -base64 32)

# Update configuration
sed -i "s|JWT_SECRET=.*|JWT_SECRET=$JWT_SECRET|g" .env
sed -i "s|DATABASE_PASSWORD=.*|DATABASE_PASSWORD=$DATABASE_PASSWORD|g" .env
```

#### 4. Service Setup
```bash
# Create systemd services
sudo cp scripts/systemd/*.service /etc/systemd/system/

# Enable and start services
sudo systemctl daemon-reload
sudo systemctl enable llm-gateway
sudo systemctl enable llamacpp-server
sudo systemctl start postgresql
sudo systemctl start redis-server
sudo systemctl start llm-gateway
sudo systemctl start llamacpp-server
```

---

## Configuration

### Environment Variables

Create a `.env` file with the following configuration:

```env
# Database Configuration
DATABASE_URL="postgresql://llm_user:your_secure_password@localhost:5432/llm_db"
REDIS_URL="redis://localhost:6379"

# API Gateway Configuration
API_HOST="0.0.0.0"
API_PORT=3000
API_WORKERS=4
JWT_SECRET="your_jwt_secret_here"
CORS_ORIGINS=["http://localhost:3000", "https://your-domain.com"]

# Model Configuration
OLLAMA_URL="http://localhost:11434"
LLAMA_CPP_URL="http://localhost:8080"
MODEL_CACHE_TTL=3600
MAX_CONCURRENT_REQUESTS=100

# Security Configuration
RATE_LIMIT_REQUESTS_PER_MINUTE=60
SESSION_TIMEOUT=3600
MAX_REQUEST_SIZE=10485760
LOG_LEVEL="INFO"
```

### Production Configuration

For production deployment, update these settings:

```env
# Production Settings
ENVIRONMENT="production"
LOG_LEVEL="WARN"
API_WORKERS=8
MAX_CONCURRENT_REQUESTS=500
ENABLE_METRICS=true
ENABLE_ALERTS=true

# SSL Configuration
SSL_CERT_PATH="/etc/ssl/certs/llm-gateway.crt"
SSL_KEY_PATH="/etc/ssl/private/llm-gateway.key"
SSL_ENABLED=true

# Performance Settings
REQUEST_TIMEOUT=30
DB_POOL_SIZE=20
REDIS_POOL_SIZE=20
CACHE_TTL=1800
```

---

## Service Management

### Using Management Scripts

#### Start All Services
```bash
./scripts/manage-services.sh
# Select option 1
```

#### Individual Service Control
```bash
# Start API Gateway
./scripts/manage-services.sh
# Select option 1, then option 1

# Stop API Gateway
./scripts/manage-services.sh
# Select option 2, then option 2

# Restart Services
./scripts/manage-services.sh
# Select option 3, then option 3

# Enable Auto-Start
./scripts/manage-services.sh
# Select option 4, then option 4

# Check Service Status
./scripts/manage-services.sh
# Select option 6, then option 6
```

### Service Status Monitoring

#### Real-time Status
```bash
# Check all services
./scripts/manage-services.sh
# Select option 6

# Resource Usage
./scripts/manage-services.sh
# Select option 8

# Health Check
./scripts/manage-services.sh
# Select option 7
```

### Systemd Service Files

The system includes pre-configured systemd service files for:

- **llm-gateway.service**: Main API gateway service
- **llamacpp-server.service**: llama.cpp model server
- **postgresql.service**: Database service
- **redis-server.service**: Cache service

---

## Security Configuration

### Authentication

#### JWT Configuration
```python
# JWT Secret (32 characters minimum)
JWT_SECRET="your-super-secure-jwt-secret-key-here"

# Token Expiration
JWT_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
```

#### API Key Security
```python
# Rate Limiting
RATE_LIMIT_REQUESTS_PER_MINUTE=60
DAILY_QUOTA=10000
MONTHLY_QUOTA=300000

# Key Permissions
PERMISSIONS=["read", "write", "admin", "models:read", "models:write"]
```

#### SSL/TLS Configuration
```nginx
server {
    listen 443 ssl http2;
    ssl_certificate /etc/ssl/certs/llm-gateway.crt;
    ssl_certificate_key /etc/ssl/private/llm-gateway.key;
    
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

#### Firewall Configuration
```bash
# UFW (Ubuntu)
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 3000/tcp
sudo ufw allow 8080/tcp

# iptables
sudo iptables -A INPUT -p tcp --dport 22 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 3000 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 8080 -j ACCEPT
```

---

## Monitoring and Logging

### Logging Configuration

#### Application Logging
```python
# Structured logging with correlation IDs
import structlog

logger = structlog.get_logger()

# Request logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    
    logger.info(
        "request_completed",
        method=request.method,
        url=str(request.url),
        status_code=response.status_code,
        duration=time.time() - start_time,
        user_id=getattr(request.state, "user_id", None),
        ip_address=request.client.host
    )
    
    return response
```

#### System Monitoring
```python
# Prometheus metrics
from prometheus_client import Counter, Histogram, Gauge

REQUEST_COUNT = Counter('api_requests_total', 'Total API requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('api_request_duration_seconds', 'API request duration')
ACTIVE_CONNECTIONS = Gauge('active_connections', 'Active connections')
```

#### Log Rotation
```bash
# Log rotation configuration
/var/log/llm-gateway/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 llm-gateway llm-gateway
    postrotate
    /usr/sbin/service llm-gateway reload 2>/dev/null || true
}
```

---

## Backup and Recovery

### Automated Backup Strategy

#### Database Backup
```bash
# Daily database backup
0 2 * * * * /usr/bin/pg_dump -U llm_user -d llm_db > /backup/db_backup_$(date +\%Y\%m\%d).sql

# Weekly full backup
0 3 * * * * /usr/bin/pg_dump -U llm_user -d llm_db > /backup/full_backup_$(date +\%Y\%m\%d).sql
```

#### Configuration Backup
```bash
# Backup configuration files
cp .env /backup/config_backup_$(date +\%Y\%m\%d).env
cp -r /opt/llm-api-gateway/config/ /backup/config_backup_$(date +\%Y\%m\%d)/
```

#### Model Backup
```bash
# Backup models directory
cp -r /opt/llm-api-gateway/models/ /backup/models_backup_$(date +\%Y\%m\%d)/
```

---

## Performance Optimization

### Database Optimization

#### Connection Pooling
```python
# Database configuration
DATABASE_POOL_SIZE=20
DB_MAX_OVERFLOW=30
POOL_TIMEOUT=30
POOL_RECYCLE=3600
```

#### Query Optimization
```sql
-- Add indexes for performance
CREATE INDEX CONCURRENTLY api_usage_logs(timestamp);
CREATE INDEX CONCURRENTLY api_keys(client_id, is_active);
CREATE INDEX CONCURRENTLY models(status, provider);
```

#### Caching Strategy
```python
# Redis configuration
CACHE_TTL=1800
CACHE_MAX_SIZE=1000
CACHE_STRATEGY="lru"

# Cache implementation
import redis
import json
import hashlib

class CacheManager:
    def __init__(self):
        self.redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)
    
    async def get(self, key: str):
        cached = await self.redis_client.get(key)
        if cached:
            return json.loads(cached)
        return None
    
    async def set(self, key: str, value: any, ttl: int = 1800):
        await self.redis_client.setex(key, json.dumps(value), ex=ttl)
```

---

## Troubleshooting

### Common Issues and Solutions

#### Service Won't Start
**Problem**: Service fails to start
```bash
# Check service status
sudo systemctl status llm-gateway

# Check logs
sudo journalctl -u llm-gateway -f

# Check port conflicts
sudo netstat -tulpn | grep :3000
```

**Solution**:
1. Check configuration files
2. Verify database connection
3. Check port availability
4. Review system logs

#### High Memory Usage
**Problem**: System using excessive memory
```bash
# Check memory usage
free -h
ps aux --sort=-%mem | head -10

# Check for memory leaks
valgrind --leak-check-full=1 ./scripts/manage-services.sh
```

**Solution**:
1. Optimize database queries
2. Implement connection pooling
3. Add memory limits
4. Profile application code

#### Slow Performance
**Problem**: API responses are slow
```bash
# Check response times
curl -w "https://api.your-domain.com/health"

# Profile database queries
sudo -u postgres EXPLAIN ANALYZE your_query_here

# Check system resources
top -p
iostat -x 1
```

**Solution**:
1. Add database indexes
2. Optimize queries
3. Implement caching
4. Scale horizontally

---

## API Documentation

### API Endpoints

#### Core API
```python
# Authentication
POST /auth/login
POST /auth/refresh

# API Keys
GET /api-keys
POST /api-keys
PUT /api-keys/{key_id}
DELETE /api-keys/{key_id}

# Models
GET /models
POST /models/{model_id}/load
POST /models/{model_id}/unload
DELETE /models/{model_id}

# Chat Completions
POST /chat/completions
POST /chat/completions/stream

# Usage Statistics
GET /stats/usage
GET /stats/overview
GET /stats/performance
```

#### Admin API
```python
# Client Management
GET /admin/clients
POST /admin/clients
PUT /admin/clients/{client_id}
DELETE /admin/clients/{client_id}

# System Management
GET /admin/system/status
POST /admin/system/restart
GET /admin/system/config
```

---

## License Information

### MIT License
This software is licensed under the MIT License. You are free to:

- Use
- Copy
- Modify
- Distribute
- Subliclicense
- Private use

### Commercial License
For commercial use, contact us for licensing options.

### Support
- **Email**: support@llm-gateway.com
- **Documentation**: https://docs.llm-gateway.com
- **Community**: https://github.com/your-org/llm-api-gateway
- **Issues**: https://github.com/your-org/llm-api-gateway/issues

---

## Deployment Checklist

### Pre-Deployment Checklist
- [ ] Hardware requirements met
- [ ] Software dependencies installed
- [ ] Database configured
- [ ] Security configured
- [ ] SSL certificates obtained
- [ ] Firewall configured
- [ ] Monitoring set up
- [ ] Backup strategy implemented
- [ ] Load testing completed
- [ ] Documentation reviewed

### Post-Deployment Checklist
- [ ] Services running properly
- [ ] Health checks passing
- [ ] Monitoring active
- [ ] Alerts configured
- [ ] Backup schedule set
- [ ] Performance metrics collected
- [ ] SSL certificates valid
- [ ] Firewall rules active
- [ ] Load balancer configured (if applicable)
- [ ] Documentation accessible

### Scaling Recommendations

#### Horizontal Scaling
- **Load Balancer**: Nginx or HAProxy
- **Session Affinity**: Configure for WebSocket connections
- **Database Replication**: PostgreSQL streaming replication
- **Cache Consistency**: Redis Cluster

#### Vertical Scaling
- **Server Upgrade**: Increase CPU and memory
- **Model Optimization**: Use quantized models
- **Connection Pooling**: Optimize database connections

---

This deployment guide provides everything needed to deploy a production-ready LLM API Gateway system with comprehensive monitoring, security, and scalability.