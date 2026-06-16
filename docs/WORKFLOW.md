# Full System Workflow (Task 5)

## End-to-end flow

```mermaid
flowchart TD
    A["Camera / uploaded frame"] --> B["Frontend: POST /api/analyze/ (image)"]
    B --> C["Backend AnalyzeView<br/>compute SHA-256 image_hash"]
    C --> D["ai.infer.analyze_image()"]
    D --> D1["YOLO detect + NMS dedupe boxes"]
    D1 --> D2["Helmet / seatbelt check"]
    D2 --> D3["Plate detect + OCR"]
    D3 --> D4["Collapse duplicate (type, plate)"]
    D4 --> E{"Violations found?"}
    E -- no --> E0["200 + scene message"]
    E -- yes --> F["create_violation_deduped()"]
    F --> G{"Duplicate?<br/>same hash OR within cooldown"}
    G -- yes --> G0["Return existing row<br/>(no new record, no email)"]
    G -- no --> H["Store Violation + Evidence"]
    H --> I["notifications.send_violation_email()"]
    I --> J["VehicleOwner lookup by plate"]
    J --> K{"Active owner?"}
    K -- yes --> L["SMTP send (HTML + evidence + reply-to)<br/>retry on failure"]
    K -- no --> M["Skip (logged)"]
    H --> N["201 -> frontend feed"]

    subgraph User
      U1["Login / Check Challan:<br/>email + plate"] --> U2["POST /api/auth/lookup/"]
      U2 --> U3["Verify against VehicleOwner"]
      U3 --> U4["Return that plate's challans"]
    end
```

## Module responsibilities

**AI module** — detect violation, dedupe detections, read plate, return a clean
list of `{violation_type, vehicle_type, plate_number, evidence_url, confidence}`.

**Backend** — hash the frame, store violations through the single deduped path,
look up the registered owner, and send the challan email. Exposes owner CRUD and
the public email+plate lookup.

**Frontend** — admin uploads/streams frames and reviews records; the public
verifies ownership with email+plate and sees their challans inline.

## Sequence (lookup)
1. User submits email + plate on Login ("Check My Challan") or `/check-challan`.
2. `POST /api/auth/lookup/` verifies both against `VehicleOwner` (active only).
3. On match → all violations for that plate are returned and rendered as cards.
4. On mismatch → single generic 401 (prevents probing other people's data).
