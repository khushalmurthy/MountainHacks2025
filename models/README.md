# Baseline Model Directory

This directory contains the baseline crash dummy model that will be scaled to match user dimensions.

## Supported Formats

The system supports both **GLB** and **OBJ** formats. GLB is preferred if available.

## File Placement

Place your crash dummy model file in this directory with one of these names:

- **`baseline_dummy.glb`** (preferred - GLB format)
- **`baseline_dummy.obj`** (fallback - OBJ format)

## Priority

The system will check for files in this order:
1. `baseline_dummy.glb` (if found, this will be used)
2. `baseline_dummy.obj` (used if GLB is not found)
3. A simple fallback model will be created if neither exists

## File Requirements

- **GLB files**: Must be a valid GLB/glTF file. The system uses `trimesh` to load GLB files.
- **OBJ files**: Must be a valid OBJ file with vertices and faces.

## Example

```
models/
  ├── baseline_dummy.glb  ← Place your GLB file here
  └── README.md
```

## Notes

- The baseline model should represent a standard crash dummy with dimensions:
  - Height: 170 cm
  - Chest: 100 cm
  - Waist: 85 cm
  - Hips: 95 cm
  - Shoulder Width: 45 cm
  - Inseam: 80 cm
  - Arm Length: 60 cm

- The system will scale this baseline model to match user-provided dimensions.

