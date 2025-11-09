"""
Clothing management endpoints.
"""
from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from typing import Optional, List
import os
import uuid
from pathlib import Path

from core.config import settings
from services.clothing_processor import ClothingProcessor
from services.clothing_fitter import ClothingFitter

router = APIRouter()

@router.post("/upload")
async def upload_clothing(
    file: UploadFile = File(...),
    clothing_type: str = Form(...),  # e.g., "shirt", "pants", "dress"
    name: Optional[str] = Form(None)
):
    """
    Upload a clothing item as a 2D image.
    """
    # Validate file format
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.SUPPORTED_IMAGE_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported image format. Supported formats: {settings.SUPPORTED_IMAGE_FORMATS}"
        )
    
    # Generate unique ID for clothing item
    clothing_id = str(uuid.uuid4())
    clothing_path = os.path.join(settings.CLOTHING_DIR, f"{clothing_id}{file_ext}")
    
    # Save uploaded image
    try:
        with open(clothing_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving clothing image: {str(e)}")
    
    # Process clothing image
    processor = ClothingProcessor()
    processed_data = processor.process_clothing_image(clothing_path, clothing_type)
    
    return {
        "clothing_id": clothing_id,
        "name": name or file.filename,
        "type": clothing_type,
        "status": "processed",
        "data": processed_data
    }

@router.post("/try-on/{model_id}")
async def try_on_clothing(
    model_id: str,
    clothing_id: str = Form(...),
    position: Optional[str] = Form("auto")  # "auto", "top", "bottom", "full"
):
    """
    Place clothing on a 3D body model.
    """
    model_path = os.path.join(settings.MODEL_DIR, f"{model_id}.obj")
    if not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail="Model not found")
    
    # Find clothing image
    clothing_path = None
    for ext in settings.SUPPORTED_IMAGE_FORMATS:
        potential_path = os.path.join(settings.CLOTHING_DIR, f"{clothing_id}{ext}")
        if os.path.exists(potential_path):
            clothing_path = potential_path
            break
    
    if not clothing_path:
        raise HTTPException(status_code=404, detail="Clothing item not found")
    
    # Fit clothing to model
    fitter = ClothingFitter()
    fitted_model_path = fitter.fit_clothing_to_model(
        model_path,
        clothing_path,
        model_id,
        clothing_id,
        position
    )
    
    return {
        "model_id": model_id,
        "clothing_id": clothing_id,
        "fitted_model_path": f"/api/v1/model/{model_id}_clothing_{clothing_id}.obj",
        "status": "success"
    }

@router.get("/list")
async def list_clothing():
    """
    List all available clothing items.
    """
    clothing_items = []
    
    for filename in os.listdir(settings.CLOTHING_DIR):
        if any(filename.lower().endswith(ext) for ext in settings.SUPPORTED_IMAGE_FORMATS):
            clothing_id = Path(filename).stem
            clothing_items.append({
                "clothing_id": clothing_id,
                "filename": filename
            })
    
    return {"clothing_items": clothing_items}

