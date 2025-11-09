"""
Main FastAPI application for 3D body reconstruction and virtual try-on system.
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional, List
import uvicorn
import os

from api.routes import video, model, clothing, recommendations, dimensions
from core.config import settings

app = FastAPI(
    title="3D Body Reconstruction & Virtual Try-On API",
    description="Backend API for video-based 3D body reconstruction and virtual clothing try-on",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(video.router, prefix="/api/v1/video", tags=["Video Processing"])
app.include_router(model.router, prefix="/api/v1/model", tags=["3D Model"])
app.include_router(clothing.router, prefix="/api/v1/clothing", tags=["Clothing"])
app.include_router(recommendations.router, prefix="/api/v1/recommendations", tags=["Recommendations"])
app.include_router(dimensions.router, prefix="/api/v1/dimensions", tags=["Dimensions"])

@app.get("/")
async def root():
    return {"message": "3D Body Reconstruction & Virtual Try-On API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)

