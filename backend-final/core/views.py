from django.utils import timezone
from rest_framework import status as http_status
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Camera, Vehicle, Violation
from .serializers import CameraSerializer, VehicleSerializer, ViolationSerializer
from django.conf import settings
from django.core.mail import send_mail
from rest_framework.permissions import IsAdminUser, IsAuthenticated


class CameraViewSet(viewsets.ModelViewSet):
    queryset = Camera.objects.all().order_by("name")
    serializer_class = CameraSerializer


class VehicleViewSet(viewsets.ModelViewSet):
    queryset = Vehicle.objects.all().order_by("plate_number")
    serializer_class = VehicleSerializer


class ViolationViewSet(viewsets.ModelViewSet):
    queryset = Violation.objects.all().select_related("vehicle", "camera").prefetch_related("evidence")
    serializer_class = ViolationSerializer

    def perform_update(self, serializer):
        """Auto-stamp reviewed_at/completed_at when status changes through them."""
        new_status = serializer.validated_data.get("status")
        instance = serializer.instance
        now = timezone.now()
        update_kwargs = {}
        if new_status and new_status != instance.status:
            if new_status == "reviewed" and instance.reviewed_at is None:
                update_kwargs["reviewed_at"] = now
            if new_status == "completed" and instance.completed_at is None:
                update_kwargs["completed_at"] = now
                if instance.reviewed_at is None:
                    update_kwargs["reviewed_at"] = now
        serializer.save(**update_kwargs)

    @action(detail=True, methods=["post"])
    def review(self, request, pk=None):
        v = self.get_object()
        v.status = "reviewed"
        v.reviewed_at = timezone.now()
        v.save(update_fields=["status", "reviewed_at"])
        return Response(self.get_serializer(v).data)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        v = self.get_object()
        now = timezone.now()
        v.status = "completed"
        v.completed_at = now
        if v.reviewed_at is None:
            v.reviewed_at = now
        v.save(update_fields=["status", "reviewed_at", "completed_at"])
        return Response(self.get_serializer(v).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        v = self.get_object()
        v.status = "rejected"
        v.save(update_fields=["status"])
        return Response(self.get_serializer(v).data)



    def get_queryset(self):
        """Admins see all violations; normal users see only their own vehicles'."""
        qs = super().get_queryset()
        user = self.request.user
        if user.is_authenticated and not user.is_staff:
            qs = qs.filter(vehicle__owner=user)
        return qs

    @action(detail=True, methods=["post"], permission_classes=[IsAdminUser])
    def issue_challan(self, request, pk=None):
        v = self.get_object()

        now = timezone.now()
        v.status = "completed"
        v.completed_at = now

        if v.reviewed_at is None:
            v.reviewed_at = now

        v.save(update_fields=["status", "reviewed_at", "completed_at"])

        emailed = self._email_challan(v)

        data = self.get_serializer(v).data
        data["challan_emailed"] = emailed

        return Response(data)

    def _email_challan(self, v):
        owner = getattr(v.vehicle, "owner", None)

        to_email = owner.email if (owner and owner.email) else ""

        if not to_email:
            return False

        subject = f"Traffic Challan - {v.vehicle.plate_number}"

        body = (
            f"Dear {v.vehicle.owner_name or 'Vehicle Owner'},\n\n"
            f"A traffic violation has been recorded for your vehicle.\n\n"
            f"Plate Number : {v.vehicle.plate_number}\n"
            f"Violation    : {v.get_violation_type_display()}\n"
            f"Fine Amount  : Rs. {v.fine_amount}\n"
            f"Location     : {v.location or 'N/A'}\n"
            f"Date/Time    : {v.created_at.strftime('%Y-%m-%d %H:%M')}\n"
            f"Challan No.  : VLPR-{v.id:06d}\n\n"
            f"Please pay the fine before the due date.\n\n"
            f"Regards,\nVLPR-TVD Traffic Intelligence"
        )

        send_mail(
            subject,
            body,
            settings.DEFAULT_FROM_EMAIL,
            [to_email],
            fail_silently=False,
        )

        return True
