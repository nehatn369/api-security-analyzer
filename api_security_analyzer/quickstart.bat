@echo off
REM Quick Start Guide for API Security Analyzer (Windows)

echo 🛡️  API Security Analyzer - Quick Start
echo ======================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python not found. Please install Python 3.8+
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo ✓ Python installed: %PYTHON_VERSION%

REM Check Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Node.js not found. Please install Node.js 16+
    exit /b 1
)
for /f "tokens=*" %%i in ('node --version') do set NODE_VERSION=%%i
echo ✓ Node.js installed: %NODE_VERSION%

REM Backend Setup
echo.
echo 📦 Setting up Backend...
cd backend
if not exist .env (
    copy .env.example .env
)
echo ⚠️  Please edit backend\.env with your API keys
pip install -r requirements.txt
echo ✓ Backend dependencies installed
cd ..

REM Frontend Setup
echo.
echo 📦 Setting up Frontend...
cd frontend
call npm install
echo ✓ Frontend dependencies installed
cd ..

echo.
echo 🚀 Ready to start!
echo.
echo PowerShell Terminal 1 - Start Backend:
echo   cd backend; python main.py
echo.
echo PowerShell Terminal 2 - Start Frontend:
echo   cd frontend; npm run dev
echo.
echo Then open: http://localhost:5173
echo.
pause
