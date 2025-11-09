# Setup Guide

## Python Version Compatibility

**Important**: This project requires Python 3.11 or 3.12 for full functionality. Python 3.13 is not yet supported by some dependencies (MediaPipe, Open3D).

### Option 1: Use Python 3.11 or 3.12 (Recommended)

1. Install Python 3.11 or 3.12 using Homebrew:
```bash
brew install python@3.11
# or
brew install python@3.12
```

2. Create a virtual environment with the specific Python version:
```bash
python3.11 -m venv venv
# or
python3.12 -m venv venv
```

3. Activate the virtual environment:
```bash
source venv/bin/activate
```

4. Install dependencies:
```bash
pip install -r requirements-python311.txt
```

### Option 2: Use Python 3.13 (Limited Functionality)

If you must use Python 3.13, the API will run but 3D reconstruction will use a fallback method (less accurate):

1. Create virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install available dependencies:
```bash
pip install -r requirements.txt
```

Note: MediaPipe and Open3D will not be available, so 3D reconstruction will use basic image processing fallback.

## Installation Steps

1. **Create virtual environment** (see above for Python version)

2. **Activate virtual environment**:
```bash
source venv/bin/activate
```

3. **Install dependencies**:
```bash
# For Python 3.11/3.12 (recommended)
pip install -r requirements-python311.txt

# For Python 3.13 (limited functionality)
pip install -r requirements.txt
```

4. **Create upload directories** (automatically created on first run, or manually):
```bash
mkdir -p uploads/videos
mkdir -p uploads/models
mkdir -p uploads/clothing
```

5. **Run the server**:
```bash
python3 app.py
```

Or use the startup script:
```bash
./run.sh
```

## Troubleshooting

### "pip: command not found"
Use `pip3` instead of `pip`, or use `python3 -m pip`.

### "externally-managed-environment" error
You must use a virtual environment. Create one with:
```bash
python3 -m venv venv
source venv/bin/activate
```

### MediaPipe/Open3D installation fails
These packages don't support Python 3.13 yet. Use Python 3.11 or 3.12 instead.

### Import errors after installation
Make sure you've activated the virtual environment:
```bash
source venv/bin/activate
```

## Verifying Installation

After installation, verify everything works:

```bash
python3 -c "import fastapi; import cv2; import numpy; print('Core packages OK')"
```

For full functionality (Python 3.11/3.12):
```bash
python3 -c "import mediapipe; import open3d; print('All packages OK')"
```

