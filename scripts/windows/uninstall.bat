@echo off
echo Uninstalling LLM API Gateway...
echo.

REM Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

REM Stop services
echo Stopping services...
call stop-services.bat

REM Remove desktop shortcut
echo Removing desktop shortcut...
if exist "%USERPROFILE%\Desktop\LLM API Gateway.lnk" (
    del "%USERPROFILE%\Desktop\LLM API Gateway.lnk"
)

REM Remove virtual environment
echo Removing virtual environment...
if exist "venv" (
    rmdir /s /q venv
)

REM Remove log files
echo Removing log files...
if exist "logs" (
    rmdir /s /q logs
)

REM Remove data files
echo Removing data files...
if exist "data" (
    rmdir /s /q data
)

REM Ask about removing PostgreSQL
echo.
echo Do you want to uninstall PostgreSQL? (y/n)
set /p uninstall_pg=
if /i "%uninstall_pg%"=="y" (
    echo Uninstalling PostgreSQL...
    start /wait msiexec /x {postgresql-guid} /quiet
)

REM Ask about removing Redis
echo.
echo Do you want to uninstall Redis? (y/n)
set /p uninstall_redis=
if /i "%uninstall_redis%"=="y" (
    echo Uninstalling Redis...
    start /wait msiexec /x {redis-guid} /quiet
)

REM Ask about removing Ollama
echo.
echo Do you want to uninstall Ollama? (y/n)
set /p uninstall_ollama=
if /i "%uninstall_ollama%"=="y" (
    echo Uninstalling Ollama...
    start /wait "" "%PROGRAMFILES%\Ollama\uninstall.exe" /S
)

REM Ask about removing installation directory
echo.
echo Do you want to remove the installation directory? (y/n)
set /p remove_dir=
if /i "%remove_dir%"=="y" (
    cd ..
    rmdir /s /q "%SCRIPT_DIR%"
)

echo.
echo Uninstallation completed.
echo.
pause