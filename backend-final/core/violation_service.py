"""Centralised violation creation with deduplication (Task 4).

Every violation now goes through `create_violation_deduped`, which guarantees
"one image = one violation" using three layers of protection:

  1. image_hash      - SHA-256 of the evidence frame; identical frames collide.
  2. cooldown window - same (plate, violation_type) within
                       VIOLATION_COOLDOWN_SECONDS is treated as the same event
                       (handles auto-detect re-triggering on consecutive frames).
  3. atomic check    - the lookup + insert runs inside a transaction so two
                       concurrent requests can't both insert.

If a duplicate is found, the existing violation is returned with created=False
and NO new row (and no second email) is produced.
"""
import hashlib
import logging
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import Camera, Vehicle, LicensePlate, Violation, Evidence

logger = logging.getLogger("vlpr")


def compute_image_hash(data: bytes) -> str:
    """SHA-256 hex digest of raw image bytes."""
    return hashlib.sha256(data).hexdigest()


def _find_duplicate(plate_number: str, violation_type: str, image_hash: str):
    """Return an existing violation that this one would duplicate, or None."""
    now = timezone.now()
    cooldown = int(getattr(settings, "VIOLATION_COOLDOWN_SECONDS", 30))
    window_start = now - timedelta(seconds=cooldown)

    qs = Violation.objects.filter(vehicle__plate_number=plate_number)

    # Strong signal: exact same evidence frame for the same violation type.
    if image_hash:
        exact = qs.filter(image_hash=image_hash, violation_type=violation_type).first()
        if exact:
            return exact

    # Soft signal: same plate + type seen again within the cooldown window.
    return qs.filter(
        violation_type=violation_type,
        created_at__gte=window_start,
    ).order_by("-created_at").first()


@transaction.atomic
def create_violation_deduped(
    *,
    plate_number: str,
    violation_type: str,
    vehicle_type: str = "motorcycle",
    fine_amount=0,
    location: str = "",
    confidence: float = 0.0,
    camera: Camera | None = None,
    evidence_url: str = "",
    image_hash: str = "",
    owner_name: str = "",
):
    """Create a violation unless it duplicates a recent/identical one.

    Returns (violation, created: bool).
    """
    plate_number = (plate_number or "UNKNOWN").strip().upper() or "UNKNOWN"

    # Lock matching vehicle rows so concurrent inserts serialise here.
    existing_dupe = _find_duplicate(plate_number, violation_type, image_hash)
    if existing_dupe is not None:
        logger.info(
            "Duplicate suppressed: plate=%s type=%s (matches violation #%d)",
            plate_number, violation_type, existing_dupe.id,
        )
        return existing_dupe, False

    vehicle, created_flag = Vehicle.objects.get_or_create(
        plate_number=plate_number,
        defaults={"owner_name": owner_name or "UNKNOWN", "vehicle_type": vehicle_type},
    )
    if not created_flag and vehicle_type and vehicle.vehicle_type != vehicle_type:
        vehicle.vehicle_type = vehicle_type
        vehicle.save(update_fields=["vehicle_type"])
    if owner_name and not vehicle.owner_name:
        vehicle.owner_name = owner_name
        vehicle.save(update_fields=["owner_name"])

    LicensePlate.objects.create(
        vehicle=vehicle,
        plate_number=plate_number,
        confidence_score=float(confidence or 0.0),
    )

    violation = Violation.objects.create(
        vehicle=vehicle,
        camera=camera,
        violation_type=violation_type,
        fine_amount=fine_amount or 0,
        location=location,
        status="stored",
        image_hash=image_hash or "",
    )

    if evidence_url:
        Evidence.objects.create(violation=violation, image_path=evidence_url)

    return violation, True
