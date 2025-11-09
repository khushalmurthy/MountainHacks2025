# Complete Setup Guide - Full Stack Application

## ✅ What's Been Created

### Backend (✅ Ready)
- FastAPI backend running on `http://localhost:8000`
- All API endpoints functional
- Video processing, 3D reconstruction, clothing management, recommendations

### Frontend (✅ Code Complete - Needs Node.js)
- React application with Vite
- All components created:
  - Video Upload
  - 3D Model Viewer
  - Clothing Closet
  - Virtual Try-On
  - Size Recommendations
- API service layer connected to backend

## 🚀 Quick Start

### Step 1: Install Node.js (Required for Frontend)

**On macOS:**
```bash
brew install node
```

**Or download from:** https://nodejs.org/

Verify installation:
```bash
node --version
npm --version
```

### Step 2: Start Backend

```bash
cd /Users/akshithvattem/mh_hacks
source venv/bin/activate
python3 app.py
```

Backend will run on: **http://localhost:8000**

### Step 3: Install Frontend Dependencies

```bash
cd frontend
npm install
```

### Step 4: Start Frontend

```bash
npm run dev
```

Frontend will run on: **http://localhost:3000**

## 📁 Project Structure

```
mh_hacks/
├── app.py                    # Backend API
├── frontend/                 # React frontend
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── services/         # API service layer
│   │   └── App.jsx           # Main app
│   └── package.json
├── api/                      # API routes
├── services/                 # Backend services
└── core/                     # Configuration
```

## 🌐 Access Points

Once both servers are running:

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

## 🎯 Features

1. **Upload Video** - Upload videos for 3D body reconstruction
2. **View 3D Model** - See your reconstructed 3D body model
3. **Clothing Closet** - Upload and manage clothing items
4. **Virtual Try-On** - Try on clothing on your 3D model
5. **Size Recommendations** - Get size recommendations based on body measurements

## 📝 Notes

- Backend must be running before starting frontend
- Frontend connects to backend via API calls
- All endpoints are configured and ready to use

