#!/bin/bash

# Startup script for the 3D Body Reconstruction API

echo "Starting 3D Body Reconstruction & Virtual Try-On API..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip3 install -r requirements.txt

# Create upload directories
mkdir -p uploads/videos
mkdir -p uploads/models
mkdir -p uploads/clothing

# Start the server
echo ""
echo "Starting server on http://localhost:8000"
echo "API documentation available at http://localhost:8000/docs"
echo ""
python3 app.py

