@echo off
REM Setup virtual environment for Windows

echo Creating virtual environment...
python -m venv venv

echo Upgrading pip...
venv\Scripts\python.exe -m pip install --upgrade pip setuptools wheel

echo Installing dependencies...
venv\Scripts\python.exe -m pip install -r requirements.txt

echo.
echo ============================================
echo Virtual environment setup complete!
echo ============================================
echo.
echo Run (any shell):
echo   python src\main.py          (auto-uses venv)
echo   run.bat
echo.
echo Activate venv:
echo   cmd:        venv\Scripts\activate.bat
echo   PowerShell: .\venv\Scripts\Activate.ps1
echo.
pause
