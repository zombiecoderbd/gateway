@echo off
echo Updating LLM API Gateway...
echo.

REM Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

REM Check if virtual environment exists
if not exist "venv" (
    echo ERROR: Virtual environment not found. Please run install.bat first.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Update pip
echo Updating pip...
python -m pip install --upgrade pip

REM Update Python dependencies
echo Updating Python dependencies...
pip install -r requirements.txt --upgrade
pip install -r requirements-llamacpp.txt --upgrade

REM Update Node.js dependencies
echo Updating Node.js dependencies...
npm update

REM Pull latest code
echo Updating source code...
git pull origin main

REM Update Ollama models
echo Updating Ollama models...
ollama pull llama2:latest
ollama pull codellama:latest
ollama pull mistral:latest

echo.
echo Update completed successfully!
echo.
pause