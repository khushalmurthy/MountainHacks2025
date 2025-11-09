"""
Clothing fitting service to map 2D clothing images onto 3D body models.
"""
import cv2
import numpy as np
from typing import Dict, Any, Tuple
import os

from core.config import settings
from services.model_loader import ModelLoader

# Try to import Open3D, but make it optional
try:
    import open3d as o3d
    OPEN3D_AVAILABLE = True
except ImportError:
    OPEN3D_AVAILABLE = False
    o3d = None

class ClothingFitter:
    """Fits clothing images onto 3D body models."""
    
    def __init__(self):
        self.model_loader = ModelLoader()
    
    def fit_clothing_to_model(
        self,
        model_path: str,
        clothing_path: str,
        model_id: str,
        clothing_id: str,
        position: str = "auto"
    ) -> str:
        """
        Fit clothing image onto 3D body model.
        
        Args:
            model_path: Path to 3D model file
            clothing_path: Path to clothing image
            model_id: Model identifier
            clothing_id: Clothing identifier
            position: Position to place clothing ("auto", "top", "bottom", "full")
            
        Returns:
            Path to the fitted model file
        """
        # Load model
        mesh = self.model_loader.load_model(model_path)
        
        # Load clothing image
        clothing_image = cv2.imread(clothing_path)
        if clothing_image is None:
            raise ValueError(f"Could not load clothing image: {clothing_path}")
        
        if not OPEN3D_AVAILABLE or isinstance(mesh, dict):
            # Fallback: Save simple model with clothing info
            output_path = os.path.join(
                settings.MODEL_DIR,
                f"{model_id}_clothing_{clothing_id}.obj"
            )
            # For now, just copy the original model
            import shutil
            shutil.copy(model_path, output_path)
            return output_path
        
        # Determine clothing region on model
        clothing_region = self._determine_clothing_region(mesh, position)
        
        # Map clothing texture to model
        textured_mesh = self._apply_clothing_texture(
            mesh,
            clothing_image,
            clothing_region,
            position
        )
        
        # Save fitted model
        output_path = os.path.join(
            settings.MODEL_DIR,
            f"{model_id}_clothing_{clothing_id}.obj"
        )
        o3d.io.write_triangle_mesh(output_path, textured_mesh)
        
        return output_path
    
    def _determine_clothing_region(
        self,
        mesh,
        position: str
    ) -> Dict[str, Any]:
        """
        Determine which region of the model to apply clothing to.
        
        Args:
            mesh: 3D model mesh (Open3D mesh or dict)
            position: Clothing position
            
        Returns:
            Dictionary with region information
        """
        if isinstance(mesh, dict):
            vertices = mesh['vertices']
        else:
            vertices = np.asarray(mesh.vertices)
        y_coords = vertices[:, 1]
        y_min, y_max = np.min(y_coords), np.max(y_coords)
        height = y_max - y_min
        
        region = {}
        
        if position == "top" or position == "auto":
            # Upper body (chest, shoulders)
            region = {
                "y_min": y_min + height * 0.3,
                "y_max": y_min + height * 0.6,
                "type": "upper_body"
            }
        elif position == "bottom":
            # Lower body (waist, hips, legs)
            region = {
                "y_min": y_min + height * 0.5,
                "y_max": y_max,
                "type": "lower_body"
            }
        elif position == "full":
            # Full body
            region = {
                "y_min": y_min + height * 0.2,
                "y_max": y_max,
                "type": "full_body"
            }
        else:
            # Default to upper body
            region = {
                "y_min": y_min + height * 0.3,
                "y_max": y_min + height * 0.6,
                "type": "upper_body"
            }
        
        return region
    
    def _apply_clothing_texture(
        self,
        mesh,
        clothing_image: np.ndarray,
        clothing_region: Dict[str, Any],
        position: str
    ):
        """
        Apply clothing texture to the 3D model.
        
        Args:
            mesh: 3D model mesh
            clothing_image: Clothing image
            clothing_region: Region to apply clothing to
            position: Clothing position
            
        Returns:
            Textured mesh
        """
        # Create a copy of the mesh
        if OPEN3D_AVAILABLE and not isinstance(mesh, dict):
            textured_mesh = o3d.geometry.TriangleMesh(mesh)
            # Get vertices
            vertices = np.asarray(textured_mesh.vertices)
        else:
            # Fallback for dict-based mesh
            textured_mesh = mesh.copy() if isinstance(mesh, dict) else mesh
            vertices = mesh['vertices'] if isinstance(mesh, dict) else np.asarray(mesh.vertices)
        
        # Create vertex colors based on clothing image
        if not textured_mesh.has_vertex_colors():
            # Initialize with default color
            colors = np.ones((len(vertices), 3))
        else:
            colors = np.asarray(textured_mesh.vertex_colors)
        
        # Map clothing image to vertices in the clothing region
        y_coords = vertices[:, 1]
        mask = (y_coords >= clothing_region["y_min"]) & (y_coords <= clothing_region["y_max"])
        
        if np.sum(mask) > 0:
            region_vertices = vertices[mask]
            
            # Project vertices to 2D texture coordinates
            # Map XZ coordinates to UV coordinates
            x_coords = region_vertices[:, 0]
            z_coords = region_vertices[:, 2]
            
            x_min, x_max = np.min(x_coords), np.max(x_coords)
            z_min, z_max = np.min(z_coords), np.max(z_coords)
            
            # Normalize to [0, 1]
            u_coords = (x_coords - x_min) / (x_max - x_min + 1e-6)
            v_coords = (z_coords - z_min) / (z_max - z_min + 1e-6)
            
            # Sample from clothing image
            img_height, img_width = clothing_image.shape[:2]
            
            for i, (u, v) in enumerate(zip(u_coords, v_coords)):
                # Convert UV to pixel coordinates
                pixel_x = int(u * (img_width - 1))
                pixel_y = int(v * (img_height - 1))
                
                # Clamp to image bounds
                pixel_x = max(0, min(img_width - 1, pixel_x))
                pixel_y = max(0, min(img_height - 1, pixel_y))
                
                # Get color from image (BGR to RGB)
                color = clothing_image[pixel_y, pixel_x]
                colors[mask][i] = color[::-1] / 255.0  # BGR to RGB and normalize
        
        # Apply colors to mesh
        if OPEN3D_AVAILABLE and not isinstance(textured_mesh, dict):
            textured_mesh.vertex_colors = o3d.utility.Vector3dVector(colors)
        # For dict-based mesh, colors are not applied (would need different format)
        
        return textured_mesh

