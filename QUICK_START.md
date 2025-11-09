# Quick Start Guide

## Current Status

You're using Python 3.13, which has limited compatibility with some packages. Here's what works and what doesn't:

### ✅ Installed and Working:
- FastAPI (API framework)
- Uvicorn (ASGI server)
- OpenCV (video/image processing)
- NumPy, SciPy, Pillow
- All other core dependencies

### ❌ Not Available (Python 3.13):
- MediaPipe (pose detection) - Use Python 3.11/3.12 for this
- Open3D (3D processing) - Use Python 3.11/3.12 for this

## Running the API (Current Setup)

The API will run but with limited 3D reconstruction functionality:

```bash
# Activate virtual environment
source venv/bin/activate

# Start the server
python3 app.py
```

The API will be available at `http://localhost:8000`

## For Full Functionality

To get full 3D reconstruction working, you need Python 3.11 or 3.12:

```bash
# Install Python 3.11
brew install python@3.11

# Create new virtual environment
python3.11 -m venv venv311
source venv311/bin/activate

# Install all dependencies
pip install -r requirements-python311.txt
```

## Testing the API

Even without MediaPipe/Open3D, you can test:
- Video upload endpoint
- Clothing upload endpoint
- API documentation at http://localhost:8000/docs

3D reconstruction will use a fallback method (less accurate) when MediaPipe is not available.

