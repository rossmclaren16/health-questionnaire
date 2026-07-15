#!/bin/bash

# Quick Start Script for Health Questionnaire Analyzer on macOS/Linux

echo ""
echo "=========================================="
echo "Health Questionnaire Analyzer - Setup"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed"
    echo "Please install Node.js from https://nodejs.org/"
    exit 1
fi

echo "Python version:"
python3 --version

echo "Node.js version:"
node --version

echo ""
echo "Step 1: Setting up Backend..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "Checking for Tesseract OCR (needed for scanned PDFs)..."
if ! command -v tesseract &> /dev/null; then
    echo "Tesseract not found. Install with:"
    echo "  macOS: brew install tesseract poppler"
    echo "  Ubuntu/Debian: sudo apt-get install tesseract-ocr poppler-utils"
    echo "  Fedora: sudo dnf install tesseract poppler-utils"
fi

cd ..

echo ""
echo "Step 2: Setting up Frontend..."
cd frontend

echo "Installing npm dependencies..."
npm install

if [ ! -f ".env" ]; then
    echo "Creating .env from template..."
    cp .env.example .env
fi

cd ..

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "To run the application:"
echo ""
echo "Terminal 1 - Backend:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  python main.py"
echo "  (Running on http://localhost:7865)"
echo ""
echo "Terminal 2 - Frontend:"
echo "  cd frontend"
echo "  npm run dev"
echo "  (Running on http://localhost:3453)"
echo ""
echo "Then open http://localhost:3453 in your browser"
echo ""
echo "Before running, make sure you've configured backend/.env"
echo ""
