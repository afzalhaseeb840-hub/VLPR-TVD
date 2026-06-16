import logging

from django.conf import settings
from django.core.mail import send_mail
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

logger = logging.getLogger("vlpr")


@api_view(["POST"])
@permission_classes([AllowAny])
def contact_view(request):
    name = (request.data.get("name") or "").strip()
    email = (request.data.get("email") or "").strip()
    message = (request.data.get("message") or "").strip()

    if not name or not email or not message:
        return Response(
            {"detail": "name, email and message are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    # 1) Notify the project team — this one MUST succeed, so don't swallow errors.
    team_email = getattr(settings, "CONTACT_TEAM_EMAIL", settings.DEFAULT_FROM_EMAIL)
    try:
        send_mail(
            f"New contact message from {name}",
            f"From: {name} <{email}>\n\nMessage:\n{message}",
            settings.DEFAULT_FROM_EMAIL,
            [team_email],
            fail_silently=False,
        )
    except Exception as exc:
        logger.error("Contact email to team failed: %s", exc)
        return Response(
            {"detail": "Could not send your message right now. Please try again later."},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    # 2) Send a confirmation to the user — best-effort; a failure here must NOT
    #    flip the request to an error, since the team already got the message.
    try:
        send_mail(
            "We received your message - VLPR-TVD",
            f"Dear {name},\n\n"
            f"Thank you for contacting VLPR-TVD. We received your message and will "
            f"get back to you shortly.\n\nYour message:\n{message}\n\n"
            f"Regards,\nVLPR-TVD Traffic Intelligence",
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=True,
        )
    except Exception as exc:
        logger.warning("Contact confirmation to %s failed: %s", email, exc)

    return Response({"detail": "Message sent"}, status=status.HTTP_200_OK)