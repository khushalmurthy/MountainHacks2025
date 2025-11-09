"""
Body dimension extraction service from 3D models.
"""
import numpy as np
from typing import Dict, Any
import os

# Try to import Open3D, but make it optional
try:
    import open3d as o3d
    OPEN3D_AVAILABLE = True
except ImportError:
    OPEN3D_AVAILABLE = False
    o3d = None

class DimensionExtractor:
    """Extracts body measurements from 3D models."""
    
    def __init__(self):
        # Standard body measurement points (normalized coordinates)
        self.measurement_points = {
            "height": {"top": "head", "bottom": "feet"},
            "chest": {"level": 0.4},  # Chest level
            "waist": {"level": 0.5},   # Waist level
            "hips": {"level": 0.6},   # Hip level
            "shoulder_width": {"level": 0.35},  # Shoulder level
            "arm_length": {"start": "shoulder", "end": "wrist"}
        }
    
    def extract_dimensions(self, model_path: str) -> Dict[str, float]:
        """
        Extract body dimensions from 3D model.
        
        Args:
            model_path: Path to the 3D model file
            
        Returns:
            Dictionary with body measurements in centimeters
        """
        if OPEN3D_AVAILABLE:
            mesh = o3d.io.read_triangle_mesh(model_path)
            vertices = np.asarray(mesh.vertices)
        else:
            # Fallback: Read OBJ file manually
            vertices = []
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
            except Exception as e:
                print(f"Error reading OBJ file: {e}")
            
            if not vertices:
                raise ValueError("No vertices found in model file")
            
            vertices = np.array(vertices)
        
        if len(vertices) == 0:
            raise ValueError("Model has no vertices")
        
        # Get bounding box for reference
        if OPEN3D_AVAILABLE:
            bbox = mesh.get_axis_aligned_bounding_box()
            height_3d = np.max(bbox.max_bound[1] - bbox.min_bound[1])
        else:
            # Calculate bounding box from vertices
            min_bound = np.min(vertices, axis=0)
            max_bound = np.max(vertices, axis=0)
            height_3d = max_bound[1] - min_bound[1]
        
        # Estimate scale (assuming average human height ~170cm)
        # This is a rough estimate; in production, you'd use calibration
        scale_factor = 170.0 / height_3d if height_3d > 0 else 1.0
        
        dimensions = {}
        
        # Extract height
        dimensions["height"] = self._extract_height(vertices) * scale_factor
        
        # Extract chest circumference
        dimensions["chest"] = self._extract_circumference(vertices, level=0.4) * scale_factor
        
        # Extract waist circumference
        dimensions["waist"] = self._extract_circumference(vertices, level=0.5) * scale_factor
        
        # Extract hip circumference
        dimensions["hips"] = self._extract_circumference(vertices, level=0.6) * scale_factor
        
        # Extract shoulder width
        dimensions["shoulder_width"] = self._extract_width(vertices, level=0.35) * scale_factor
        
        # Extract arm length (approximate)
        dimensions["arm_length"] = self._extract_arm_length(vertices) * scale_factor
        
        # Additional measurements
        dimensions["neck"] = self._extract_circumference(vertices, level=0.25) * scale_factor
        dimensions["thigh"] = self._extract_circumference(vertices, level=0.65) * scale_factor
        
        return dimensions
    
    def _extract_height(self, vertices: np.ndarray) -> float:
        """Extract height from vertices."""
        y_coords = vertices[:, 1]
        return np.max(y_coords) - np.min(y_coords)
    
    def _extract_circumference(self, vertices: np.ndarray, level: float) -> float:
        """
        Extract circumference at a given level (0.0 = bottom, 1.0 = top).
        
        Args:
            vertices: Array of vertex coordinates
            level: Normalized height level (0-1)
            
        Returns:
            Circumference in model units
        """
        y_coords = vertices[:, 1]
        y_min, y_max = np.min(y_coords), np.max(y_coords)
        y_level = y_min + (y_max - y_min) * level
        
        # Find vertices near this level
        tolerance = (y_max - y_min) * 0.05
        mask = np.abs(vertices[:, 1] - y_level) < tolerance
        
        if np.sum(mask) < 3:
            return 0.0
        
        level_vertices = vertices[mask]
        
        # Project to 2D (XZ plane)
        xz_points = level_vertices[:, [0, 2]]
        
        # Calculate convex hull perimeter as approximation
        from scipy.spatial import ConvexHull
        try:
            hull = ConvexHull(xz_points)
            perimeter = 0.0
            for i in range(len(hull.vertices)):
                p1 = xz_points[hull.vertices[i]]
                p2 = xz_points[hull.vertices[(i + 1) % len(hull.vertices)]]
                perimeter += np.linalg.norm(p2 - p1)
            return perimeter
        except:
            # Fallback: use bounding box perimeter
            x_min, x_max = np.min(xz_points[:, 0]), np.max(xz_points[:, 0])
            z_min, z_max = np.min(xz_points[:, 1]), np.max(xz_points[:, 1])
            return 2 * ((x_max - x_min) + (z_max - z_min))
    
    def _extract_width(self, vertices: np.ndarray, level: float) -> float:
        """Extract width at a given level."""
        y_coords = vertices[:, 1]
        y_min, y_max = np.min(y_coords), np.max(y_coords)
        y_level = y_min + (y_max - y_min) * level
        
        tolerance = (y_max - y_min) * 0.05
        mask = np.abs(vertices[:, 1] - y_level) < tolerance
        
        if np.sum(mask) == 0:
            return 0.0
        
        level_vertices = vertices[mask]
        x_coords = level_vertices[:, 0]
        
        return np.max(x_coords) - np.min(x_coords)
    
    def _extract_arm_length(self, vertices: np.ndarray) -> float:
        """Extract approximate arm length."""
        # This is a simplified version
        # In production, you'd identify shoulder and wrist landmarks
        y_coords = vertices[:, 1]
        height = np.max(y_coords) - np.min(y_coords)
        
        # Approximate arm length as ~40% of height
        return height * 0.4

