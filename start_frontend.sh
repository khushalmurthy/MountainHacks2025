#!/bin/bash

# Startup script for the frontend

echo "Starting Frontend Development Server..."
echo ""

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

echo ""
echo "Starting development server on http://localhost:3000"
echo "Make sure the backend is running on http://localhost:8000"
echo ""

npm run dev

