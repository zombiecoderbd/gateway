@echo off
REM Start all LLM API Gateway services (Native Windows Installation)
REM This script starts all services without Docker

echo ========================================
echo Starting LLM API Gateway Services
echo ========================================
echo.

REM Get the script directory
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%\..\.."

REM Create logs directory if it doesn't exist
if not exist "logs" mkdir logs

REM Set environment variables for localhost
set DATABASE_URL=sqlite:///./llm_gateway.db
set REDIS_URL=
set OLLAMA_URL=http://localhost:11434
set LLAMA_CPP_URL=http://localhost:8155
set API_HOST=127.0.0.1
set API_PORT=3000

echo [1/4] Starting llama.cpp server (port 8155)...
start "llama.cpp Server" /MIN cmd /c "cd examples\api-gateway && py -m uvicorn server:app --host 127.0.0.1 --port 8155 --log-level info > ..\..\logs\llamacpp_server.log 2> ..\..\logs\llamacpp_server_error.log"
timeout /t 3 /nobreak >nul

echo [2/4] Starting API Gateway (port 3000)...
start "API Gateway" /MIN cmd /c "cd examples\api-gateway && py -m uvicorn main:app --host 127.0.0.1 --port 3000 --log-level info > ..\..\logs\api_gateway.log 2> ..\..\logs\api_gateway_error.log"
timeout /t 3 /nobreak >nul

echo [3/4] Starting WebSocket server (port 3003)...
start "WebSocket Server" /MIN cmd /c "cd examples\websocket && node --loader tsx server.ts > ..\..\logs\websocket_server.log 2> ..\..\logs\websocket_server_error.log"
timeout /t 3 /nobreak >nul

echo [4/4] Starting Next.js frontend (port 3001)...
start "Next.js Frontend" /MIN cmd /c "npm run dev -- -p 3001 > logs\nextjs.log 2> logs\nextjs_error.log"
timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo Services Started
echo ========================================
echo.
echo Services:
echo   - llama.cpp Server:    http://127.0.0.1:8155
echo   - API Gateway:         http://127.0.0.1:3000
echo   - WebSocket Server:     http://127.0.0.1:3003
echo   - Next.js Frontend:     http://127.0.0.1:3001
echo.
echo Logs are in the 'logs' folder
echo.
echo To check service status, run: .\test\check_servers.ps1
echo To stop services, run: .\scripts\windows\stop-services.bat
echo.
pause

