from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.conf import settings

from .models import Camera
from .serializers import DetectionCreateSerializer, ViolationSerializer
from .violation_service import create_violation_deduped
from .notifications import send_violation_email


@api_view(["POST"])
def create_detection(request):
    """Create a violation manually (useful for tests / bulk-imports).

    Goes through the same dedup service as the AI path (Task 4) and fires
    the owner notification email (Task 2).
    """
    serializer = DetectionCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    camera = None
    cam_id = data.get("camera_id")
    if cam_id:
        camera = Camera.objects.filter(pk=cam_id).first()

    violation, was_created = create_violation_deduped(
        plate_number=data["plate_number"],
        violation_type=data["violation_type"],
        fine_amount=data.get("fine_amount") or 0,
        location=data.get("location", ""),
        confidence=float(data.get("confidence_score") or 0.0),
        camera=camera,
        evidence_url=(data.get("evidence_url") or "").strip(),
        owner_name=(data.get("owner_name") or "").strip(),
    )

    email_result = None
    if was_created and getattr(settings, "NOTIFY_ON_DETECTION", True):
        email_result = send_violation_email(violation)

    return Response(
        {**ViolationSerializer(violation).data,
         "duplicate": not was_created,
         "email": email_result},
        status=status.HTTP_201_CREATED if was_created else status.HTTP_200_OK,
    )
