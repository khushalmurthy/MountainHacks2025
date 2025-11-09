"""
Service to scale baseline crash dummy based on user dimensions.
"""
import numpy as np
from typing import Dict, Any
import os
import uuid
import shutil

from core.config import settings

class DummyScaler:
    """Scales baseline crash dummy model based on user dimensions."""
    
    # Baseline dimensions (standard crash dummy - 170cm height)
    BASELINE_HEIGHT = 170.0  # cm
    BASELINE_CHEST = 100.0   # cm
    BASELINE_WAIST = 85.0    # cm
    BASELINE_HIPS = 95.0     # cm
    BASELINE_SHOULDER = 45.0 # cm
    BASELINE_INSEAM = 80.0   # cm
    BASELINE_ARM = 60.0      # cm
    
    def __init__(self):
        from core.config import settings
        # Check for GLB first, then OBJ
        glb_path = os.path.join(settings.BASELINE_MODEL_DIR, "baseline_dummy.glb")
        obj_path = os.path.join(settings.BASELINE_MODEL_DIR, "baseline_dummy.obj")
        
        if os.path.exists(glb_path):
            self.baseline_path = glb_path
            self.baseline_format = "glb"
        elif os.path.exists(obj_path):
            self.baseline_path = obj_path
            self.baseline_format = "obj"
        else:
            # Create models directory if it doesn't exist
            os.makedirs(settings.BASELINE_MODEL_DIR, exist_ok=True)
            # If baseline doesn't exist, we'll create a simple one
            self.baseline_path = obj_path
            self.baseline_format = "obj"
            self._create_baseline_dummy()
    
    def scale_dummy(self, dimensions: Dict[str, Any]) -> str:
        """
        Scale baseline dummy to match user dimensions.
        
        Args:
            dimensions: Dictionary with user dimensions (height, chest, waist, etc.)
            
        Returns:
            Model ID for the scaled dummy
        """
        # Generate unique model ID
        model_id = str(uuid.uuid4())
        
        # Read baseline model (supports GLB or OBJ)
        if self.baseline_format == "glb":
            vertices, faces = self._load_glb(self.baseline_path)
        else:
            vertices, faces = self._load_obj(self.baseline_path)
        
        # Calculate scale factors
        height_scale = dimensions.get("height", self.BASELINE_HEIGHT) / self.BASELINE_HEIGHT
        
        # Scale different body parts proportionally
        scaled_vertices = self._scale_vertices(
            vertices, 
            dimensions,
            height_scale
        )
        
        # Save scaled model
        model_path = os.path.join(settings.MODEL_DIR, f"{model_id}.obj")
        self._save_obj(model_path, scaled_vertices, faces)
        
        return model_id
    
    def scale_dummy_async(self, job_id: str, dimensions: Dict[str, Any], progress_tracker):
        """
        Scale baseline dummy asynchronously with progress updates.
        
        Args:
            job_id: Job identifier
            dimensions: Dictionary with user dimensions
            progress_tracker: ProgressTracker instance
        """
        import threading
        
        def process():
            try:
                progress_tracker.update_progress(job_id, "loading_baseline", 10, "Loading baseline dummy model...")
                
                # Read baseline model (supports GLB or OBJ)
                if self.baseline_format == "glb":
                    vertices, faces = self._load_glb(self.baseline_path)
                else:
                    vertices, faces = self._load_obj(self.baseline_path)
                
                progress_tracker.update_progress(job_id, "calculating_scales", 30, "Calculating scale factors...")
                
                # Calculate scale factors
                height_scale = dimensions.get("height", self.BASELINE_HEIGHT) / self.BASELINE_HEIGHT
                
                progress_tracker.update_progress(job_id, "scaling_vertices", 50, "Scaling model vertices...")
                
                # Scale different body parts proportionally
                scaled_vertices = self._scale_vertices(
                    vertices, 
                    dimensions,
                    height_scale
                )
                
                progress_tracker.update_progress(job_id, "saving_model", 80, "Saving scaled model...")
                
                # Save scaled model
                model_path = os.path.join(settings.MODEL_DIR, f"{job_id}.obj")
                self._save_obj(model_path, scaled_vertices, faces)
                
                progress_tracker.update_progress(job_id, "completed", 100, "Model created successfully!")
                
            except Exception as e:
                progress_tracker.update_progress(job_id, "error", 0, f"Error: {str(e)}")
                raise
        
        # Run in background thread
        thread = threading.Thread(target=process)
        thread.daemon = True
        thread.start()
    
    def _load_glb(self, file_path: str) -> tuple:
        """Load GLB file and return vertices and faces."""
        try:
            import trimesh
            mesh = trimesh.load(file_path)
            
            # Handle scene with multiple meshes
            if isinstance(mesh, trimesh.Scene):
                # Combine all meshes in the scene
                vertices_list = []
                faces_list = []
                vertex_offset = 0
                
                # Get all geometry from the scene
                for geom_key, geom in mesh.geometry.items():
                    if hasattr(geom, 'vertices') and hasattr(geom, 'faces'):
                        if len(geom.vertices) > 0 and len(geom.faces) > 0:
                            vertices_list.append(geom.vertices)
                            faces_list.append(geom.faces + vertex_offset)
                            vertex_offset += len(geom.vertices)
                
                if vertices_list:
                    vertices = np.vstack(vertices_list)
                    faces = np.vstack(faces_list)
                else:
                    raise ValueError("No meshes found in GLB file")
            elif hasattr(mesh, 'vertices') and hasattr(mesh, 'faces'):
                vertices = mesh.vertices
                faces = mesh.faces
            else:
                raise ValueError("Invalid mesh format in GLB file")
            
            # Convert faces to list format
            if isinstance(faces, np.ndarray):
                faces = faces.tolist()
            
            return vertices, faces
        except ImportError:
            raise ImportError("trimesh is required to load GLB files. Install it with: pip install trimesh")
        except Exception as e:
            raise ValueError(f"Error loading GLB file: {str(e)}")
    
    def _load_obj(self, file_path: str) -> tuple:
        """Load OBJ file and return vertices and faces."""
        vertices = []
        faces = []
        
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line.startswith('v '):
                    parts = line.split()
                    if len(parts) >= 4:
                        vertices.append([
                            float(parts[1]),
                            float(parts[2]),
                            float(parts[3])
                        ])
                elif line.startswith('f '):
                    parts = line.split()
                    if len(parts) >= 4:
                        face = []
                        for i in range(1, min(4, len(parts))):
                            idx = int(parts[i].split('/')[0]) - 1
                            face.append(idx)
                        if len(face) == 3:
                            faces.append(face)
        
        return np.array(vertices), faces
    
    def _scale_vertices(self, vertices: np.ndarray, dimensions: Dict[str, Any], height_scale: float) -> np.ndarray:
        """Scale vertices based on dimensions."""
        scaled = vertices.copy()
        
        # Get dimensions with defaults
        height = dimensions.get("height", self.BASELINE_HEIGHT)
        chest = dimensions.get("chest", self.BASELINE_CHEST * height_scale)
        waist = dimensions.get("waist", self.BASELINE_WAIST * height_scale)
        hips = dimensions.get("hips", self.BASELINE_HIPS * height_scale)
        shoulder = dimensions.get("shoulder_width", self.BASELINE_SHOULDER * height_scale)
        inseam = dimensions.get("inseam", self.BASELINE_INSEAM * height_scale)
        arm_length = dimensions.get("arm_length", self.BASELINE_ARM * height_scale)
        
        # Calculate scale factors
        chest_scale = chest / self.BASELINE_CHEST
        waist_scale = waist / self.BASELINE_WAIST
        hips_scale = hips / self.BASELINE_HIPS
        shoulder_scale = shoulder / self.BASELINE_SHOULDER
        inseam_scale = inseam / self.BASELINE_INSEAM
        arm_scale = arm_length / self.BASELINE_ARM
        
        # Find body regions (simplified - based on Y coordinates)
        min_y = np.min(vertices[:, 1])
        max_y = np.max(vertices[:, 1])
        max_y = max_y if max_y > min_y else min_y + 1
        range_y = max_y - min_y
        
        # Scale height (Y axis)
        scaled[:, 1] = (scaled[:, 1] - min_y) * height_scale + min_y
        
        # Scale width (X and Z axes) based on body region
        for i, vertex in enumerate(scaled):
            y_norm = (vertex[1] - min_y) / range_y if range_y > 0 else 0.5
            
            # Head region (top 10%)
            if y_norm > 0.9:
                scale = height_scale
            # Shoulder region (80-90%)
            elif y_norm > 0.8:
                scale = shoulder_scale
            # Chest region (60-80%)
            elif y_norm > 0.6:
                scale = chest_scale
            # Waist region (40-60%)
            elif y_norm > 0.4:
                scale = waist_scale
            # Hips region (30-40%)
            elif y_norm > 0.3:
                scale = hips_scale
            # Legs region (0-30%)
            else:
                scale = inseam_scale
            
            # Scale X and Z
            scaled[i, 0] *= scale
            scaled[i, 2] *= scale
        
        return scaled
    
    def _save_obj(self, file_path: str, vertices: np.ndarray, faces: list):
        """Save vertices and faces to OBJ file."""
        with open(file_path, 'w') as f:
            f.write("# Scaled Crash Test Dummy Model\n")
            f.write("# Generated from user dimensions\n\n")
            
            # Write vertices
            for vertex in vertices:
                f.write(f"v {vertex[0]:.6f} {vertex[1]:.6f} {vertex[2]:.6f}\n")
            
            f.write("\n")
            
            # Write faces
            for face in faces:
                f.write(f"f {face[0]+1} {face[1]+1} {face[2]+1}\n")
    
    def _create_baseline_dummy(self):
        """Create a simple baseline dummy if it doesn't exist."""
        # This is a fallback - the baseline should already exist
        # But we'll create a minimal one if needed
        os.makedirs("models", exist_ok=True)
        # The baseline_dummy.obj should be created manually or copied
        pass

