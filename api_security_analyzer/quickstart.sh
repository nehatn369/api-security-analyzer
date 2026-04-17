#!/bin/bash
# Quick Start Guide for API Security Analyzer

echo "🛡️  API Security Analyzer - Quick Start"
echo "======================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi
echo "✓ Python installed: $(python3 --version)"

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found. Please install Node.js 16+"
    exit 1
fi
echo "✓ Node.js installed: $(node --version)"

# Backend Setup
echo ""
echo "📦 Setting up Backend..."
cd backend
cp .env.example .env
echo "⚠️  Please edit backend/.env with your API keys (OPENAI_API_KEY or ANTHROPIC_API_KEY)"
pip install -r requirements.txt
echo "✓ Backend dependencies installed"

# Frontend Setup
echo ""
echo "📦 Setting up Frontend..."
cd ../frontend
npm install
echo "✓ Frontend dependencies installed"

echo ""
echo "🚀 Ready to start!"
echo ""
echo "Terminal 1 - Start Backend:"
echo "  cd backend && python main.py"
echo ""
echo "Terminal 2 - Start Frontend:"
echo "  cd frontend && npm run dev"
echo ""
echo "Then open: http://localhost:5173"
echo ""
