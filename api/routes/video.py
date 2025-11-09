"""
Video processing endpoints.
"""
from fastapi import APIRouter, File, UploadFile, HTTPException, BackgroundTasks
from typing import Optional
import os
import uuid
from pathlib import Path

from core.config import settings
from services.video_processor import VideoProcessor
from services.reconstruction import BodyReconstructor
from services.progress_tracker import ProgressTracker

router = APIRouter()
progress_tracker = ProgressTracker()

@router.post("/upload")
async def upload_video(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """
    Upload a video file for 3D body reconstruction.
    """
    # Validate file format
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in settings.SUPPORTED_VIDEO_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported video format. Supported formats: {settings.SUPPORTED_VIDEO_FORMATS}"
        )
    
    # Generate unique ID for this processing job
    job_id = str(uuid.uuid4())
    video_path = os.path.join(settings.VIDEO_DIR, f"{job_id}{file_ext}")
    
    # Save uploaded video
    try:
        with open(video_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving video: {str(e)}")
    
    # Start background processing
    background_tasks.add_task(process_video_reconstruction, job_id, video_path)
    
    return {
        "job_id": job_id,
        "status": "processing",
        "message": "Video uploaded successfully. Processing started."
    }

@router.get("/status/{job_id}")
async def get_processing_status(job_id: str):
    """
    Get the status of a video processing job.
    """
    model_path = os.path.join(settings.MODEL_DIR, f"{job_id}.obj")
    
    if os.path.exists(model_path):
        # Clear progress file when completed
        progress_tracker.clear_progress(job_id)
        return {
            "job_id": job_id,
            "status": "completed",
            "model_path": f"/api/v1/model/{job_id}"
        }
    else:
        # Get current progress
        progress = progress_tracker.get_progress(job_id)
        if progress:
            return {
                "job_id": job_id,
                "status": "processing",
                "stage": progress.get("stage", "unknown"),
                "progress": progress.get("progress", 0),
                "message": progress.get("message", "Processing...")
            }
        else:
            return {
                "job_id": job_id,
                "status": "processing",
                "stage": "initializing",
                "progress": 0,
                "message": "Video is still being processed"
            }

@router.get("/progress/{job_id}")
async def get_progress(job_id: str):
    """
    Get detailed progress information for a video processing job.
    """
    progress = progress_tracker.get_progress(job_id)
    
    if not progress:
        return {
            "job_id": job_id,
            "status": "not_found",
            "message": "Progress information not available"
        }
    
    return progress

def process_video_reconstruction(job_id: str, video_path: str):
    """
    Background task to process video and create 3D model.
    """
    try:
        progress_tracker.update_progress(job_id, "initializing", 5, "Starting video processing...")
        
        processor = VideoProcessor()
        reconstructor = BodyReconstructor()
        
        # Extract frames from video
        progress_tracker.update_progress(job_id, "extracting_frames", 15, "Extracting frames from video...")
        frames = processor.extract_frames(video_path)
        
        if len(frames) < settings.MIN_FRAMES_FOR_RECONSTRUCTION:
            raise ValueError(f"Insufficient frames. Need at least {settings.MIN_FRAMES_FOR_RECONSTRUCTION} frames.")
        
        progress_tracker.update_progress(job_id, "extracting_frames", 30, f"Extracted {len(frames)} frames")
        
        # Reconstruct 3D body model
        progress_tracker.update_progress(job_id, "detecting_pose", 40, "Detecting body pose in frames...")
        model_path = reconstructor.reconstruct_from_frames(frames, job_id, progress_tracker)
        
        progress_tracker.update_progress(job_id, "completed", 100, "Processing complete!")
        
        return model_path
    except Exception as e:
        progress_tracker.update_progress(job_id, "error", 0, f"Error: {str(e)}")
        print(f"Error processing video {job_id}: {str(e)}")
        raise

