"""
Video processing service for extracting frames and preparing for 3D reconstruction.
"""
import cv2
import numpy as np
from typing import List
import os

from core.config import settings

class VideoProcessor:
    """Processes video files to extract frames for 3D reconstruction."""
    
    def __init__(self):
        self.frame_interval = settings.FRAME_EXTRACTION_INTERVAL
    
    def extract_frames(self, video_path: str) -> List[np.ndarray]:
        """
        Extract frames from video at specified intervals.
        Optimized for speed - limits number of frames and resizes them.
        
        Args:
            video_path: Path to the video file
            
        Returns:
            List of frame arrays
        """
        frames = []
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
        
        # Get video info
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Calculate resize factor
        resize_width = settings.FRAME_RESIZE_WIDTH
        if width > resize_width:
            scale = resize_width / width
            resize_height = int(height * scale)
        else:
            resize_width = width
            resize_height = height
        
        frame_count = 0
        extracted_count = 0
        max_frames = settings.MAX_FRAMES_TO_PROCESS
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Extract every Nth frame
            if frame_count % self.frame_interval == 0:
                # Resize frame for faster processing
                if width > resize_width:
                    frame = cv2.resize(frame, (resize_width, resize_height))
                frames.append(frame)
                extracted_count += 1
                
                # Stop if we have enough frames
                if extracted_count >= max_frames:
                    break
            
            frame_count += 1
        
        cap.release()
        
        if len(frames) == 0:
            raise ValueError("No frames extracted from video")
        
        return frames
    
    def extract_key_frames(self, video_path: str, num_frames: int = 50) -> List[np.ndarray]:
        """
        Extract evenly distributed key frames from video.
        
        Args:
            video_path: Path to the video file
            num_frames: Number of frames to extract
            
        Returns:
            List of frame arrays
        """
        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        if total_frames == 0:
            raise ValueError("Video has no frames")
        
        # Calculate frame indices to extract
        frame_indices = np.linspace(0, total_frames - 1, num_frames, dtype=int)
        
        frames = []
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if ret:
                frames.append(frame)
        
        cap.release()
        return frames
    
    def get_video_info(self, video_path: str) -> dict:
        """
        Get metadata about the video.
        
        Args:
            video_path: Path to the video file
            
        Returns:
            Dictionary with video metadata
        """
        cap = cv2.VideoCapture(video_path)
        
        info = {
            "fps": cap.get(cv2.CAP_PROP_FPS),
            "frame_count": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            "duration": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) / cap.get(cv2.CAP_PROP_FPS)
        }
        
        cap.release()
        return info

