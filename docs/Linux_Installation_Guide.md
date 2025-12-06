# Linux Installation Guide (Docker Optional)

## Overview

This guide provides two installation methods for the LLM API Gateway on Linux:
1. **Docker Installation** (Recommended for beginners)
2. **Native Installation** (For advanced users who want full control)

## Prerequisites

### System Requirements
- **Operating System**: Ubuntu 20.04+ / CentOS 8+ / RHEL 8+ / Debian 11+
- **Architecture**: 64-bit (x86_64)
- **Memory**: Minimum 8GB RAM (16GB recommended)
- **Storage**: Minimum 50GB free disk space
- **Processor**: Modern CPU with virtualization support
- **Network**: Stable internet connection

### Required Software
1. **Python 3.11+** (for native installation)
2. **Node.js 18+** (for frontend)
3. **Git** (v2.25.0 or higher)
4. **Build tools** (gcc, make, cmake)
5. **Docker Engine** (optional, for Docker installation)

---

## Method 1: Docker Installation (Recommended)

### Step 1: Install Docker Engine

#### Ubuntu/Debian

```bash
# Update system packages
sudo apt update
sudo apt upgrade -y

# Install required packages
sudo apt install -y \
    apt-transport-https \
    ca-certificates \
    curl \
    gnupg \
    lsb-release \
    software-properties-common

# Add Docker's official GPG key
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Set up the repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Enable Docker service
sudo systemctl enable docker
sudo systemctl start docker
```

#### CentOS/RHEL/Fedora

```bash
# Update system packages
sudo dnf update -y

# Install required packages
sudo dnf install -y \
    curl \
    gnupg \
    lsb-release \
    gcc \
    make \
    wget \
    dnf-plugins-core

# Add Docker's official GPG key
sudo rpm --import https://download.docker.com/linux/centos/gpg

# Add Docker repository
sudo dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo

# Install Docker Engine
sudo dnf install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Enable Docker service
sudo systemctl enable docker
sudo systemctl start docker
```

### Step 2: Verify Docker Installation

```bash
docker --version
docker-compose --version
docker run hello-world
```

### Step 3: Clone and Configure

```bash
# Clone repository
git clone https://github.com/your-org/llm-api-gateway.git
cd llm-api-gateway

# Configure environment
cp .env.example .env
nano .env

# Start services
docker-compose up --build -d

# Verify installation
curl -X GET "http://localhost:3000/health"
```

---

## Method 2: Native Installation (Advanced)

### Step 1: Install Python

#### Ubuntu/Debian

```bash
# Install Python and development tools
sudo apt update
sudo apt install -y python3.11 python3.11-dev python3-pip python3-venv
sudo apt install -y build-essential libssl-dev libffi-dev

# Set Python 3.11 as default
sudo update-alternatives --install /usr/bin/python python /usr/bin/python3.11 1
sudo update-alternatives --install /usr/bin/pip pip /usr/bin/pip3 1

# Verify installation
python --version
pip --version
```

#### CentOS/RHEL/Fedora

```bash
# Install Python and development tools
sudo dnf update -y
sudo dnf groupinstall -y "Development Tools"
sudo dnf install -y python3.11 python3.11-devel python3-pip

# Set Python 3.11 as default
sudo alternatives --install /usr/bin/python python /usr/bin/python3.11 1
sudo alternatives --install /usr/bin/pip pip /usr/bin/pip3 1

# Verify installation
python --version
pip --version
```

### Step 2: Install Node.js

#### Using NodeSource Repository

```bash
# Add NodeSource repository
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -

# Install Node.js
sudo apt install -y nodejs

# Or for CentOS/RHEL:
curl -fsSL https://rpm.nodesource.com/setup_18.x | sudo bash -
sudo dnf install -y nodejs

# Verify installation
node --version
npm --version
```

### Step 3: Install Git

#### Ubuntu/Debian

```bash
sudo apt install -y git
```

#### CentOS/RHEL/Fedora

```bash
sudo dnf install -y git
```

### Step 4: Install Database

#### Option A: PostgreSQL (Recommended)

```bash
# Ubuntu/Debian
sudo apt install -y postgresql postgresql-contrib

# CentOS/RHEL/Fedora
sudo dnf install -y postgresql-server postgresql-contrib

# Initialize database (CentOS/RHEL)
sudo postgresql-setup --initdb

# Start and enable PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database and user
sudo -u postgres psql << EOF
CREATE DATABASE llm_db;
CREATE USER llm_user WITH PASSWORD 'llm_password';
GRANT ALL PRIVILEGES ON DATABASE llm_db TO llm_user;
ALTER USER llm_user CREATEDB;
\q
EOF

# Verify connection
psql -h localhost -U llm_user -d llm_db -c "SELECT version();"
```

#### Option B: SQLite (Simpler)

```bash
# Install SQLite
sudo apt install -y sqlite3 libsqlite3-dev

# Or for CentOS/RHEL
sudo dnf install -y sqlite sqlite-devel

# Install Python SQLite binding
pip install pysqlite3-binary
```

### Step 5: Install Redis

#### Ubuntu/Debian

```bash
# Install Redis
sudo apt install -y redis-server

# Configure Redis
sudo nano /etc/redis/redis.conf
# Set: requirepass redis_password
# Set: bind 127.0.0.1

# Start and enable Redis
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Verify Redis
redis-cli ping
```

#### CentOS/RHEL/Fedora

```bash
# Install Redis
sudo dnf install -y redis

# Configure Redis
sudo nano /etc/redis.conf
# Set: requirepass redis_password
# Set: bind 127.0.0.1

# Start and enable Redis
sudo systemctl start redis
sudo systemctl enable redis

# Verify Redis
redis-cli ping
```

### Step 6: Install Build Tools

```bash
# Ubuntu/Debian
sudo apt install -y build-essential cmake git wget

# CentOS/RHEL/Fedora
sudo dnf groupinstall -y "Development Tools"
sudo dnf install -y cmake git wget
```

### Step 7: Install Model Services

#### Install Ollama

```bash
# Download and install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Start Ollama service
sudo systemctl start ollama
sudo systemctl enable ollama

# Download models
ollama pull llama2
ollama pull codellama
ollama pull mistral

# Verify Ollama
curl -X GET "http://localhost:11434/api/tags"
```

#### Install llama.cpp

```bash
# Clone llama.cpp repository
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp

# Build llama.cpp
mkdir build
cd build
cmake .. -DLLAMA_CURL=ON
make -j$(nproc)

# Create models directory
mkdir -p /opt/llm-models
cd /opt/llm-models

# Download a model (example: Mistral 7B Instruct)
wget https://huggingface.co/TheBloke/Mistral-7B-Instruct-v0.2-GGUF/resolve/main/mistral-7b-instruct-v0.2.Q4_K_M.gguf

# Test llama.cpp server
cd /path/to/llama.cpp/build
./llama-server -m /opt/llm-models/mistral-7b-instruct-v0.2.Q4_K_M.gguf --port 8080 --host 0.0.0.0
```

### Step 8: Clone and Configure Project

```bash
# Clone repository
git clone https://github.com/your-org/llm-api-gateway.git
cd llm-api-gateway

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-llamacpp.txt

# Configure environment
cp .env.example .env
nano .env
```

### Step 9: Update .env File

```env
# Database Configuration
DATABASE_URL=postgresql://llm_user:llm_password@localhost:5432/llm_db
# Or for SQLite:
# DATABASE_URL=sqlite:///./llm_gateway.db

# Redis Configuration
REDIS_URL=redis://localhost:6379

# Model Services
OLLAMA_URL=http://localhost:11434
LLAMA_CPP_URL=http://localhost:8080

# API Gateway
API_HOST=0.0.0.0
API_PORT=3000

# Authentication
JWT_SECRET=your-super-secret-jwt-key-change-this-in-production

# Logging
LOG_LEVEL=INFO
LOG_FILE_PATH=/var/log/llm-gateway/api-gateway.log

# Security
CORS_ORIGINS=["http://localhost:3000", "http://localhost:3001"]
ALLOWED_HOSTS=["localhost", "127.0.0.1"]
```

### Step 10: Initialize Database

```bash
# Create log directory
sudo mkdir -p /var/log/llm-gateway
sudo chown $USER:$USER /var/log/llm-gateway

# Initialize database tables
python examples/api-gateway/init_db.py
```

### Step 11: Start Services

#### Method A: Start Services Manually

```bash
# Terminal 1: Start Redis
redis-server

# Terminal 2: Start Ollama (if not running as service)
ollama serve

# Terminal 3: Start llama.cpp Server
cd /path/to/llama.cpp/build
./llama-server -m /opt/llm-models/mistral-7b-instruct-v0.2.Q4_K_M.gguf --port 8080 --host 0.0.0.0

# Terminal 4: Start API Gateway
cd /path/to/llm-api-gateway
source venv/bin/activate
python examples/api-gateway/main.py
```

#### Method B: Use Systemd Services

```bash
# Create systemd service files
sudo nano /etc/systemd/system/llm-gateway.service
```

**Content for llm-gateway.service:**
```ini
[Unit]
Description=LLM API Gateway
After=network.target postgresql.service redis.service ollama.service
Wants=postgresql.service redis.service ollama.service

[Service]
Type=simple
User=llm-gateway
Group=llm-gateway
WorkingDirectory=/opt/llm-api-gateway
Environment=PATH=/opt/llm-api-gateway/venv/bin
ExecStart=/opt/llm-api-gateway/venv/bin/python examples/api-gateway/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Create service user
sudo useradd -r -s /bin/false llm-gateway
sudo usermod -a -G llm-gateway $USER

# Set ownership
sudo chown -R llm-gateway:llm-gateway /opt/llm-api-gateway
sudo chown -R llm-gateway:llm-gateway /var/log/llm-gateway

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable llm-gateway
sudo systemctl start llm-gateway

# Check service status
sudo systemctl status llm-gateway
```

### Step 12: Verify Installation

```bash
# Test API Gateway
curl -X GET "http://localhost:3000/health"

# Test Model Services
curl -X GET "http://localhost:11434/api/tags"
curl -X GET "http://localhost:8080/health"

# Access Web Interfaces
# API Gateway: http://localhost:3000
# API Documentation: http://localhost:3000/docs
# Ollama: http://localhost:11434
```

---

## Linux Service Configuration

### Create Systemd Services

#### API Gateway Service

```bash
sudo nano /etc/systemd/system/llm-gateway.service
```

```ini
[Unit]
Description=LLM API Gateway
After=network.target postgresql.service redis.service ollama.service
Wants=postgresql.service redis.service ollama.service

[Service]
Type=simple
User=llm-gateway
Group=llm-gateway
WorkingDirectory=/opt/llm-api-gateway
Environment=PATH=/opt/llm-api-gateway/venv/bin
EnvironmentFile=/opt/llm-api-gateway/.env
ExecStart=/opt/llm-api-gateway/venv/bin/python examples/api-gateway/main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

#### llama.cpp Server Service

```bash
sudo nano /etc/systemd/system/llamacpp-server.service
```

```ini
[Unit]
Description=llama.cpp Server
After=network.target

[Service]
Type=simple
User=llm-gateway
Group=llm-gateway
ExecStart=/opt/llama.cpp/build/llama-server -m /opt/llm-models/mistral-7b-instruct-v0.2.Q4_K_M.gguf --port 8080 --host 0.0.0.0
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

#### Enable Services

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable services
sudo systemctl enable llm-gateway
sudo systemctl enable llamacpp-server

# Start services
sudo systemctl start llm-gateway
sudo systemctl start llamacpp-server

# Check status
sudo systemctl status llm-gateway
sudo systemctl status llamacpp-server
```

### Configure Log Rotation

```bash
# Create logrotate configuration
sudo nano /etc/logrotate.d/llm-gateway
```

```
/var/log/llm-gateway/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 llm-gateway llm-gateway
    postrotate
        systemctl reload llm-gateway
    endscript
}
```

---

## Performance Optimization

### System Optimization

```bash
# Configure system limits
sudo nano /etc/security/limits.conf
```

```
* soft nofile 64000
* hard nofile 64000
llm-gateway soft nofile 64000
llm-gateway hard nofile 64000
```

```bash
# Configure kernel parameters
sudo nano /etc/sysctl.conf
```

```
vm.max_map_count=262144
net.core.somaxconn=65535
net.ipv4.tcp_max_syn_backlog=65535
```

```bash
# Apply kernel parameters
sudo sysctl -p
```

### Database Optimization

```bash
# PostgreSQL optimization
sudo -u postgres psql -d llm_db << EOF
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.9;
ALTER SYSTEM SET wal_buffers = '16MB';
ALTER SYSTEM SET default_statistics_target = 100;
SELECT pg_reload_conf();
EOF
```

### Redis Optimization

```bash
# Redis configuration
sudo nano /etc/redis/redis.conf
```

```
maxmemory 512mb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

---

## Security Configuration

### Firewall Configuration

```bash
# Ubuntu/Debian (UFW)
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw allow 3000/tcp
sudo ufw allow 8080/tcp
sudo ufw allow 11434/tcp
sudo ufw enable

# CentOS/RHEL (firewalld)
sudo firewall-cmd --permanent --add-service=ssh
sudo firewall-cmd --permanent --add-port=80/tcp
sudo firewall-cmd --permanent --add-port=443/tcp
sudo firewall-cmd --permanent --add-port=3000/tcp
sudo firewall-cmd --permanent --add-port=8080/tcp
sudo firewall-cmd --permanent --add-port=11434/tcp
sudo firewall-cmd --reload
```

### SSL/TLS Configuration

```bash
# Install Nginx for SSL termination
sudo apt install -y nginx

# Create Nginx configuration
sudo nano /etc/nginx/sites-available/llm-gateway
```

```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /path/to/certificate.crt;
    ssl_certificate_key /path/to/private.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/llm-gateway /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## Monitoring and Logging

### System Monitoring

```bash
# Install monitoring tools
sudo apt install -y htop iotop nethogs

# Monitor system resources
htop
iotop
nethogs
```

### Application Monitoring

```bash
# Check service logs
sudo journalctl -u llm-gateway -f
sudo journalctl -u llamacpp-server -f

# Check application logs
tail -f /var/log/llm-gateway/api-gateway.log
```

### Performance Monitoring

```bash
# Create monitoring script
sudo nano /usr/local/bin/llm-monitor.sh
```

```bash
#!/bin/bash
echo "=== LLM Gateway Status ==="
systemctl is-active llm-gateway
systemctl is-active llamacpp-server
systemctl is-active postgresql
systemctl is-active redis

echo "=== Resource Usage ==="
ps aux | grep -E "(llm-gateway|llama-server)" | grep -v grep

echo "=== Network Connections ==="
netstat -tulpn | grep -E "(3000|8080|11434)"

echo "=== Disk Usage ==="
df -h /opt/llm-api-gateway
df -h /opt/llm-models
```

```bash
# Make script executable
sudo chmod +x /usr/local/bin/llm-monitor.sh

# Run monitoring script
sudo llm-monitor.sh
```

---

## Troubleshooting

### Common Issues

1. **Port Conflicts**
   ```bash
   sudo netstat -tulpn | grep :3000
   sudo lsof -i :3000
   ```

2. **Permission Issues**
   ```bash
   sudo chown -R llm-gateway:llm-gateway /opt/llm-api-gateway
   sudo chmod +x /opt/llm-api-gateway/venv/bin/python
   ```

3. **Database Connection Issues**
   ```bash
   sudo -u postgres psql -h localhost -U llm_user -d llm_db -c "SELECT 1;"
   ```

4. **Memory Issues**
   ```bash
   free -h
   ps aux --sort=-%mem | head -10
   ```

### Debug Commands

```bash
# Check service status
sudo systemctl status llm-gateway
sudo systemctl status llamacpp-server

# Check logs
sudo journalctl -u llm-gateway -n 50
sudo journalctl -u llamacpp-server -n 50

# Test network connectivity
curl -v http://localhost:3000/health
curl -v http://localhost:8080/health
```

---

## Maintenance

### Regular Updates

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Update Python packages
source /opt/llm-api-gateway/venv/bin/activate
pip install --upgrade -r requirements.txt

# Update models
ollama pull llama2:latest
ollama pull codellama:latest
```

### Backup and Recovery

```bash
# Create backup script
sudo nano /usr/local/bin/llm-backup.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/opt/backups/llm-gateway"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup database
pg_dump -h localhost -U llm_user llm_db > "$BACKUP_DIR/db_backup_$DATE.sql"

# Backup configuration
tar -czf "$BACKUP_DIR/config_backup_$DATE.tar.gz" /opt/llm-api-gateway/.env /etc/systemd/system/llm-gateway.service

# Remove old backups (keep last 7 days)
find "$BACKUP_DIR" -name "*.sql" -mtime +7 -delete
find "$BACKUP_DIR" -name "*.tar.gz" -mtime +7 -delete

echo "Backup completed: $DATE"
```

```bash
# Make script executable
sudo chmod +x /usr/local/bin/llm-backup.sh

# Add to crontab
sudo crontab -e
# Add: 0 2 * * * /usr/local/bin/llm-backup.sh
```

---

## Choosing Between Docker and Native Installation

### Choose Docker if:
- You're new to the technology stack
- You want easy setup and maintenance
- You need consistent environments across different systems
- You're deploying to multiple platforms
- You prefer containerized applications

### Choose Native if:
- You need maximum performance
- You want full control over the system
- You're familiar with Linux system administration
- You need to customize the installation
- You prefer direct system integration

Both methods provide the same functionality, so choose based on your comfort level and requirements. Native installation typically offers better performance, while Docker provides easier management and portability.

---

## Next Steps

After successful installation:

1. **Test the API**
   - Use the provided client example
   - Test all endpoints

2. **Configure Monitoring**
   - Set up comprehensive logging
   - Configure performance monitoring

3. **Deploy Applications**
   - Start building applications
   - Test with different models

4. **Scale the System**
   - Configure load balancing
   - Set up multiple instances

---

## Support

For additional support:

1. **Check Documentation**
   - Review the complete documentation
   - Check API reference

2. **Community Support**
   - Visit GitHub repository for issues
   - Join community forums

3. **Professional Support**
   - Contact development team
   - Consider enterprise support