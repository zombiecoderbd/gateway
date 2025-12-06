# LLM API Gateway - Windows Native Installation

## Quick Start

### 1. Start All Services
```batch
.\scripts\windows\start-services.bat
```

### 2. Access Admin Panel
Open your browser and go to:
```
http://localhost:3001/admin
```

Or directly:
```
file:///H:/WSL/projects/Gateway/public/admin/index.html
```

### 3. Check Service Status
```powershell
.\test\check_servers.ps1
```

### 4. Monitor Services
```powershell
.\monitoring\monitor_services.ps1
```

For continuous monitoring:
```powershell
.\monitoring\monitor_services.ps1 -Continuous
```

## Service URLs

- **API Gateway**: http://127.0.0.1:3000
- **API Docs**: http://127.0.0.1:3000/docs
- **llama.cpp Server**: http://127.0.0.1:8155
- **Next.js Frontend**: http://127.0.0.1:3001
- **WebSocket Server**: http://127.0.0.1:3003
- **Admin Panel**: http://localhost:3001/admin (or open public/admin/index.html)

## Stop Services
```batch
.\scripts\windows\stop-services.bat
```

## Log Files
All logs are in the `logs\` folder:
- `api_gateway.log` - API Gateway logs
- `llamacpp_server.log` - llama.cpp server logs
- `websocket_server.log` - WebSocket server logs
- `nextjs.log` - Next.js frontend logs
- `monitoring.log` - Monitoring script logs

## Troubleshooting

### API Gateway not starting
- Check `logs\api_gateway_error.log`
- Ensure SQLite database file can be created
- Check if port 3000 is already in use

### WebSocket Server not starting
- Check `logs\websocket_server_error.log`
- Ensure socket.io is installed: `npm install socket.io`
- Check if port 3003 is already in use

### Services not responding
- Run `.\test\check_servers.ps1` to check status
- Check log files in `logs\` folder
- Restart services: Stop and start again

## Configuration

### Environment Variables
Set these in `start-services.bat` or as system environment variables:
- `DATABASE_URL` - Database connection (default: sqlite:///./llm_gateway.db)
- `REDIS_URL` - Redis connection (optional)
- `OLLAMA_URL` - Ollama service URL (default: http://localhost:11434)
- `LLAMA_CPP_URL` - llama.cpp service URL (default: http://localhost:8155)

## Support

For issues, check:
1. Log files in `logs\` folder
2. Service status: `.\test\check_servers.ps1`
3. Monitoring: `.\monitoring\monitor_services.ps1`

