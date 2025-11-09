"""
3D model loading and manipulation service.
"""
import numpy as np
from typing import Dict, Any, Optional
import os

# Try to import Open3D, but make it optional
try:
    import open3d as o3d
    OPEN3D_AVAILABLE = True
except ImportError:
    OPEN3D_AVAILABLE = False
    o3d = None

class ModelLoader:
    """Loads and manipulates 3D models."""
    
    def __init__(self):
        pass
    
    def load_model(self, model_path: str):
        """
        Load a 3D model from file.
        
        Args:
            model_path: Path to the model file
            
        Returns:
            Open3D triangle mesh or dict with model data
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        if not OPEN3D_AVAILABLE:
            # Fallback: Parse OBJ file manually
            return self._load_obj_simple(model_path)
        
        mesh = o3d.io.read_triangle_mesh(model_path)
        
        if len(mesh.vertices) == 0:
            raise ValueError("Loaded mesh is empty")
        
        return mesh
    
    def _load_obj_simple(self, model_path: str) -> Dict[str, Any]:
        """Load OBJ file without Open3D."""
        vertices = []
        triangles = []
        try:
            with open(model_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('v '):
                        parts = line.split()
                        if len(parts) >= 4:
                            try:
                                vertices.append([float(parts[1]), float(parts[2]), float(parts[3])])
                            except ValueError:
                                continue
                    elif line.startswith('f '):
                        # Try to parse faces if present
                        parts = line.split()
                        if len(parts) >= 4:
                            try:
                                # OBJ faces are 1-indexed, convert to 0-indexed
                                face = [int(p.split('/')[0]) - 1 for p in parts[1:4]]
                                triangles.append(face)
                            except (ValueError, IndexError):
                                continue
        except Exception as e:
            print(f"Error reading OBJ file: {e}")
        
        return {
            'vertices': np.array(vertices) if vertices else np.array([]),
            'triangles': np.array(triangles) if triangles else np.array([]),
            'has_normals': False,
            'has_colors': False
        }
    
    def get_model_info(self, model_path: str) -> Dict[str, Any]:
        """
        Get information about a 3D model.
        
        Args:
            model_path: Path to the model file
            
        Returns:
            Dictionary with model information
        """
        mesh = self.load_model(model_path)
        
        if isinstance(mesh, dict):
            # Simple model without Open3D
            vertices = mesh['vertices']
            triangles = mesh.get('triangles', np.array([]))
            
            if len(vertices) > 0:
                min_bound = np.min(vertices, axis=0)
                max_bound = np.max(vertices, axis=0)
                center = (min_bound + max_bound) / 2
            else:
                min_bound = max_bound = center = np.array([0, 0, 0])
            
            info = {
                "num_vertices": len(vertices),
                "num_triangles": len(triangles),
                "has_normals": mesh.get('has_normals', False),
                "has_colors": mesh.get('has_colors', False),
                "bounding_box": {
                    "min": min_bound.tolist(),
                    "max": max_bound.tolist(),
                    "size": (max_bound - min_bound).tolist()
                },
                "center": center.tolist()
            }
        else:
            # Open3D mesh
            vertices = np.asarray(mesh.vertices)
            triangles = np.asarray(mesh.triangles)
            
            # Calculate bounding box
            bbox = mesh.get_axis_aligned_bounding_box()
            
            info = {
                "num_vertices": len(vertices),
                "num_triangles": len(triangles),
                "has_normals": mesh.has_normals(),
                "has_colors": mesh.has_vertex_colors(),
                "bounding_box": {
                    "min": bbox.min_bound.tolist(),
                    "max": bbox.max_bound.tolist(),
                    "size": (bbox.max_bound - bbox.min_bound).tolist()
                },
                "center": mesh.get_center().tolist()
            }
        
        return info
    
    def scale_model(self, mesh, scale_factor: float):
        """
        Scale a 3D model.
        
        Args:
            mesh: Open3D triangle mesh or dict
            scale_factor: Scaling factor
            
        Returns:
            Scaled mesh
        """
        if not OPEN3D_AVAILABLE or isinstance(mesh, dict):
            # For dict-based mesh, scale vertices
            if isinstance(mesh, dict):
                mesh['vertices'] = mesh['vertices'] * scale_factor
            return mesh
        
        mesh.scale(scale_factor, center=mesh.get_center())
        return mesh
    
    def center_model(self, mesh):
        """
        Center a 3D model at origin.
        
        Args:
            mesh: Open3D triangle mesh or dict
            
        Returns:
            Centered mesh
        """
        if not OPEN3D_AVAILABLE or isinstance(mesh, dict):
            # For dict-based mesh, center vertices
            if isinstance(mesh, dict) and len(mesh['vertices']) > 0:
                center = np.mean(mesh['vertices'], axis=0)
                mesh['vertices'] = mesh['vertices'] - center
            return mesh
        
        center = mesh.get_center()
        mesh.translate(-center)
        return mesh

