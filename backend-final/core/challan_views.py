from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Violation

User = get_user_model()


@api_view(["POST"])
@permission_classes([AllowAny])
def challan_status_view(request):
    email = (request.data.get("email") or "").strip().lower()
    if not email:
        return Response({"detail": "email is required"}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.filter(email__iexact=email).first()

    # Only email a registered account (so the system can't be used to spam random addresses)
    if user:
        violations = list(
            Violation.objects.filter(vehicle__owner=user)
            .select_related("vehicle")
            .order_by("-created_at")
        )

        if violations:
            lines = []
            for v in violations:
                lines.append(
                    f"- Challan #VLPR-{v.id:06d}\n"
                    f"  Vehicle  : {v.vehicle.plate_number}\n"
                    f"  Owner    : {v.vehicle.owner_name or user.first_name}\n"
                    f"  Violation: {v.get_violation_type_display()}\n"
                    f"  Fine     : Rs. {v.fine_amount}\n"
                    f"  Status   : {v.get_status_display()}\n"
                    f"  Date     : {v.created_at.strftime('%Y-%m-%d %H:%M')}"
                )
            body = (
                f"Dear {user.first_name or 'Vehicle Owner'},\n\n"
                f"Here is your traffic challan status:\n\n"
                + "\n\n".join(lines)
                + "\n\nPlease pay any pending fines before the due date.\n\n"
                f"Regards,\nVLPR-TVD Traffic Intelligence"
            )
            send_mail("Your Traffic Challan Status - VLPR-TVD", body,
                      settings.DEFAULT_FROM_EMAIL, [email], fail_silently=True)
        else:
            body = (
                f"Dear {user.first_name or 'Vehicle Owner'},\n\n"
                f"Good news — no traffic challan was found for your account. "
                f"Keep driving safely!\n\n"
                f"Regards,\nVLPR-TVD Traffic Intelligence"
            )
            send_mail("No Challan Found - VLPR-TVD", body,
                      settings.DEFAULT_FROM_EMAIL, [email], fail_silently=True)

    # Always the same generic reply, so no one can probe other people's emails
    return Response(
        {"detail": "If this email is registered, your challan status has been emailed to it."},
        status=status.HTTP_200_OK,
    )