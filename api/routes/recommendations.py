"""
Clothing recommendations based on body dimensions.
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, List
import os

from core.config import settings
from services.recommendation_engine import RecommendationEngine

router = APIRouter()

@router.get("/{model_id}/recommendations")
async def get_clothing_recommendations(
    model_id: str,
    clothing_type: Optional[str] = None
):
    """
    Get clothing size recommendations based on body dimensions.
    """
    model_path = os.path.join(settings.MODEL_DIR, f"{model_id}.obj")
    
    if not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail="Model not found")
    
    # Extract dimensions
    from services.dimension_extractor import DimensionExtractor
    extractor = DimensionExtractor()
    dimensions = extractor.extract_dimensions(model_path)
    
    # Get recommendations
    engine = RecommendationEngine()
    recommendations = engine.get_recommendations(dimensions, clothing_type)
    
    return {
        "model_id": model_id,
        "body_dimensions": dimensions,
        "recommendations": recommendations
    }

@router.get("/{model_id}/size-chart")
async def get_size_chart(model_id: str):
    """
    Get recommended size chart based on body measurements.
    """
    model_path = os.path.join(settings.MODEL_DIR, f"{model_id}.obj")
    
    if not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail="Model not found")
    
    from services.dimension_extractor import DimensionExtractor
    extractor = DimensionExtractor()
    dimensions = extractor.extract_dimensions(model_path)
    
    engine = RecommendationEngine()
    size_chart = engine.generate_size_chart(dimensions)
    
    return {
        "model_id": model_id,
        "measurements": dimensions,
        "recommended_sizes": size_chart
    }

