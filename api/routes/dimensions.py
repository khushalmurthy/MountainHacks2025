"""
Manual dimension entry endpoints.
"""
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Dict, Any
import os

from core.config import settings
from services.dummy_scaler import DummyScaler
from services.brand_comparison import BrandComparison
from services.fit_scorer import FitScorer
from services.progress_tracker import ProgressTracker

router = APIRouter()
progress_tracker = ProgressTracker()

class DimensionInput(BaseModel):
    height: float  # in cm
    chest: Optional[float] = None  # in cm
    waist: Optional[float] = None  # in cm
    hips: Optional[float] = None  # in cm
    shoulder_width: Optional[float] = None  # in cm
    inseam: Optional[float] = None  # in cm
    arm_length: Optional[float] = None  # in cm

@router.post("/create-model")
async def create_model_from_dimensions(dimensions: DimensionInput):
    """
    Create a 3D model from manual dimension input.
    Scales the baseline crash dummy to match user dimensions.
    """
    import uuid
    from fastapi import BackgroundTasks
    
    try:
        # Generate job ID
        job_id = str(uuid.uuid4())
        
        # Set initial progress immediately so frontend can see it
        progress_tracker.update_progress(job_id, "initializing", 5, "Starting model creation...")
        
        # Start background processing
        scaler = DummyScaler()
        scaler.scale_dummy_async(job_id, dimensions.dict(), progress_tracker)
        
        return {
            "job_id": job_id,
            "status": "processing",
            "message": "Model creation started",
            "model_path": f"/api/v1/model/{job_id}",
            "dimensions": dimensions.dict()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/progress/{job_id}")
async def get_dimension_progress(job_id: str):
    """
    Get progress information for dimension-based model creation.
    """
    # Check if model exists (completed)
    model_path = os.path.join(settings.MODEL_DIR, f"{job_id}.obj")
    if os.path.exists(model_path):
        progress_tracker.clear_progress(job_id)
        return {
            "job_id": job_id,
            "status": "completed",
            "progress": 100,
            "message": "Model created successfully",
            "model_path": f"/api/v1/model/{job_id}"
        }
    
    progress = progress_tracker.get_progress(job_id)
    
    if not progress:
        return {
            "job_id": job_id,
            "status": "processing",
            "stage": "initializing",
            "progress": 5,
            "message": "Initializing model creation..."
        }
    
    # Ensure status is set to processing if not completed
    if progress.get("status") != "error":
        progress["status"] = "processing"
    
    return progress

@router.post("/compare-brands")
async def compare_brands(dimensions: DimensionInput, brand: Optional[str] = Query(None)):
    """
    Compare user dimensions with brand size charts.
    Returns fit scores and recommendations.
    """
    try:
        comparison = BrandComparison()
        results = await comparison.compare_dimensions(dimensions.dict(), brand)
        
        scorer = FitScorer()
        fit_scores = scorer.calculate_fit_scores(dimensions.dict(), results)
        
        return {
            "dimensions": dimensions.dict(),
            "comparisons": results,
            "fit_scores": fit_scores,
            "recommendations": scorer.get_recommendations(fit_scores)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/brands")
async def get_available_brands():
    """
    Get list of available brands for comparison.
    """
    comparison = BrandComparison()
    brands = await comparison.get_available_brands()
    return {"brands": brands}

