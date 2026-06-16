# Bug Fix Report — Duplicate Violations (Task 4)

## Symptom
A single uploaded image / camera frame sometimes produced **two** violation
records created at virtually the same time.

## Root cause (two independent contributors)
1. **AI pipeline (`ai/infer.py`)**
   - `_detect_base()` returned YOLO boxes **without NMS/IoU dedupe** (only
     plate detection was deduped). One physical motorcycle/car detected as two
     overlapping boxes → the motorcycle/car loop emitted two violation dicts.
   - The same plate could match more than one vehicle box, again yielding two
     dicts with the **same** `(violation_type, plate_number)`.
   - `views_ai.py` then created one `Violation` row per returned dict → duplicates.
2. **Backend (`core/views_ai.py`, `core/api.py`)**
   - No dedupe/cooldown/hash existed. In auto-detect mode the same stationary
     vehicle re-triggered every interval, creating a new row each time.

## Fixes
**AI layer**
- `_detect_base()` now applies `_dedupe_boxes(..., iou_threshold=0.6)` to every
  detected class (person/motorcycle/car/truck/bus).
- `analyze_image()` collapses duplicate `(violation_type, plate_number)`
  results, keeping the highest-confidence read, before returning.

**Backend layer (`core/violation_service.py` — new)**
- `compute_image_hash()` = SHA-256 of the uploaded frame bytes.
- `create_violation_deduped()` is now the single creation path for both
  `/analyze/` and `/detections/`. It suppresses a new row when:
  1. an identical `image_hash` + `violation_type` already exists, **or**
  2. the same `(plate, violation_type)` was stored within
     `VIOLATION_COOLDOWN_SECONDS` (default 30s).
- Runs inside `@transaction.atomic` so concurrent requests can't both insert.
- `views_ai.py` also dedupes identical results **within a single response**.

## Result
**One image = one violation record.** A suppressed duplicate returns the
existing violation with `created=False` and sends **no** second email.

## Tests
`DedupServiceTests` and `AnalyzeViewDedupTests` in `core/tests.py` assert that
identical hashes, cooldown repeats, and doubled AI results all yield exactly one
row, while a genuinely different violation type is **not** suppressed.
