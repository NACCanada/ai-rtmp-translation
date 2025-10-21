#!/bin/bash

# Setup script for AI RTMP Translation

echo "=================================="
echo "AI RTMP Translation - Setup"
echo "=================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Check if FFmpeg is installed
echo ""
echo "Checking FFmpeg..."
if command -v ffmpeg &> /dev/null; then
    echo "FFmpeg is installed: $(ffmpeg -version | head -n 1)"
else
    echo "ERROR: FFmpeg is not installed!"
    echo "Please install FFmpeg:"
    echo "  macOS: brew install ffmpeg"
    echo "  Linux: sudo apt install ffmpeg"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created"
else
    echo "Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo ""
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo ".env file created - please review and customize"
fi

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p models/piper
mkdir -p liturgy_data
mkdir -p training_data
mkdir -p fine_tuned_models
mkdir -p temp_audio
mkdir -p logs

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Install and start an RTMP server (MediaMTX or nginx-rtmp)"
echo "2. Review and customize .env file if needed"
echo "3. Run: python app.py"
echo "4. Open http://localhost:5000 in your browser"
echo ""
echo "For MediaMTX installation:"
echo "  Download from: https://github.com/bluenviron/mediamtx/releases"
echo ""
