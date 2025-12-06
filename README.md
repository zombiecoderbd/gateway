# LLM API Gateway - Docker Optional Installation

## Overview

This document provides a comprehensive guide for installing the LLM API Gateway with **optional Docker support**. You can choose between:

1. **Docker Installation** - Containerized, easy to manage, consistent across platforms
2. **Native Installation** - Direct system installation, maximum performance, full control

## Quick Start

### Option 1: Docker Installation (Recommended for Beginners)

```bash
# Clone the repository
git clone https://github.com/your-org/llm-api-gateway.git
cd llm-api-gateway

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Start all services
docker-compose up --build -d

# Verify installation
curl http://localhost:3000/health
```

### Option 2: Native Installation (Recommended for Advanced Users)

#### Windows

```bash
# Run the installer (as Administrator)
.\scripts\windows\install.bat

# Start services
.\scripts\windows\start-services.bat

# Test installation
.\scripts\windows\test-installation.bat
```

#### Linux

```bash
# Run the installer (as root)
sudo ./scripts/linux/install.sh

# Check service status
llm-gateway-status

# Test installation
sudo ./scripts/linux/test-installation.sh
```

## Installation Methods Comparison

| Feature | Docker Installation | Native Installation |
|----------|-------------------|-------------------|
| **Ease of Use** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Performance** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Portability** | ⭐⭐⭐⭐⭐ | ⭐⭐ |
| **Control** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Maintenance** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Resource Usage** | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Security** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

## Detailed Installation Guides

### Docker Installation

#### Prerequisites
- Docker Engine 24.0+
- Docker Compose 2.20+
- Git 2.25+

#### Steps
1. Install Docker Desktop (Windows) or Docker Engine (Linux)
2. Clone the repository
3. Configure environment variables
4. Run `docker-compose up --build -d`
5. Verify with `curl http://localhost:3000/health`

#### Docker Services
- **API Gateway**: Port 3000
- **Ollama**: Port 8007
- **llama.cpp**: Port 8155
- **PostgreSQL**: Port 5432
- **Redis**: Port 6379
- **Grafana**: Port 3001
- **Prometheus**: Port 9090

### Native Installation

#### Windows Native Installation

**Prerequisites:**
- Windows 10/11 (64-bit)
- Python 3.11+
- Node.js 18+
- Git 2.25+

**Automated Installation:**
```bash
# Run as Administrator
.\scripts\windows\install.bat
```

**Manual Installation:**
1. Install Python 3.11+, Node.js 18+, Git
2. Install PostgreSQL, Redis (optional)
3. Install Ollama, llama.cpp
4. Clone repository and setup virtual environment
5. Install Python dependencies
6. Configure environment
7. Start services

**Management Scripts:**
- `start-services.bat` - Start all services
- `stop-services.bat` - Stop all services
- `update.bat` - Update installation
- `test-installation.bat` - Test installation
- `uninstall.bat` - Remove installation

#### Linux Native Installation

**Prerequisites:**
- Ubuntu 20.04+ / CentOS 8+ / RHEL 8+
- Python 3.11+, Node.js 18+, Git
- Build tools (gcc, make, cmake)

**Automated Installation:**
```bash
# Run as root
sudo ./scripts/linux/install.sh
```

**Manual Installation:**
1. Install system packages (Python, Node.js, Git)
2. Install PostgreSQL, Redis
3. Install Ollama, llama.cpp
4. Create service user and directories
5. Clone repository and setup virtual environment
6. Install Python dependencies
7. Configure environment and systemd services
8. Start services

**Management Scripts:**
- `llm-gateway-start` - Start services
- `llm-gateway-stop` - Stop services
- `llm-gateway-restart` - Restart services
- `llm-gateway-status` - Check status
- `update.sh` - Update installation
- `test-installation.sh` - Test installation
- `uninstall.sh` - Remove installation

## Configuration

### Environment Variables

Both installation methods use the same `.env` file:

```env
# Database Configuration
DATABASE_URL=postgresql://llm_user:llm_password@localhost:5432/llm_db
# Or for SQLite: DATABASE_URL=sqlite:///./llm_gateway.db

# Redis Configuration
REDIS_URL=redis://localhost:6379

# Model Services
OLLAMA_URL=http://localhost:11434  # Docker: http://ollama:8007
LLAMA_CPP_URL=http://localhost:8080  # Docker: http://llama-cpp:8155

# API Gateway
API_HOST=0.0.0.0
API_PORT=3000

# Authentication
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production

# Security
CORS_ORIGINS=["http://localhost:3000", "http://localhost:3001"]
ALLOWED_HOSTS=["localhost", "127.0.0.1"]

# Logging
LOG_LEVEL=INFO
LOG_FILE_PATH=./logs/api-gateway.log  # Linux: /var/log/llm-gateway/api-gateway.log
```

### Port Configuration

| Service | Docker Port | Native Port | Description |
|----------|-------------|--------------|-------------|
| API Gateway | 3000 | 3000 | Main API endpoint |
| Ollama | 8007 | 11434 | Model service |
| llama.cpp | 8155 | 8080 | Model service |
| PostgreSQL | 5432 | 5432 | Database |
| Redis | 6379 | 6379 | Cache |
| Grafana | 3001 | - | Monitoring dashboard |
| Prometheus | 9090 | - | Metrics collection |

## Service Management

### Docker Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Rebuild services
docker-compose up --build -d

# Scale services
docker-compose up -d --scale api-gateway=3
```

### Native Commands

#### Windows

```bash
# Start services
.\scripts\windows\start-services.bat

# Stop services
.\scripts\windows\stop-services.bat

# Update services
.\scripts\windows\update.bat

# Test installation
.\scripts\windows\test-installation.bat
```

#### Linux

```bash
# Start services
llm-gateway-start

# Stop services
llm-gateway-stop

# Restart services
llm-gateway-restart

# Check status
llm-gateway-status

# View logs
journalctl -u llm-gateway -f

# Update services
sudo ./scripts/linux/update.sh

# Test installation
sudo ./scripts/linux/test-installation.sh
```

## Monitoring and Logging

### Docker Monitoring

- **Grafana Dashboard**: http://localhost:3001
- **Prometheus Metrics**: http://localhost:9090
- **Container Logs**: `docker-compose logs -f`

### Native Monitoring

- **System Logs**: `journalctl -u llm-gateway -f`
- **Application Logs**: `/var/log/llm-gateway/api-gateway.log`
- **Service Status**: `llm-gateway-status`

## Troubleshooting

### Common Issues

1. **Port Conflicts**
   ```bash
   # Check port usage
   netstat -tulpn | grep :3000
   lsof -i :3000
   ```

2. **Permission Issues**
   ```bash
   # Linux: Fix permissions
   sudo chown -R llm-gateway:llm-gateway /opt/llm-api-gateway
   
   # Windows: Run as Administrator
   ```

3. **Service Failures**
   ```bash
   # Docker: Check logs
   docker-compose logs api-gateway
   
   # Native: Check service status
   systemctl status llm-gateway
   journalctl -u llm-gateway -n 50
   ```

### Health Checks

```bash
# Test API Gateway
curl http://localhost:3000/health

# Test model services
curl http://localhost:11434/api/tags  # Native Ollama
curl http://localhost:8007/api/tags   # Docker Ollama
curl http://localhost:8080/health     # Native llama.cpp
curl http://localhost:8155/health     # Docker llama.cpp
```

## Performance Optimization

### Docker Optimization

```yaml
# docker-compose.yml
services:
  api-gateway:
    deploy:
      resources:
        limits:
          memory: 2G
        reservations:
          memory: 1G
    environment:
      - PYTHONUNBUFFERED=1
      - WORKERS=4
```

### Native Optimization

```bash
# System limits
echo "* soft nofile 64000" >> /etc/security/limits.conf
echo "* hard nofile 64000" >> /etc/security/limits.conf

# Kernel parameters
echo "vm.max_map_count=262144" >> /etc/sysctl.conf
echo "net.core.somaxconn=65535" >> /etc/sysctl.conf
sysctl -p
```

## Security Considerations

### Docker Security

- Use non-root containers
- Limit container capabilities
- Use Docker secrets for sensitive data
- Regularly update base images

### Native Security

- Create dedicated service user
- Use systemd for service management
- Configure firewall rules
- Regular system updates

## Migration Between Installation Types

### From Docker to Native

1. Export data from Docker containers
2. Stop Docker services
3. Install native dependencies
4. Import data to native services
5. Update configuration

### From Native to Docker

1. Export data from native services
2. Stop native services
3. Install Docker
4. Import data to Docker containers
5. Update configuration

## Support

### Documentation

- **API Reference**: http://localhost:3000/docs
- **Architecture Diagrams**: `/docs/System_Architecture_Diagrams.md`
- **Installation Guides**: 
  - `/docs/Windows_Installation_Guide.md`
  - `/docs/Linux_Installation_Guide.md`

### Community Support

- **GitHub Issues**: https://github.com/your-org/llm-api-gateway/issues
- **Discussions**: https://github.com/your-org/llm-api-gateway/discussions

### Professional Support

- **Email**: support@your-org.com
- **Documentation**: https://docs.your-org.com

## Choosing the Right Installation Method

### Choose Docker if:
- ✅ You're new to the technology stack
- ✅ You want easy setup and maintenance
- ✅ You need consistent environments across platforms
- ✅ You're deploying to multiple servers
- ✅ You prefer containerized applications

### Choose Native if:
- ✅ You need maximum performance
- ✅ You want full control over the system
- ✅ You're familiar with system administration
- ✅ You need to customize the installation
- ✅ You prefer direct system integration

Both methods provide the same functionality and API endpoints. The choice depends on your specific requirements and expertise level.# gateway
