@echo off
REM Quick run script for Windows

echo.
echo ========================================
echo Tree Evolution Simulation
echo ========================================
echo.

REM Check if venv exists
if not exist venv (
    echo Virtual environment not found!
    echo Running setup_env.bat first...
    call setup_env.bat
)

REM Run the application
echo Starting simulation...
echo.
venv\Scripts\python.exe src\main.py

pause
