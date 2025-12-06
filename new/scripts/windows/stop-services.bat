@echo off
REM Stop all LLM API Gateway services

echo ========================================
echo Stopping LLM API Gateway Services
echo ========================================
echo.

REM Stop Python processes (API Gateway and llama.cpp)
echo Stopping Python services...
taskkill /FI "WINDOWTITLE eq llama.cpp Server*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq API Gateway*" /T /F >nul 2>&1
taskkill /FI "IMAGENAME eq python.exe" /T /F >nul 2>&1

REM Stop Node processes (WebSocket and Next.js)
echo Stopping Node services...
taskkill /FI "WINDOWTITLE eq WebSocket Server*" /T /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Next.js Frontend*" /T /F >nul 2>&1
taskkill /FI "IMAGENAME eq node.exe" /T /F >nul 2>&1

REM Wait a moment
timeout /t 2 /nobreak >nul

REM Check if any processes are still running
echo.
echo Checking for remaining processes...
tasklist /FI "IMAGENAME eq python.exe" 2>nul | find /I "python.exe" >nul
if %errorlevel% equ 0 (
    echo WARNING: Some Python processes are still running
    tasklist /FI "IMAGENAME eq python.exe"
)

tasklist /FI "IMAGENAME eq node.exe" 2>nul | find /I "node.exe" >nul
if %errorlevel% equ 0 (
    echo WARNING: Some Node processes are still running
    tasklist /FI "IMAGENAME eq node.exe"
)

echo.
echo ========================================
echo Services Stopped
echo ========================================
echo.
pause

