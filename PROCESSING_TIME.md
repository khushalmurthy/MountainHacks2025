# Processing Time Estimates

## Average Processing Times

### Video Processing Pipeline

The processing time depends on several factors:
- **Video length** (duration)
- **Video resolution** (width × height)
- **Frame rate** (fps)
- **System performance** (CPU/GPU)
- **Available libraries** (MediaPipe/Open3D)

### Current Configuration

- **Frame Extraction Interval**: Every 10th frame (configurable in `core/config.py`)
- **Minimum Frames Required**: 30 frames
- **Processing Mode**: 
  - Full: With MediaPipe + Open3D (Python 3.11/3.12)
  - Fallback: Basic image processing (Python 3.13)

### Estimated Processing Times

#### Small Video (10-30 seconds, 720p, 30fps)
- **Frame Extraction**: 5-15 seconds
- **Pose Detection** (MediaPipe): 10-30 seconds
- **Point Cloud Creation**: 5-10 seconds
- **Mesh Generation** (Open3D): 10-20 seconds
- **Total**: **30-75 seconds** (~1-1.5 minutes)

#### Medium Video (30-60 seconds, 1080p, 30fps)
- **Frame Extraction**: 15-30 seconds
- **Pose Detection** (MediaPipe): 30-60 seconds
- **Point Cloud Creation**: 10-20 seconds
- **Mesh Generation** (Open3D): 20-40 seconds
- **Total**: **75-150 seconds** (~1.5-2.5 minutes)

#### Large Video (60+ seconds, 1080p, 30fps)
- **Frame Extraction**: 30-60 seconds
- **Pose Detection** (MediaPipe): 60-120 seconds
- **Point Cloud Creation**: 20-40 seconds
- **Mesh Generation** (Open3D): 40-80 seconds
- **Total**: **150-300 seconds** (~2.5-5 minutes)

### Fallback Mode (Without MediaPipe/Open3D)

When using Python 3.13 without MediaPipe/Open3D:
- **Frame Extraction**: Same as above
- **Basic Pose Detection**: 5-15 seconds (much faster, less accurate)
- **Simple Model Generation**: 2-5 seconds
- **Total**: **10-30 seconds** (~0.5-1 minute)

*Note: Fallback mode is faster but produces less accurate 3D models.*

### Factors Affecting Processing Time

1. **Video Length**: Longer videos = more frames = longer processing
2. **Resolution**: Higher resolution = slower frame processing
3. **Frame Rate**: Higher fps = more frames to process
4. **System Resources**: 
   - CPU: Affects pose detection speed
   - RAM: Affects mesh generation
   - GPU: Not currently used, but could speed up MediaPipe
5. **Library Availability**: MediaPipe + Open3D = slower but more accurate

### Optimization Tips

1. **Reduce Frame Interval**: Change `FRAME_EXTRACTION_INTERVAL` from 10 to 20 for faster processing (less accurate)
2. **Lower Resolution**: Resize video before upload
3. **Shorter Videos**: Use 10-30 second clips for faster processing
4. **Use Full Libraries**: Python 3.11/3.12 with MediaPipe/Open3D for best quality

### Real-World Examples

**Example 1: 15-second video, 720p, 30fps**
- Frames extracted: ~45 frames
- Processing time: **~45-60 seconds**

**Example 2: 45-second video, 1080p, 30fps**
- Frames extracted: ~135 frames
- Processing time: **~2-3 minutes**

**Example 3: 60-second video, 720p, 30fps (fallback mode)**
- Frames extracted: ~180 frames
- Processing time: **~20-30 seconds** (less accurate)

### Status Polling

The frontend polls the status endpoint every 3 seconds. Processing typically completes within:
- **Small videos**: 1-2 minutes
- **Medium videos**: 2-3 minutes
- **Large videos**: 3-5 minutes

### Timeout Settings

- Frontend polling timeout: 5 minutes (300 seconds)
- If processing takes longer, check the backend logs

## Summary

**Average Processing Time**: **1-3 minutes** for typical videos (30-60 seconds)

**Fastest**: Fallback mode (~30 seconds) - less accurate
**Most Accurate**: Full MediaPipe + Open3D mode (~2-3 minutes)

