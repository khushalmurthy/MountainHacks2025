# 3D Body Reconstruction Frontend

React frontend for the 3D Body Reconstruction & Virtual Try-On application.

## Features

- **Video Upload**: Upload videos for 3D body reconstruction
- **3D Model Viewer**: View reconstructed 3D body models
- **Clothing Closet**: Upload and manage clothing items
- **Virtual Try-On**: Try on clothing on 3D models
- **Size Recommendations**: Get clothing size recommendations based on body measurements

## Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

## Running the Development Server

```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Building for Production

```bash
npm run build
```

The built files will be in the `dist` directory.

## Requirements

- Node.js 16+ and npm
- Backend API running on `http://localhost:8000`

## Project Structure

```
frontend/
├── src/
│   ├── components/      # React components
│   │   ├── VideoUpload.jsx
│   │   ├── ModelViewer.jsx
│   │   ├── Closet.jsx
│   │   └── Recommendations.jsx
│   ├── services/       # API service layer
│   │   └── api.js
│   ├── App.jsx          # Main app component
│   └── main.jsx         # Entry point
├── package.json
└── vite.config.js
```

