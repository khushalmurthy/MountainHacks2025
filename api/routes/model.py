"""
3D model endpoints.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from typing import Optional
import os

from core.config import settings

router = APIRouter()

@router.get("/{model_id}")
async def get_model(model_id: str, format: Optional[str] = "obj"):
    """
    Retrieve a 3D model by ID.
    Returns the model file in the requested format.
    """
    model_path = os.path.join(settings.MODEL_DIR, f"{model_id}.{format}")
    
    if not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail="Model not found")
    
    return FileResponse(
        model_path,
        media_type="application/octet-stream",
        filename=f"{model_id}.{format}"
    )

@router.get("/{model_id}/info")
async def get_model_info(model_id: str):
    """
    Get metadata about a 3D model.
    """
    model_path = os.path.join(settings.MODEL_DIR, f"{model_id}.obj")
    
    if not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail="Model not found")
    
    # Load model and extract info
    from services.model_loader import ModelLoader
    loader = ModelLoader()
    info = loader.get_model_info(model_path)
    
    return {
        "model_id": model_id,
        "info": info
    }

@router.get("/{model_id}/dimensions")
async def get_body_dimensions(model_id: str):
    """
    Extract body dimensions from the 3D model.
    """
    model_path = os.path.join(settings.MODEL_DIR, f"{model_id}.obj")
    
    if not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail="Model not found")
    
    from services.dimension_extractor import DimensionExtractor
    extractor = DimensionExtractor()
    dimensions = extractor.extract_dimensions(model_path)
    
    return {
        "model_id": model_id,
        "dimensions": dimensions
    }

