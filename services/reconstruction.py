"""
3D body reconstruction service using MediaPipe and point cloud processing.
"""
import cv2
import numpy as np
from typing import List, Tuple, Optional
import os
from pathlib import Path

from core.config import settings

# Try to import Open3D, but make it optional
try:
    import open3d as o3d
    OPEN3D_AVAILABLE = True
except ImportError:
    OPEN3D_AVAILABLE = False
    o3d = None

# Try to import MediaPipe, but make it optional
try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    mp = None

class BodyReconstructor:
    """Reconstructs 3D body model from video frames."""
    
    def __init__(self):
        if MEDIAPIPE_AVAILABLE:
            self.mp_pose = mp.solutions.pose
            self.mp_holistic = mp.solutions.holistic
            self.pose = self.mp_pose.Pose(
                static_image_mode=False,
                model_complexity=2,
                enable_segmentation=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            self.holistic = self.mp_holistic.Holistic(
                static_image_mode=False,
                model_complexity=2,
                enable_segmentation=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
        else:
            self.pose = None
            self.holistic = None
    
    def reconstruct_from_frames(self, frames: List[np.ndarray], job_id: str, progress_tracker=None) -> str:
        """
        Reconstruct 3D body model from video frames.
        
        Args:
            frames: List of frame arrays
            job_id: Unique identifier for this reconstruction
            
        Returns:
            Path to the saved 3D model file
        """
        # Extract 3D landmarks from frames
        # Limit frames for faster processing
        max_frames = min(len(frames), settings.MAX_FRAMES_TO_PROCESS)
        frames_to_process = frames[:max_frames]
        
        if progress_tracker:
            progress_tracker.update_progress(job_id, "detecting_pose", 50, f"Processing {len(frames_to_process)} frames...")
        
        landmarks_3d = []
        valid_frames = []
        
        for i, frame in enumerate(frames_to_process):
            # Update progress for each frame
            if progress_tracker and i % 5 == 0:  # Update every 5 frames
                frame_progress = 50 + int((i / len(frames_to_process)) * 30)
                progress_tracker.update_progress(job_id, "detecting_pose", frame_progress, 
                                               f"Processing frame {i+1}/{len(frames_to_process)}...")
            if MEDIAPIPE_AVAILABLE and self.holistic:
                # Convert BGR to RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Process with MediaPipe
                results = self.holistic.process(rgb_frame)
                
                if results.pose_landmarks:
                    # Extract 3D landmarks
                    frame_landmarks = self._extract_landmarks_3d(results)
                    landmarks_3d.append(frame_landmarks)
                    valid_frames.append(frame)
            else:
                # Fallback: Use depth estimation from frame structure
                # This is a simplified approach when MediaPipe is not available
                frame_landmarks = self._extract_landmarks_fallback(frame)
                if frame_landmarks is not None:
                    landmarks_3d.append(frame_landmarks)
                    valid_frames.append(frame)
        
        if len(landmarks_3d) == 0:
            raise ValueError("No valid pose detections found in frames")
        
        if not OPEN3D_AVAILABLE:
            # Fallback: Save as simple point cloud file
            if progress_tracker:
                progress_tracker.update_progress(job_id, "creating_model", 80, "Creating 3D model...")
            model_path = self._save_simple_model(landmarks_3d, job_id)
            if progress_tracker:
                progress_tracker.update_progress(job_id, "saving_model", 95, "Saving model file...")
            return model_path
        
        # Create point cloud from landmarks
        point_cloud = self._create_point_cloud(landmarks_3d, valid_frames)
        
        # Generate mesh from point cloud
        mesh = self._point_cloud_to_mesh(point_cloud)
        
        # Save model
        if progress_tracker:
            progress_tracker.update_progress(job_id, "saving_model", 95, "Saving 3D model file...")
        
        model_path = os.path.join(settings.MODEL_DIR, f"{job_id}.obj")
        o3d.io.write_triangle_mesh(model_path, mesh)
        
        return model_path
    
    def _extract_landmarks_3d(self, results) -> np.ndarray:
        """
        Extract 3D landmarks from MediaPipe results.
        
        Args:
            results: MediaPipe holistic results
            
        Returns:
            Array of 3D landmark coordinates
        """
        landmarks = []
        
        if results.pose_landmarks:
            for landmark in results.pose_landmarks.landmark:
                landmarks.append([landmark.x, landmark.y, landmark.z])
        
        # Add face landmarks if available
        if results.face_landmarks:
            for landmark in results.face_landmarks.landmark[:10]:  # Use subset for body reconstruction
                landmarks.append([landmark.x, landmark.y, landmark.z])
        
        return np.array(landmarks)
    
    def _extract_landmarks_fallback(self, frame: np.ndarray) -> Optional[np.ndarray]:
        """
        Fallback method to extract landmarks when MediaPipe is not available.
        Optimized for speed - uses faster image processing.
        
        Args:
            frame: Input frame
            
        Returns:
            Array of estimated 3D landmark coordinates or None
        """
        # Resize frame for faster processing if needed
        height, width = frame.shape[:2]
        if width > 640:
            scale = 640 / width
            new_width = 640
            new_height = int(height * scale)
            frame = cv2.resize(frame, (new_width, new_height))
            height, width = new_height, new_width
        
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Use faster edge detection with lower thresholds
        edges = cv2.Canny(gray, 100, 200)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if len(contours) == 0:
            # Fallback: use simple bounding box estimation
            landmarks = []
            x, y, w, h = 0, 0, width, height
            
            # Estimate key body points (normalized coordinates)
            landmarks.append([0.5, 0.0, 0.0])  # Head
            landmarks.append([0.25, 0.15, 0.0])  # Shoulder left
            landmarks.append([0.75, 0.15, 0.0])  # Shoulder right
            landmarks.append([0.5, 0.3, 0.0])  # Chest
            landmarks.append([0.5, 0.5, 0.0])  # Waist
            landmarks.append([0.5, 0.6, 0.0])  # Hips
            landmarks.append([0.33, 0.7, 0.0])  # Knee left
            landmarks.append([0.67, 0.7, 0.0])  # Knee right
            
            return np.array(landmarks)
        
        # Find largest contour (assumed to be the person)
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Get bounding box
        x, y, w, h = cv2.boundingRect(largest_contour)
        
        # Extract key points from contour (simplified)
        landmarks = []
        
        # Estimate key body points (normalized coordinates)
        # Head (top center)
        landmarks.append([(x + w/2) / width, y / height, 0.0])
        
        # Shoulders (top of body)
        landmarks.append([(x + w/4) / width, (y + h*0.15) / height, 0.0])
        landmarks.append([(x + 3*w/4) / width, (y + h*0.15) / height, 0.0])
        
        # Chest (mid-upper)
        landmarks.append([(x + w/2) / width, (y + h*0.3) / height, 0.0])
        
        # Waist
        landmarks.append([(x + w/2) / width, (y + h*0.5) / height, 0.0])
        
        # Hips
        landmarks.append([(x + w/2) / width, (y + h*0.6) / height, 0.0])
        
        # Knees
        landmarks.append([(x + w/3) / width, (y + h*0.7) / height, 0.0])
        landmarks.append([(x + 2*w/3) / width, (y + h*0.7) / height, 0.0])
        
        # Add depth estimate (simplified - assumes person is centered)
        landmarks = np.array(landmarks)
        landmarks[:, 2] = 0.5  # Default depth
        
        return landmarks
    
    def _save_simple_model(self, landmarks_3d: List[np.ndarray], job_id: str) -> str:
        """
        Save a simple OBJ model with mesh faces when Open3D is not available.
        Creates a crash test dummy-like body mesh.
        
        Args:
            landmarks_3d: List of landmark arrays
            job_id: Job identifier
            
        Returns:
            Path to saved model file
        """
        # Average landmarks across frames to get stable body shape
        if len(landmarks_3d) > 0:
            # Average all landmark sets
            avg_landmarks = np.mean(landmarks_3d, axis=0)
        else:
            raise ValueError("No landmarks to process")
        
        # Create body mesh from averaged landmarks
        vertices, faces = self._create_body_mesh(avg_landmarks)
        
        # Write OBJ file with vertices and faces
        model_path = os.path.join(settings.MODEL_DIR, f"{job_id}.obj")
        with open(model_path, 'w') as f:
            f.write("# 3D Body Model - Crash Test Dummy Style\n")
            f.write("# Generated from video reconstruction\n\n")
            
            # Write vertices
            for vertex in vertices:
                f.write(f"v {vertex[0]:.6f} {vertex[1]:.6f} {vertex[2]:.6f}\n")
            
            f.write("\n")
            
            # Write faces (OBJ uses 1-based indexing)
            for face in faces:
                f.write(f"f {face[0]+1} {face[1]+1} {face[2]+1}\n")
        
        return model_path
    
    def _create_body_mesh(self, landmarks: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create a body mesh from landmarks that looks like a crash test dummy.
        
        Args:
            landmarks: Array of landmark points
            
        Returns:
            Tuple of (vertices, faces)
        """
        # Define body structure based on landmarks
        # Create additional vertices to form body segments
        vertices = []
        faces = []
        
        # Use landmarks as key points
        key_points = landmarks
        
        # Create body segments (crash test dummy style)
        # Head (sphere-like)
        head_center = key_points[0] if len(key_points) > 0 else np.array([0.5, 0.9, 0.5])
        head_vertices = self._create_sphere_segment(head_center, 0.05, 8)
        head_start_idx = len(vertices)
        vertices.extend(head_vertices)
        head_faces = self._create_sphere_faces(head_start_idx, len(head_vertices))
        faces.extend(head_faces)
        
        # Torso (cylindrical)
        if len(key_points) >= 4:
            chest = key_points[3] if len(key_points) > 3 else np.array([0.5, 0.6, 0.5])
            waist = key_points[4] if len(key_points) > 4 else np.array([0.5, 0.5, 0.5])
            torso_vertices, torso_faces = self._create_cylinder_segment(chest, waist, 0.12, 12)
            torso_start_idx = len(vertices)
            vertices.extend(torso_vertices)
            faces.extend([[f[0] + torso_start_idx, f[1] + torso_start_idx, f[2] + torso_start_idx] 
                          for f in torso_faces])
        
        # Arms
        if len(key_points) >= 3:
            shoulder_left = key_points[1] if len(key_points) > 1 else np.array([0.3, 0.7, 0.5])
            shoulder_right = key_points[2] if len(key_points) > 2 else np.array([0.7, 0.7, 0.5])
            
            # Left arm
            arm_end_left = np.array([shoulder_left[0] - 0.15, shoulder_left[1] - 0.2, shoulder_left[2]])
            arm_vertices, arm_faces = self._create_cylinder_segment(shoulder_left, arm_end_left, 0.04, 8)
            arm_start_idx = len(vertices)
            vertices.extend(arm_vertices)
            faces.extend([[f[0] + arm_start_idx, f[1] + arm_start_idx, f[2] + arm_start_idx] 
                          for f in arm_faces])
            
            # Right arm
            arm_end_right = np.array([shoulder_right[0] + 0.15, shoulder_right[1] - 0.2, shoulder_right[2]])
            arm_vertices, arm_faces = self._create_cylinder_segment(shoulder_right, arm_end_right, 0.04, 8)
            arm_start_idx = len(vertices)
            vertices.extend(arm_vertices)
            faces.extend([[f[0] + arm_start_idx, f[1] + arm_start_idx, f[2] + arm_start_idx] 
                          for f in arm_faces])
        
        # Legs
        if len(key_points) >= 7:
            hip = key_points[5] if len(key_points) > 5 else np.array([0.5, 0.4, 0.5])
            knee_left = key_points[6] if len(key_points) > 6 else np.array([0.4, 0.2, 0.5])
            knee_right = key_points[7] if len(key_points) > 7 else np.array([0.6, 0.2, 0.5])
            
            # Left leg
            leg_end_left = np.array([knee_left[0], knee_left[1] - 0.2, knee_left[2]])
            leg_vertices, leg_faces = self._create_cylinder_segment(hip, leg_end_left, 0.06, 8)
            leg_start_idx = len(vertices)
            vertices.extend(leg_vertices)
            faces.extend([[f[0] + leg_start_idx, f[1] + leg_start_idx, f[2] + leg_start_idx] 
                          for f in leg_faces])
            
            # Right leg
            leg_end_right = np.array([knee_right[0], knee_right[1] - 0.2, knee_right[2]])
            leg_vertices, leg_faces = self._create_cylinder_segment(hip, leg_end_right, 0.06, 8)
            leg_start_idx = len(vertices)
            vertices.extend(leg_vertices)
            faces.extend([[f[0] + leg_start_idx, f[1] + leg_start_idx, f[2] + leg_start_idx] 
                          for f in leg_faces])
        
        return np.array(vertices), np.array(faces)
    
    def _create_sphere_segment(self, center: np.ndarray, radius: float, segments: int) -> List[np.ndarray]:
        """Create vertices for a sphere segment."""
        vertices = []
        for i in range(segments + 1):
            theta = 2 * np.pi * i / segments
            for j in range(segments // 2 + 1):
                phi = np.pi * j / (segments // 2)
                x = center[0] + radius * np.sin(phi) * np.cos(theta)
                y = center[1] + radius * np.cos(phi)
                z = center[2] + radius * np.sin(phi) * np.sin(theta)
                vertices.append([x, y, z])
        return vertices
    
    def _create_sphere_faces(self, start_idx: int, num_vertices: int) -> List[List[int]]:
        """Create faces for a sphere segment."""
        faces = []
        segments = int(np.sqrt(num_vertices))
        for i in range(segments):
            for j in range(segments // 2):
                idx = start_idx + i * (segments // 2 + 1) + j
                next_idx = start_idx + ((i + 1) % segments) * (segments // 2 + 1) + j
                if j < segments // 2:
                    faces.append([idx, next_idx, idx + 1])
                    faces.append([next_idx, next_idx + 1, idx + 1])
        return faces
    
    def _create_cylinder_segment(self, start: np.ndarray, end: np.ndarray, radius: float, segments: int) -> Tuple[List[np.ndarray], List[List[int]]]:
        """Create vertices and faces for a cylinder segment."""
        vertices = []
        direction = end - start
        length = np.linalg.norm(direction)
        if length == 0:
            direction = np.array([0, -1, 0])
            length = 1
        
        direction = direction / length
        
        # Create perpendicular vectors
        if abs(direction[0]) < 0.9:
            perp1 = np.cross(direction, np.array([1, 0, 0]))
        else:
            perp1 = np.cross(direction, np.array([0, 1, 0]))
        perp1 = perp1 / np.linalg.norm(perp1)
        perp2 = np.cross(direction, perp1)
        perp2 = perp2 / np.linalg.norm(perp2)
        
        # Generate vertices along the cylinder
        for i in range(segments + 1):
            t = i / segments
            pos = start + direction * length * t
            for j in range(segments):
                angle = 2 * np.pi * j / segments
                offset = radius * (np.cos(angle) * perp1 + np.sin(angle) * perp2)
                vertices.append((pos + offset).tolist())
        
        # Create faces
        faces = []
        for i in range(segments):
            for j in range(segments):
                idx = i * segments + j
                next_idx = i * segments + ((j + 1) % segments)
                next_row = ((i + 1) % (segments + 1)) * segments + j
                next_row_next = ((i + 1) % (segments + 1)) * segments + ((j + 1) % segments)
                
                if i < segments:
                    faces.append([idx, next_row, next_idx])
                    faces.append([next_idx, next_row, next_row_next])
        
        return vertices, faces
    
    def _create_point_cloud(self, landmarks_3d: List[np.ndarray], frames: List[np.ndarray]):
        """
        Create point cloud from 3D landmarks.
        
        Args:
            landmarks_3d: List of landmark arrays
            frames: Original frames for additional depth information
            
        Returns:
            Open3D point cloud (if available)
        """
        if not OPEN3D_AVAILABLE:
            raise ValueError("Open3D is required for point cloud creation")
        
        # Combine all landmarks
        all_points = []
        for landmarks in landmarks_3d:
            all_points.extend(landmarks)
        
        # Convert to numpy array
        points = np.array(all_points)
        
        # Remove duplicates and outliers
        points = self._clean_points(points)
        
        # Create point cloud
        pcd = o3d.geometry.PointCloud()
        pcd.points = o3d.utility.Vector3dVector(points)
        
        # Estimate normals
        pcd.estimate_normals()
        
        return pcd
    
    def _clean_points(self, points: np.ndarray) -> np.ndarray:
        """
        Clean point cloud by removing outliers and duplicates.
        
        Args:
            points: Array of 3D points
            
        Returns:
            Cleaned array of points
        """
        # Remove NaN and infinite values
        valid_mask = np.isfinite(points).all(axis=1)
        points = points[valid_mask]
        
        # Remove duplicates (simple approach)
        if len(points) > 0 and OPEN3D_AVAILABLE:
            # Use KDTree for efficient duplicate removal
            pcd = o3d.geometry.PointCloud()
            pcd.points = o3d.utility.Vector3dVector(points)
            pcd, _ = pcd.remove_statistical_outlier(nb_neighbors=20, std_ratio=2.0)
            points = np.asarray(pcd.points)
        elif len(points) > 0:
            # Simple duplicate removal using numpy
            points = np.unique(points, axis=0)
        
        return points
    
    def _point_cloud_to_mesh(self, point_cloud):
        """
        Convert point cloud to triangle mesh.
        
        Args:
            point_cloud: Open3D point cloud
            
        Returns:
            Open3D triangle mesh
        """
        # Estimate normals if not present
        if not point_cloud.has_normals():
            point_cloud.estimate_normals()
        
        # Use Poisson surface reconstruction
        try:
            mesh, _ = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
                point_cloud, depth=9
            )
        except:
            # Fallback to ball pivoting
            distances = point_cloud.compute_nearest_neighbor_distance()
            avg_dist = np.mean(distances)
            radius = 3 * avg_dist
            
            mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_ball_pivoting(
                point_cloud,
                o3d.utility.DoubleVector([radius, radius * 2])
            )
        
        # Clean mesh
        mesh.remove_degenerate_triangles()
        mesh.remove_duplicated_triangles()
        mesh.remove_duplicated_vertices()
        mesh.remove_non_manifold_edges()
        
        return mesh

