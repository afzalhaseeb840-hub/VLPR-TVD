"""AI analysis endpoint.

Accepts one uploaded image, runs the dual motorcycle/car detection pipeline,
and persists any violations found. Returns a list of Violation objects
(possibly empty). The request itself is always 200/201 - "no violation"
is represented as an empty list rather than an error.

Task 4: every violation goes through create_violation_deduped, and the
uploaded frame's content hash is used so the same image can never create
two records. Task 2: each newly stored violation triggers an owner email.
"""
from pathlib import Path

from django.conf import settings
from django.core.files.storage import default_storage
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import Camera, Violation
from core.serializers import ViolationSerializer
from core.violation_service import create_violation_deduped, compute_image_hash
from core.notifications import send_violation_email


DEFAULT_FINE = {
    "no_helmet": 500,
    "no_seatbelt": 750,
}


class AnalyzeView(APIView):
    def post(self, request):
        img = request.FILES.get("image")
        if not img:
            return Response(
                {"error": "image is required (multipart/form-data key: image)"},
                status=400,
            )

        camera_name = (
            request.data.get("camera")
            or request.data.get("camera_name")
            or "Browser Webcam"
        )
        location = request.data.get("location") or "Live Camera"

        # Read bytes once: used both for the content hash (dedup) and to save.
        raw_bytes = img.read()
        image_hash = compute_image_hash(raw_bytes)
        img.seek(0)

        temp_path = default_storage.save(f"tmp/{img.name}", img)
        full_path = Path(default_storage.path(temp_path))

        # Lazy import so the API can boot without the heavy CV stack present
        # (e.g. on a DB-only test host). Import errors surface only on use.
        from ai.infer import analyze_image

        debug = {}
        try:
            results = analyze_image(full_path, debug=debug)
        finally:
            try:
                default_storage.delete(temp_path)
            except Exception:
                pass

        if not results:
            msg = _describe_scene(debug)
            return Response(
                {"message": msg, "violations": [], "debug": debug},
                status=200,
            )

        camera, _ = Camera.objects.get_or_create(
            name=camera_name,
            defaults={"location": location, "status": "online"},
        )

        created = []
        emails = []
        # Dedupe identical (plate, type) results inside this single response too.
        seen_keys = set()
        for r in results:
            plate_number = (r.get("plate_number") or "UNKNOWN").strip().upper() or "UNKNOWN"
            violation_type = r.get("violation_type") or "no_helmet"
            key = (plate_number, violation_type)
            if key in seen_keys:
                continue
            seen_keys.add(key)

            vehicle_type = r.get("vehicle_type") or "motorcycle"
            confidence = float(r.get("confidence") or 0.0)
            fine = DEFAULT_FINE.get(violation_type, 500)

            violation, was_created = create_violation_deduped(
                plate_number=plate_number,
                violation_type=violation_type,
                vehicle_type=vehicle_type,
                fine_amount=fine,
                location=location,
                confidence=confidence,
                camera=camera,
                evidence_url=r.get("evidence_url") or "",
                image_hash=image_hash,
            )

            if was_created:
                created.append(violation)
                if getattr(settings, "NOTIFY_ON_DETECTION", True):
                    emails.append(send_violation_email(violation))

        return Response(
            {
                "violations": ViolationSerializer(created, many=True).data,
                "emails": emails,
                "debug": debug,
            },
            status=201 if created else 200,
        )


def _describe_scene(debug: dict) -> str:
    """Build a human-readable message summarising what was detected."""
    if not debug:
        return "No violation detected"
    parts = []
    m = debug.get("motorcycles", 0)
    c = debug.get("cars", 0) + debug.get("trucks", 0) + debug.get("buses", 0)
    p = debug.get("persons", 0)
    pl = debug.get("plates", 0)

    if m == 0 and c == 0 and p == 0:
        return (
            "No motorcycles, cars, or people detected. "
            "Try a clearer image or a different angle."
        )

    scene = []
    if m:
        scene.append(f"{m} motorcycle{'s' if m > 1 else ''}")
    if c:
        scene.append(f"{c} car/truck/bus")
    if p:
        scene.append(f"{p} person/people")
    parts.append("Detected " + ", ".join(scene) + ".")

    if pl:
        parts.append(f"Found {pl} license plate{'s' if pl > 1 else ''}.")

    hw = debug.get("helmet_worn", 0)
    hnw = debug.get("helmet_not_worn", 0)
    if m and hw and not hnw:
        parts.append(
            "Helmet(s) appear to be worn - no violation. "
            "Upload a no-helmet photo to see a violation trigger."
        )
    elif m and not hw and not hnw:
        parts.append(
            "The helmet model didn't make a clear call on the rider. "
            "Try a closer shot of the rider's head."
        )

    mode = debug.get("seatbelt_mode")
    if c:
        if mode == "disabled":
            parts.append(
                "Seatbelt check is disabled (no seatbelt.pt and pose model not available)."
            )
        elif mode == "pose_heuristic":
            parts.append(
                "Seatbelt check used the pose-based heuristic. "
                "For reliable results, train seatbelt.pt - see README."
            )

    for note in debug.get("notes", []):
        parts.append(f"INFO: {note}")

    return " ".join(parts)
