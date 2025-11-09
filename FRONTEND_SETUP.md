# Frontend Setup Instructions

## Prerequisites

You need Node.js and npm installed to run the frontend.

### Install Node.js

**On macOS (using Homebrew):**
```bash
brew install node
```

**Or download from:**
https://nodejs.org/

## Installation Steps

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Start the development server:**
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Quick Start Script

You can also use the provided script:
```bash
./start_frontend.sh
```

## Make Sure Backend is Running

Before starting the frontend, make sure the backend is running on `http://localhost:8000`:

```bash
# In another terminal
cd /Users/akshithvattem/mh_hacks
source venv/bin/activate
python3 app.py
```

## Troubleshooting

### "npm: command not found"
Install Node.js first (see above).

### Port 3000 already in use
Change the port in `frontend/vite.config.js` or stop the process using port 3000.

### CORS errors
Make sure the backend is running and CORS is enabled (it should be by default).

