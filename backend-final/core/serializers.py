from rest_framework import serializers

from .models import Camera, Vehicle, LicensePlate, Violation, Evidence, VehicleOwner


class CameraSerializer(serializers.ModelSerializer):
    class Meta:
        model = Camera
        fields = "__all__"


class LicensePlateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LicensePlate
        fields = ["id", "plate_number", "confidence_score", "created_at"]


class VehicleSerializer(serializers.ModelSerializer):
    plate_reads = LicensePlateSerializer(many=True, read_only=True)

    class Meta:
        model = Vehicle
        fields = [
            "id", "plate_number", "vehicle_type", "color", "owner_name", "plate_reads",
        ]


class EvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evidence
        fields = ["id", "image_path", "capture_time"]


class ViolationSerializer(serializers.ModelSerializer):
    vehicle_plate = serializers.CharField(source="vehicle.plate_number", read_only=True)
    vehicle_type = serializers.CharField(source="vehicle.vehicle_type", read_only=True)
    evidence = EvidenceSerializer(many=True, read_only=True)
    evidence_url = serializers.CharField(read_only=True)  # convenience: first image
    camera_name = serializers.CharField(source="camera.name", read_only=True, default="")

    class Meta:
        model = Violation
        fields = [
            "id",
            "vehicle", "vehicle_plate", "vehicle_type",
            "camera", "camera_name",
            "violation_type",
            "fine_amount",
            "location",
            "status",
            "created_at",
            "reviewed_at",
            "completed_at",
            "evidence",
            "evidence_url",
        ]
        read_only_fields = ["created_at", "reviewed_at", "completed_at", "evidence_url"]


class DetectionCreateSerializer(serializers.Serializer):
    """Manual detection creation payload (used by /api/detections/)."""
    plate_number = serializers.CharField(max_length=32)
    owner_name = serializers.CharField(max_length=128, required=False, allow_blank=True)

    violation_type = serializers.CharField(max_length=32)
    fine_amount = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    location = serializers.CharField(max_length=255, required=False, allow_blank=True)
    evidence_url = serializers.CharField(required=False, allow_blank=True)
    confidence_score = serializers.FloatField(required=False, default=0.0)
    camera_id = serializers.IntegerField(required=False)


class VehicleOwnerSerializer(serializers.ModelSerializer):
    """CRUD serializer for the registered vehicle-owner table (Task 1).

    Validation:
      * email     - format validated by EmailField + normalised to lowercase
      * plate     - normalised (upper, no surrounding space), uniqueness enforced
                    at DB level and surfaced as a friendly error here
      * 1 plate <-> 1 email is guaranteed because both columns are unique
    """

    class Meta:
        model = VehicleOwner
        fields = [
            "id",            # == User ID
            "user_name",
            "email",
            "plate_number",
            "registration_date",
            "status",
            "phone",
            "updated_at",
        ]
        read_only_fields = ["registration_date", "updated_at"]

    def validate_email(self, value):
        value = (value or "").strip().lower()
        if not value:
            raise serializers.ValidationError("Email is required.")
        qs = VehicleOwner.objects.filter(email__iexact=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "This email is already linked to a registered vehicle."
            )
        return value

    def validate_plate_number(self, value):
        value = (value or "").strip().upper()
        if not value:
            raise serializers.ValidationError("Plate number is required.")
        qs = VehicleOwner.objects.filter(plate_number=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "This plate number is already registered."
            )
        return value


class OwnerLookupSerializer(serializers.Serializer):
    """Email + plate verification payload for the public challan lookup (Task 3)."""
    email = serializers.EmailField()
    plate_number = serializers.CharField(max_length=32)

    def validate_email(self, value):
        return (value or "").strip().lower()

    def validate_plate_number(self, value):
        return (value or "").strip().upper()
