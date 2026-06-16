# VLPR-TVD AI Module

YOLOv8 + EasyOCR pipeline. Public entry point: `infer.analyze_image(path)`
returns a list of violation dicts (deduplicated — one image, one violation
per (type, plate)).

## Setup
```bash
cd ai-final
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
Model weights (`yolov8n.pt`, `models/helmet.pt`, `models/license_plate.pt`,
optional `models/seatbelt.pt`) must sit in this folder as in the original zip.

## Usage
```python
from infer import analyze_image
results = analyze_image("some_frame.jpg")
```

## Files
- `infer.py`     – production inference pipeline (used by the backend)
- `main.py`      – standalone webcam demo loop (not used by the backend)
- `train_*.py`   – training scripts
- `seatbelt_heuristic.py` – pose-based seatbelt fallback

## Duplicate fix (Task 4)
`_detect_base` now NMS-dedupes vehicle/person boxes, and `analyze_image`
collapses duplicate (type, plate) violations before returning.
