# 3D Body Reconstruction & Virtual Try-On Backend API

A comprehensive backend API for video-based 3D body reconstruction and virtual clothing try-on system.

## Features

- **Video Processing**: Upload videos and extract frames for 3D reconstruction
- **3D Body Reconstruction**: Generate 3D body models from video using MediaPipe and Open3D
- **3D Model Management**: Store, retrieve, and interact with 3D body models
- **Clothing Upload**: Upload clothing items as 2D images
- **Virtual Try-On**: Map 2D clothing images onto 3D body models
- **Size Recommendations**: Get clothing size recommendations based on body dimensions

## Installation

**⚠️ Important**: This project requires **Python 3.11 or 3.12** for full functionality. Python 3.13 is not yet supported by MediaPipe and Open3D.

See [SETUP.md](SETUP.md) for detailed setup instructions.

### Quick Start

1. **Install Python 3.11 or 3.12** (if not already installed):
```bash
brew install python@3.11
```

2. **Create virtual environment**:
```bash
python3.11 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**:
```bash
pip install -r requirements-python311.txt
```

## Running the Server

```bash
python3 app.py
```

Or using uvicorn directly:
```bash
python3 -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Video Processing

#### Upload Video
```
POST /api/v1/video/upload
```
Upload a video file for 3D body reconstruction.

**Request**: Multipart form data with video file

**Response**:
```json
{
  "job_id": "uuid",
  "status": "processing",
  "message": "Video uploaded successfully. Processing started."
}
```

#### Check Processing Status
```
GET /api/v1/video/status/{job_id}
```
Check the status of a video processing job.

**Response**:
```json
{
  "job_id": "uuid",
  "status": "completed",
  "model_path": "/api/v1/model/{job_id}"
}
```

### 3D Model

#### Get Model
```
GET /api/v1/model/{model_id}?format=obj
```
Retrieve a 3D model file.

**Parameters**:
- `model_id`: Model identifier
- `format`: Model format (default: "obj")

#### Get Model Info
```
GET /api/v1/model/{model_id}/info
```
Get metadata about a 3D model.

**Response**:
```json
{
  "model_id": "uuid",
  "info": {
    "num_vertices": 1000,
    "num_triangles": 2000,
    "bounding_box": {...},
    "center": [...]
  }
}
```

#### Get Body Dimensions
```
GET /api/v1/model/{model_id}/dimensions
```
Extract body dimensions from the 3D model.

**Response**:
```json
{
  "model_id": "uuid",
  "dimensions": {
    "height": 170.5,
    "chest": 95.2,
    "waist": 80.1,
    "hips": 92.3,
    "shoulder_width": 42.5,
    "arm_length": 68.2
  }
}
```

### Clothing

#### Upload Clothing
```
POST /api/v1/clothing/upload
```
Upload a clothing item as a 2D image.

**Request**: Multipart form data with:
- `file`: Image file
- `clothing_type`: Type of clothing (e.g., "shirt", "pants", "dress")
- `name`: Optional name for the clothing item

**Response**:
```json
{
  "clothing_id": "uuid",
  "name": "shirt.jpg",
  "type": "shirt",
  "status": "processed",
  "data": {...}
}
```

#### Try On Clothing
```
POST /api/v1/clothing/try-on/{model_id}
```
Place clothing on a 3D body model.

**Request**: Form data with:
- `clothing_id`: Clothing identifier
- `position`: Position to place clothing ("auto", "top", "bottom", "full")

**Response**:
```json
{
  "model_id": "uuid",
  "clothing_id": "uuid",
  "fitted_model_path": "/api/v1/model/{model_id}_clothing_{clothing_id}.obj",
  "status": "success"
}
```

#### List Clothing
```
GET /api/v1/clothing/list
```
List all available clothing items.

### Recommendations

#### Get Recommendations
```
GET /api/v1/recommendations/{model_id}/recommendations?clothing_type=shirt
```
Get clothing size recommendations based on body dimensions.

**Parameters**:
- `model_id`: Model identifier
- `clothing_type`: Optional clothing type filter

**Response**:
```json
{
  "model_id": "uuid",
  "body_dimensions": {...},
  "recommendations": {
    "shirt": {
      "recommended_size": "M",
      "fit_score": 0.85,
      "alternative_sizes": ["L"],
      "fit_scores": {...},
      "measurement_comparison": {...}
    }
  }
}
```

#### Get Size Chart
```
GET /api/v1/recommendations/{model_id}/size-chart
```
Get recommended size chart based on body measurements.

## Project Structure

```
mh_hacks/
├── app.py                 # Main FastAPI application
├── requirements.txt       # Python dependencies
├── core/
│   ├── config.py         # Configuration settings
├── api/
│   └── routes/
│       ├── video.py       # Video processing endpoints
│       ├── model.py       # 3D model endpoints
│       ├── clothing.py    # Clothing endpoints
│       └── recommendations.py  # Recommendation endpoints
└── services/
    ├── video_processor.py      # Video frame extraction
    ├── reconstruction.py       # 3D body reconstruction
    ├── model_loader.py         # 3D model loading
    ├── dimension_extractor.py  # Body dimension extraction
    ├── clothing_processor.py   # Clothing image processing
    ├── clothing_fitter.py      # Clothing-to-model fitting
    └── recommendation_engine.py # Size recommendations
```

## Technical Details

### 3D Reconstruction Pipeline

1. **Video Processing**: Extract frames from uploaded video
2. **Pose Detection**: Use MediaPipe Holistic to detect body landmarks
3. **Point Cloud Generation**: Create 3D point cloud from detected landmarks
4. **Mesh Generation**: Convert point cloud to triangle mesh using Poisson reconstruction
5. **Model Storage**: Save as OBJ file format

### Clothing Fitting

1. **Image Processing**: Extract clothing region from 2D image
2. **Region Mapping**: Determine corresponding region on 3D model
3. **Texture Mapping**: Map clothing image to model vertices
4. **Color Application**: Apply clothing colors to model vertices

### Dimension Extraction

- Extracts measurements at key body points (chest, waist, hips, etc.)
- Uses geometric analysis of 3D model vertices
- Provides measurements in centimeters

## Notes

- Video processing runs asynchronously in the background
- Supported video formats: MP4, MOV, AVI, MKV
- Supported image formats: JPG, JPEG, PNG, WEBP
- Models are stored in OBJ format for compatibility
- The system uses MediaPipe for pose detection and Open3D for 3D processing

## Future Enhancements

- Real-time video processing
- More sophisticated clothing segmentation
- Advanced texture mapping techniques
- Support for multiple clothing items simultaneously
- Integration with e-commerce platforms

# MountainHacks2025
