# Database Schema & ERD

## ERD (Mermaid)

```mermaid
erDiagram
    USER ||--o| VEHICLE_OWNER : "has (optional)"
    USER ||--o{ VEHICLE : owns
    VEHICLE_OWNER }o--|| VEHICLE : "linked by plate_number"
    VEHICLE ||--o{ LICENSE_PLATE : "OCR reads"
    VEHICLE ||--o{ VIOLATION : commits
    CAMERA ||--o{ VIOLATION : captures
    VIOLATION ||--o{ EVIDENCE : "has frames"

    VEHICLE_OWNER {
        int id PK "User ID"
        int user_id FK "auth user (nullable)"
        string user_name
        string email UK "unique, validated"
        string plate_number UK "unique, upper-cased"
        datetime registration_date
        string status "active|inactive|suspended"
        string phone "future expansion"
        datetime updated_at
    }
    VEHICLE {
        int id PK
        string plate_number UK
        string vehicle_type
        string color
        string owner_name
        int owner_id FK "auth user (nullable)"
    }
    LICENSE_PLATE {
        int id PK
        int vehicle_id FK
        string plate_number
        float confidence_score
        datetime created_at
    }
    VIOLATION {
        int id PK
        int vehicle_id FK
        int camera_id FK
        string violation_type
        decimal fine_amount
        string location
        string status
        string image_hash "dedup (Task 4)"
        datetime created_at
        datetime reviewed_at
        datetime completed_at
    }
    EVIDENCE {
        int id PK
        int violation_id FK
        string image_path
        datetime capture_time
    }
    CAMERA {
        int id PK
        string name UK
        string location
        string status
        datetime created_at
    }
```

## VehicleOwner table (Task 1)

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | BigAutoField | PK | The "User ID" |
| user_id | FK→auth_user | nullable, OneToOne | optional login link |
| user_name | varchar(128) | required | |
| email | EmailField | **unique**, validated | normalised lowercase |
| plate_number | varchar(32) | **unique** | normalised UPPER |
| registration_date | datetime | auto_now_add | |
| status | varchar(16) | choices | active / inactive / suspended |
| phone | varchar(32) | blank | reserved for expansion |
| updated_at | datetime | auto_now | |

**1 plate ↔ 1 email** is guaranteed because both `plate_number` and `email`
are individually unique. Email format is validated by `EmailField` plus
serializer-level checks.

## Violation change (Task 4)
Added `image_hash` (SHA-256 of the evidence frame, indexed) plus a composite
index on `(image_hash, violation_type)` to support fast duplicate detection.
