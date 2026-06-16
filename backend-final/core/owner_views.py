"""Vehicle-owner endpoints.

  * VehicleOwnerViewSet   -> admin-managed CRUD over the owner registry (Task 1)
  * owner_lookup_view     -> public email+plate verification used by the
                             frontend "Check Challan" / login form (Task 3)

The lookup endpoint replaces password authentication: a user proves ownership
by supplying the email *and* the plate number that were registered together.
"""
from rest_framework import status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.response import Response

from .models import VehicleOwner, Violation
from .serializers import (
    VehicleOwnerSerializer,
    OwnerLookupSerializer,
    ViolationSerializer,
)


class VehicleOwnerViewSet(viewsets.ModelViewSet):
    """Full CRUD for registered vehicle owners (admin only).

    Routes (via DefaultRouter):
        GET    /api/owners/            list
        POST   /api/owners/            create
        GET    /api/owners/{id}/       retrieve
        PUT    /api/owners/{id}/       update
        PATCH  /api/owners/{id}/       partial update
        DELETE /api/owners/{id}/       delete
    """
    queryset = VehicleOwner.objects.all()
    serializer_class = VehicleOwnerSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        qs = super().get_queryset()
        # Optional filters for convenience (?plate=, ?email=, ?status=)
        plate = self.request.query_params.get("plate")
        email = self.request.query_params.get("email")
        st = self.request.query_params.get("status")
        if plate:
            qs = qs.filter(plate_number=plate.strip().upper())
        if email:
            qs = qs.filter(email__iexact=email.strip())
        if st:
            qs = qs.filter(status=st)
        return qs


@api_view(["POST"])
@permission_classes([AllowAny])
def owner_lookup_view(request):
    """Verify email + plate, and if they match an active owner return that
    owner's violations/challans. Replaces password login for normal users.

    Request : {"email": "...", "plate_number": "..."}
    Success : 200 {"owner": {...}, "violations": [...]}
    Failure : 401 {"detail": "No matching registered vehicle found ..."}
    """
    serializer = OwnerLookupSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    email = serializer.validated_data["email"]
    plate = serializer.validated_data["plate_number"]

    owner = VehicleOwner.objects.filter(
        email__iexact=email, plate_number=plate
    ).first()

    if owner is None:
        # Single generic error -> can't be used to probe which half was wrong.
        return Response(
            {"detail": "No matching registered vehicle found. "
                       "Please check the email and plate number."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    if owner.status != "active":
        return Response(
            {"detail": f"This vehicle registration is {owner.status}. "
                       f"Please contact support."},
            status=status.HTTP_403_FORBIDDEN,
        )

    violations = (
        Violation.objects.filter(vehicle__plate_number=owner.plate_number)
        .select_related("vehicle", "camera")
        .prefetch_related("evidence")
        .order_by("-created_at")
    )

    return Response(
        {
            "owner": {
                "id": owner.id,
                "user_name": owner.user_name,
                "email": owner.email,
                "plate_number": owner.plate_number,
                "status": owner.status,
                "registration_date": owner.registration_date,
            },
            "violations": ViolationSerializer(violations, many=True).data,
            "count": violations.count(),
        },
        status=status.HTTP_200_OK,
    )
