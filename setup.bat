@echo off
REM Quick Start Script for Health Questionnaire Analyzer on Windows

echo.
echo ==========================================
echo Health Questionnaire Analyzer - Setup
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js from https://nodejs.org/
    pause
    exit /b 1
)

echo Python version:
python --version

echo Node.js version:
node --version

echo.
echo Step 1: Setting up Backend...
cd backend

if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Checking for Tesseract OCR (needed for scanned PDFs)...
where tesseract >nul 2>&1
if errorlevel 1 (
    echo Tesseract not found in PATH.
    echo The app will auto-detect it if installed at:
    echo   %%LOCALAPPDATA%%\Programs\Tesseract-OCR\tesseract.exe
    echo.
    echo If you need to process scanned PDFs, install from:
    echo   https://github.com/UB-Mannheim/tesseract/wiki
)

echo.
echo Step 2: Setting up Frontend...
cd ..\frontend

echo Installing npm dependencies...
call npm install

if not exist .env (
    echo Creating .env from template...
    copy .env.example .env
)

cd ..

echo.
echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo To run the application:
echo.
echo Terminal 1 - Backend:
echo   cd backend
echo   venv\Scripts\activate.bat
echo   python main.py
echo   (Running on http://localhost:7865)
echo.
echo Terminal 2 - Frontend:
echo   cd frontend
echo   npm run dev
echo   (Running on http://localhost:3453)
echo.
echo Then open http://localhost:3453 in your browser
echo.
echo Before running, make sure you've configured backend\.env
echo.
pause
