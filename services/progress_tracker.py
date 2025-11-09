"""
Progress tracking service for video processing jobs.
"""
import os
import json
from typing import Dict, Optional
from datetime import datetime

class ProgressTracker:
    """Tracks progress of video processing jobs."""
    
    def __init__(self):
        self.progress_dir = "uploads/progress"
        os.makedirs(self.progress_dir, exist_ok=True)
    
    def update_progress(self, job_id: str, stage: str, progress: int, message: str = ""):
        """
        Update progress for a job.
        
        Args:
            job_id: Job identifier
            stage: Current processing stage
            progress: Progress percentage (0-100)
            message: Optional status message
        """
        progress_data = {
            "job_id": job_id,
            "stage": stage,
            "progress": progress,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        
        progress_file = os.path.join(self.progress_dir, f"{job_id}.json")
        with open(progress_file, 'w') as f:
            json.dump(progress_data, f)
    
    def get_progress(self, job_id: str) -> Optional[Dict]:
        """
        Get current progress for a job.
        
        Args:
            job_id: Job identifier
            
        Returns:
            Progress data dictionary or None if not found
        """
        progress_file = os.path.join(self.progress_dir, f"{job_id}.json")
        
        if not os.path.exists(progress_file):
            return None
        
        try:
            with open(progress_file, 'r') as f:
                return json.load(f)
        except:
            return None
    
    def clear_progress(self, job_id: str):
        """
        Clear progress file for a job.
        
        Args:
            job_id: Job identifier
        """
        progress_file = os.path.join(self.progress_dir, f"{job_id}.json")
        if os.path.exists(progress_file):
            os.remove(progress_file)

