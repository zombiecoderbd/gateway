@echo off
echo Testing LLM API Gateway Installation...
echo.

REM Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

REM Check if virtual environment exists
if not exist "venv" (
    echo ERROR: Virtual environment not found.
    set /a TEST_RESULT+=1
) else (
    echo [OK] Virtual environment found.
)

REM Check if .env file exists
if not exist ".env" (
    echo ERROR: .env file not found.
    set /a TEST_RESULT+=1
) else (
    echo [OK] .env file found.
)

REM Check if requirements files exist
if not exist "requirements.txt" (
    echo ERROR: requirements.txt not found.
    set /a TEST_RESULT+=1
) else (
    echo [OK] requirements.txt found.
)

if not exist "requirements-llamacpp.txt" (
    echo ERROR: requirements-llamacpp.txt not found.
    set /a TEST_RESULT+=1
) else (
    echo [OK] requirements-llamacpp.txt found.
)

REM Check if API gateway files exist
if not exist "examples\api-gateway\main.py" (
    echo ERROR: API gateway main.py not found.
    set /a TEST_RESULT+=1
) else (
    echo [OK] API gateway main.py found.
)

REM Test Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not installed or not in PATH.
    set /a TEST_RESULT+=1
) else (
    echo [OK] Python is installed.
    python --version
)

REM Test Node.js installation
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js not installed or not in PATH.
    set /a TEST_RESULT+=1
) else (
    echo [OK] Node.js is installed.
    node --version
)

REM Test Git installation
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Git not installed or not in PATH.
    set /a TEST_RESULT+=1
) else (
    echo [OK] Git is installed.
    git --version
)

REM Test Ollama installation
ollama --version >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Ollama not installed or not in PATH.
    echo You can install Ollama separately if needed.
) else (
    echo [OK] Ollama is installed.
    ollama --version
)

REM Test Redis installation
redis-cli --version >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Redis not installed or not in PATH.
    echo You can install Redis separately if needed.
) else (
    echo [OK] Redis is installed.
    redis-cli --version
)

REM Test virtual environment
if exist "venv" (
    echo.
    echo Testing virtual environment...
    call venv\Scripts\activate.bat
    
    REM Test if required packages are installed
    python -c "import fastapi" >nul 2>&1
    if %errorlevel% neq 0 (
        echo ERROR: FastAPI not installed in virtual environment.
        set /a TEST_RESULT+=1
    ) else (
        echo [OK] FastAPI is installed.
    )
    
    python -c "import asyncpg" >nul 2>&1
    if %errorlevel% neq 0 (
        echo ERROR: asyncpg not installed in virtual environment.
        set /a TEST_RESULT+=1
    ) else (
        echo [OK] asyncpg is installed.
    )
    
    python -c "import redis" >nul 2>&1
    if %errorlevel% neq 0 (
        echo ERROR: redis not installed in virtual environment.
        set /a TEST_RESULT+=1
    ) else (
        echo [OK] redis is installed.
    )
    
    call venv\Scripts\deactivate.bat
)

REM Test service connectivity
echo.
echo Testing service connectivity...

REM Test Ollama
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Ollama service not running or not accessible.
    echo Start Ollama with: ollama serve
) else (
    echo [OK] Ollama service is running.
)

REM Test Redis
redis-cli ping >nul 2>&1
if %errorlevel% neq 0 (
    echo WARNING: Redis service not running or not accessible.
    echo Start Redis with: redis-server
) else (
    echo [OK] Redis service is running.
)

REM Test API Gateway (if running)
curl -s http://localhost:3000/health >nul 2>&1
if %errorlevel% neq 0 (
    echo INFO: API Gateway not running.
    echo Start API Gateway with: start-services.bat
) else (
    echo [OK] API Gateway is running.
)

echo.
echo ========================================
echo Test Results
echo ========================================
echo.

if %TEST_RESULT% equ 0 (
    echo All critical tests passed!
    echo Your installation appears to be working correctly.
) else (
    echo Some tests failed. Please check the errors above.
    echo You may need to run install.bat again or fix specific issues.
)

echo.
echo Next steps:
echo 1. Start services: start-services.bat
echo 2. Open browser: http://localhost:3000
echo 3. Check API docs: http://localhost:3000/docs
echo.
pause