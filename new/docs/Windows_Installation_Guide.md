# Windows Installation Guide (Docker Optional)

## Overview

This guide provides two installation methods for the LLM API Gateway on Windows:
1. **Docker Installation** (Recommended for beginners)
2. **Native Installation** (For advanced users who want full control)

## Prerequisites

### System Requirements
- **Operating System**: Windows 10 (version 2004 or higher) or Windows 11
- **Architecture**: 64-bit (x64)
- **Memory**: Minimum 8GB RAM (16GB recommended)
- **Storage**: Minimum 50GB free disk space
- **Processor**: Modern CPU with virtualization support

### Required Software
1. **Python 3.11+** (for native installation)
2. **Node.js 18+** (for frontend)
3. **Git** (v2.40.0 or higher)
4. **PowerShell** (v5.1+ or PowerShell 7+)
5. **Windows Terminal** (recommended, optional)
6. **Docker Desktop** (optional, for Docker installation)

---

## Method 1: Docker Installation (Recommended)

### Step 1: Install Docker Desktop

1. **Download Docker Desktop**
   - Visit [Docker Desktop for Windows](https://www.docker.com/products/docker-desktop/)
   - Download the latest stable version

2. **Install Docker Desktop**
   - Run the installer as Administrator
   - Follow the installation wizard
   - Select "Use WSL 2 based engine" when prompted
   - Reboot your computer when prompted

3. **Verify Docker Installation**
   ```powershell
   docker --version
   docker-compose --version
   ```

4. **Start Docker Desktop**
   - Launch Docker Desktop from the Start menu
   - Wait for the Docker engine to start (green icon in system tray)

### Step 2: Clone and Configure

1. **Clone the Repository**
   ```powershell
   git clone https://github.com/your-org/llm-api-gateway.git
   cd llm-api-gateway
   ```

2. **Configure Environment**
   ```powershell
   copy .env.example .env
   notepad .env
   ```

3. **Start Services**
   ```powershell
   docker-compose up --build -d
   ```

4. **Verify Installation**
   ```powershell
   curl -X GET "http://localhost:3000/health"
   ```

---

## Method 2: Native Installation (Advanced)

### Step 1: Install Python

1. **Download Python**
   - Visit [Python.org](https://www.python.org/downloads/windows/)
   - Download Python 3.11 or later

2. **Install Python**
   - Run the installer as Administrator
   - Check "Add Python to PATH"
   - Check "Install for all users"
   - Complete the installation

3. **Verify Python Installation**
   ```powershell
   python --version
   pip --version
   ```

### Step 2: Install Node.js

1. **Download Node.js**
   - Visit [Node.js.org](https://nodejs.org/en/download/)
   - Download the LTS version for Windows

2. **Install Node.js**
   - Run the installer as Administrator
   - Accept default settings
   - Complete the installation

3. **Verify Node.js Installation**
   ```powershell
   node --version
   npm --version
   ```

### Step 3: Install Git

1. **Download Git**
   - Visit [Git for Windows](https://git-scm.com/download/win)
   - Download the latest 64-bit version

2. **Install Git**
   - Run the installer as Administrator
   - Accept default settings
   - Complete the installation

3. **Verify Git Installation**
   ```powershell
   git --version
   ```

### Step 4: Install Database

#### Option A: PostgreSQL (Recommended)

1. **Download PostgreSQL**
   - Visit [EnterpriseDB](https://www.enterprisedb.com/downloads/postgres-postgresql-downloads)
   - Download PostgreSQL 15 or later

2. **Install PostgreSQL**
   - Run the installer as Administrator
   - Set password: `llm_password`
   - Set port: `5432`
   - Complete the installation

3. **Verify PostgreSQL**
   ```powershell
   psql -U postgres -h localhost -c "SELECT version();"
   ```

#### Option B: SQLite (Simpler)

1. **Install SQLite**
   ```powershell
   pip install pysqlite3-binary
   ```

### Step 5: Install Redis

#### Option A: Redis for Windows

1. **Download Redis**
   - Visit [MicrosoftArchive/Redis](https://github.com/microsoftarchive/redis/releases)
   - Download the latest .msi file

2. **Install Redis**
   - Run the installer as Administrator
   - Accept default settings
   - Complete the installation

3. **Verify Redis**
   ```powershell
   redis-cli ping
   ```

#### Option B: Use WSL2 Redis

1. **Install WSL2 Redis**
   ```powershell
   wsl --install -d Ubuntu
   wsl -d Ubuntu
   sudo apt update
   sudo apt install redis-server
   sudo service redis-server start
   ```

### Step 6: Install Model Services

#### Install Ollama

1. **Download Ollama**
   ```powershell
   curl -L https://ollama.com/download/ollama-windows-amd64.zip -o ollama.zip
   Expand-Archive ollama.zip -DestinationPath C:\
   ```

2. **Install Ollama**
   ```powershell
   cd C:\ollama
   .\ollama.exe setup
   ```

3. **Start Ollama Service**
   ```powershell
   .\ollama.exe serve
   ```

4. **Download Models**
   ```powershell
   .\ollama.exe pull llama2
   .\ollama.exe pull codellama
   .\ollama.exe pull mistral
   ```

#### Install llama.cpp

1. **Build llama.cpp**
   ```powershell
   git clone https://github.com/ggerganov/llama.cpp.git
   cd llama.cpp
   mkdir build
   cd build
   cmake .. -DLLAMA_CURL=ON
   cmake --build . --config Release
   ```

2. **Download Models**
   ```powershell
   # Download GGUF models from Hugging Face
   # Example: mistral-7b-instruct-v0.2.Q4_K_M.gguf
   ```

### Step 7: Clone and Configure Project

1. **Clone Repository**
   ```powershell
   git clone https://github.com/your-org/llm-api-gateway.git
   cd llm-api-gateway
   ```

2. **Create Virtual Environment**
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Install Python Dependencies**
   ```powershell
   pip install -r requirements.txt
   pip install -r requirements-llamacpp.txt
   ```

4. **Configure Environment**
   ```powershell
   copy .env.example .env
   notepad .env
   ```

5. **Update .env File**
   ```env
   # Database Configuration
   DATABASE_URL=postgresql://postgres:llm_password@localhost:5432/llm_db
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
   ```

### Step 8: Initialize Database

1. **Initialize Database Tables**
   ```powershell
   python examples/api-gateway/init_db.py
   ```

### Step 9: Start Services

#### Method A: Start Services Manually

1. **Start Redis**
   ```powershell
   redis-server
   ```

2. **Start Ollama** (in new terminal)
   ```powershell
   ollama serve
   ```

3. **Start llama.cpp Server** (in new terminal)
   ```powershell
   cd llama.cpp
   .\build\Release\llama-server.exe -m models\mistral-7b-instruct-v0.2.Q4_K_M.gguf --port 8080 --host 0.0.0.0
   ```

4. **Start API Gateway** (in new terminal)
   ```powershell
   cd llm-api-gateway
   .\venv\Scripts\activate
   python examples/api-gateway/main.py
   ```

#### Method B: Use PowerShell Scripts

1. **Create Start Script**
   ```powershell
   # Create start-services.ps1
   @echo off
   echo Starting LLM API Gateway Services...
   
   # Start Redis
   start "Redis" redis-server
   
   # Start Ollama
   start "Ollama" ollama serve
   
   # Start llama.cpp
   start "llama.cpp" cd llama.cpp && .\build\Release\llama-server.exe -m models\mistral-7b-instruct-v0.2.Q4_K_M.gguf --port 8080 --host 0.0.0.0
   
   # Wait for services to start
   timeout /t 10 /nobreak
   
   # Start API Gateway
   cd llm-api-gateway
   .\venv\Scripts\activate
   python examples/api-gateway/main.py
   ```

2. **Run Start Script**
   ```powershell
   .\start-services.ps1
   ```

### Step 10: Verify Installation

1. **Test API Gateway**
   ```powershell
   curl -X GET "http://localhost:3000/health"
   ```

2. **Test Model Services**
   ```powershell
   curl -X GET "http://localhost:11434/api/tags"
   curl -X GET "http://localhost:8080/health"
   ```

3. **Access Web Interfaces**
   - **API Gateway**: http://localhost:3000
   - **API Documentation**: http://localhost:3000/docs
   - **Ollama**: http://localhost:11434

---

## Windows Service Configuration

### Install API Gateway as Windows Service

1. **Create Service Script**
   ```powershell
   # Create install-service.ps1
   $serviceName = "LLMAPIGateway"
   $servicePath = "C:\llm-api-gateway\service.ps1"
   
   # Create service script
   @"
   cd C:\llm-api-gateway
   .\venv\Scripts\activate
   python examples/api-gateway/main.py
   "@ | Out-File -FilePath $servicePath -Encoding UTF8
   
   # Create Windows service
   New-Service -Name $serviceName -BinaryPathName "powershell.exe -File $servicePath" -DisplayName "LLM API Gateway" -StartupType Automatic
   Start-Service -Name $serviceName
   ```

2. **Install Service**
   ```powershell
   .\install-service.ps1
   ```

### Configure Automatic Startup

1. **Create Startup Script**
   ```powershell
   # Create startup.bat
   @echo off
   cd C:\llm-api-gateway
   start "Redis" redis-server
   start "Ollama" ollama serve
   timeout /t 5 /nobreak
   start "llama.cpp" C:\llama.cpp\build\Release\llama-server.exe -m C:\models\mistral-7b-instruct-v0.2.Q4_K_M.gguf --port 8080 --host 0.0.0.0
   timeout /t 10 /nobreak
   C:\llm-api-gateway\venv\Scripts\activate
   python examples/api-gateway/main.py
   ```

2. **Add to Windows Startup**
   - Press `Win + R`, type `shell:startup`
   - Copy `startup.bat` to the startup folder

---

## Performance Optimization

### System Optimization

1. **Configure Windows Power Settings**
   - Open Power Options
   - Select "High performance" power plan

2. **Configure Windows Defender**
   - Add Python, Node.js, and project directories to exclusions
   - Exclude `.venv`, `node_modules`, and model files

3. **Optimize Virtual Memory**
   - Open System Properties → Advanced → Performance Settings
   - Set custom page file size (1.5x RAM)

### Application Optimization

1. **Configure Python**
   ```powershell
   # Set environment variables
   $env:PYTHONPATH = "C:\llm-api-gateway"
   $env:PYTHONUNBUFFERED = "1"
   ```

2. **Configure Database**
   ```sql
   -- PostgreSQL optimization
   ALTER SYSTEM SET shared_buffers = '256MB';
   ALTER SYSTEM SET effective_cache_size = '1GB';
   ALTER SYSTEM SET maintenance_work_mem = '64MB';
   SELECT pg_reload_conf();
   ```

---

## Troubleshooting

### Common Issues

1. **Port Conflicts**
   ```powershell
   # Check port usage
   netstat -ano | findstr :3000
   netstat -ano | findstr :11434
   netstat -ano | findstr :8080
   ```

2. **Permission Issues**
   ```powershell
   # Run as Administrator
   # Or configure file permissions
   icacls "C:\llm-api-gateway" /grant Users:(OI)(CI)F
   ```

3. **Memory Issues**
   ```powershell
   # Check memory usage
   Get-Process | Sort-Object WorkingSet -Descending | Select-Object -First 10
   ```

4. **Service Failures**
   ```powershell
   # Check Windows Event Log
   Get-EventLog -LogName Application -Source "LLMAPIGateway" -Newest 10
   ```

### Debug Commands

1. **Check Service Status**
   ```powershell
   Get-Service -Name "LLMAPIGateway"
   Get-Service -Name "Redis"
   ```

2. **Test Database Connection**
   ```powershell
   psql -U postgres -h localhost -d llm_db -c "SELECT 1;"
   ```

3. **Test Redis Connection**
   ```powershell
   redis-cli ping
   ```

---

## Maintenance

### Regular Updates

1. **Update Python Packages**
   ```powershell
   .\venv\Scripts\activate
   pip install --upgrade -r requirements.txt
   ```

2. **Update Node.js Packages**
   ```powershell
   npm update
   ```

3. **Update Models**
   ```powershell
   ollama pull llama2:latest
   ollama pull codellama:latest
   ```

### Backup and Recovery

1. **Backup Database**
   ```powershell
   pg_dump -U postgres -h localhost llm_db > backup.sql
   ```

2. **Backup Configuration**
   ```powershell
   copy .env backup-env.txt
   copy C:\llm-api-gateway\config\* C:\backup\config\
   ```

### Monitoring

1. **Windows Performance Monitor**
   - Monitor CPU, Memory, Disk usage
   - Set up alerts for high resource usage

2. **Application Monitoring**
   ```powershell
   # Check API Gateway logs
   Get-Content "C:\llm-api-gateway\logs\api-gateway.log" -Tail 50
   ```

---

## Security Considerations

### Windows Security

1. **User Account Control (UAC)**
   - Keep UAC enabled for security
   - Run services with appropriate privileges

2. **Windows Firewall**
   - Configure firewall rules for ports 3000, 11434, 8080
   - Allow specific applications through firewall

3. **Antivirus Configuration**
   - Add exceptions for Python, Node.js, and project directories
   - Schedule regular scans

### Application Security

1. **Environment Variables**
   - Store sensitive data in environment variables
   - Use Windows Credential Manager for secrets

2. **File Permissions**
   - Restrict access to configuration files
   - Use appropriate file permissions

3. **Network Security**
   - Use HTTPS in production
   - Configure reverse proxy with SSL/TLS

---

## Next Steps

After successful installation:

1. **Test the API**
   - Use the provided client example
   - Test all endpoints

2. **Configure Monitoring**
   - Set up logging and monitoring
   - Configure alerts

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

---

## Choosing Between Docker and Native Installation

### Choose Docker if:
- You're new to the technology stack
- You want easy setup and maintenance
- You need consistent environments
- You're deploying to multiple platforms

### Choose Native if:
- You need maximum performance
- You want full control over the system
- You're familiar with Windows administration
- You need to customize the installation

Both methods provide the same functionality, so choose based on your comfort level and requirements.