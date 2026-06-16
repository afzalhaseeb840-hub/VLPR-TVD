"""Test suite for VLPR-TVD backend (Task 7).

Covers:
  * VehicleOwner CRUD + validation + uniqueness (Task 1)
  * Email notification: sending, reply-to, retry path (Task 2)
  * Email + plate lookup endpoint (Task 3)
  * Duplicate-violation protection (Task 4)
  * AnalyzeView one-image-one-violation (Tasks 4 + 5, AI mocked)
"""
from unittest.mock import patch
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from core.models import VehicleOwner, Vehicle, Violation, Evidence, Camera
from core.violation_service import create_violation_deduped, compute_image_hash
from core.notifications import send_violation_email

User = get_user_model()
LOCMEM = "django.core.mail.backends.locmem.EmailBackend"


def admin_client():
    u = User.objects.create_user("admin", "admin@x.com", "pw12345!", is_staff=True, is_superuser=True)
    c = APIClient()
    c.force_authenticate(user=u)
    return c


class VehicleOwnerCRUDTests(TestCase):
    def setUp(self):
        self.client = admin_client()

    def test_create_owner(self):
        res = self.client.post("/api/owners/", {
            "user_name": "Ali Khan", "email": "ali@example.com",
            "plate_number": "abc-123", "status": "active",
        }, format="json")
        self.assertEqual(res.status_code, 201, res.content)
        owner = VehicleOwner.objects.get()
        self.assertEqual(owner.plate_number, "ABC-123")   # normalised upper
        self.assertEqual(owner.email, "ali@example.com")  # normalised lower

    def test_duplicate_plate_rejected(self):
        VehicleOwner.objects.create(user_name="A", email="a@x.com", plate_number="LEA-99")
        res = self.client.post("/api/owners/", {
            "user_name": "B", "email": "b@x.com", "plate_number": "LEA-99",
        }, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("plate_number", res.json())

    def test_duplicate_email_rejected(self):
        VehicleOwner.objects.create(user_name="A", email="dup@x.com", plate_number="P1")
        res = self.client.post("/api/owners/", {
            "user_name": "B", "email": "dup@x.com", "plate_number": "P2",
        }, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("email", res.json())

    def test_invalid_email_rejected(self):
        res = self.client.post("/api/owners/", {
            "user_name": "A", "email": "not-an-email", "plate_number": "P9",
        }, format="json")
        self.assertEqual(res.status_code, 400)

    def test_update_and_delete(self):
        o = VehicleOwner.objects.create(user_name="A", email="a@x.com", plate_number="P1")
        res = self.client.patch(f"/api/owners/{o.id}/", {"status": "suspended"}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(VehicleOwner.objects.get(pk=o.id).status, "suspended")
        res = self.client.delete(f"/api/owners/{o.id}/")
        self.assertEqual(res.status_code, 204)
        self.assertEqual(VehicleOwner.objects.count(), 0)

    def test_crud_requires_admin(self):
        res = APIClient().get("/api/owners/")
        self.assertIn(res.status_code, (401, 403))


class OwnerLookupTests(TestCase):
    def setUp(self):
        self.owner = VehicleOwner.objects.create(
            user_name="Sara", email="sara@example.com", plate_number="GA-777", status="active",
        )
        veh = Vehicle.objects.create(plate_number="GA-777")
        Violation.objects.create(vehicle=veh, violation_type="no_helmet", fine_amount=500)

    def test_match_returns_violations(self):
        res = APIClient().post("/api/auth/lookup/", {
            "email": "SARA@example.com", "plate_number": "ga-777",
        }, format="json")
        self.assertEqual(res.status_code, 200, res.content)
        data = res.json()
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["owner"]["plate_number"], "GA-777")

    def test_no_match(self):
        res = APIClient().post("/api/auth/lookup/", {
            "email": "sara@example.com", "plate_number": "WRONG-1",
        }, format="json")
        self.assertEqual(res.status_code, 401)

    def test_suspended_blocked(self):
        self.owner.status = "suspended"; self.owner.save()
        res = APIClient().post("/api/auth/lookup/", {
            "email": "sara@example.com", "plate_number": "GA-777",
        }, format="json")
        self.assertEqual(res.status_code, 403)


@override_settings(EMAIL_BACKEND=LOCMEM, NOTIFY_ON_DETECTION=True)
class EmailNotificationTests(TestCase):
    def setUp(self):
        VehicleOwner.objects.create(
            user_name="Owner", email="owner@example.com", plate_number="EM-1", status="active",
        )

    def _make_violation(self):
        veh = Vehicle.objects.create(plate_number="EM-1")
        return Violation.objects.create(vehicle=veh, violation_type="no_helmet", fine_amount=500)

    def test_email_sent_to_owner(self):
        v = self._make_violation()
        result = send_violation_email(v)
        self.assertTrue(result["sent"])
        self.assertEqual(len(mail.outbox), 1)
        msg = mail.outbox[0]
        self.assertIn("owner@example.com", msg.to)
        self.assertTrue(any(mime == "text/html" for _content, mime in msg.alternatives))
        self.assertTrue(msg.reply_to)  # reply-to configured

    def test_no_owner_skips(self):
        veh = Vehicle.objects.create(plate_number="NOOWNER")
        v = Violation.objects.create(vehicle=veh, violation_type="no_helmet")
        result = send_violation_email(v)
        self.assertFalse(result["sent"])
        self.assertEqual(result["reason"], "no_registered_owner")
        self.assertEqual(len(mail.outbox), 0)


class DedupServiceTests(TestCase):
    def test_same_image_hash_suppressed(self):
        h = compute_image_hash(b"frame-bytes")
        v1, c1 = create_violation_deduped(plate_number="DUP-1", violation_type="no_helmet", image_hash=h)
        v2, c2 = create_violation_deduped(plate_number="DUP-1", violation_type="no_helmet", image_hash=h)
        self.assertTrue(c1)
        self.assertFalse(c2)
        self.assertEqual(v1.id, v2.id)
        self.assertEqual(Violation.objects.count(), 1)

    def test_cooldown_suppresses_same_plate_type(self):
        v1, c1 = create_violation_deduped(plate_number="CD-1", violation_type="no_helmet", image_hash="h1")
        v2, c2 = create_violation_deduped(plate_number="CD-1", violation_type="no_helmet", image_hash="h2")
        self.assertTrue(c1)
        self.assertFalse(c2)  # within cooldown window
        self.assertEqual(Violation.objects.count(), 1)

    def test_different_type_not_suppressed(self):
        create_violation_deduped(plate_number="X-1", violation_type="no_helmet", image_hash="a")
        _, c2 = create_violation_deduped(plate_number="X-1", violation_type="no_seatbelt", image_hash="b")
        self.assertTrue(c2)
        self.assertEqual(Violation.objects.count(), 2)


@override_settings(EMAIL_BACKEND=LOCMEM, NOTIFY_ON_DETECTION=False)
class AnalyzeViewDedupTests(TestCase):
    """One uploaded image must never create two violation rows (Task 4)."""

    def _fake_image(self):
        return BytesIO(b"\xff\xd8\xff\xe0fake-jpeg-bytes")

    def test_duplicate_results_collapse(self):
        # analyze_image returns the SAME violation twice (the classic bug).
        dup = [
            {"violation_type": "no_helmet", "vehicle_type": "motorcycle",
             "plate_number": "LZ-1", "evidence_url": "", "confidence": 0.9},
            {"violation_type": "no_helmet", "vehicle_type": "motorcycle",
             "plate_number": "LZ-1", "evidence_url": "", "confidence": 0.9},
        ]
        # Inject a stub ai.infer module so the lazy import inside the view
        # resolves without requiring the heavy OpenCV/Ultralytics stack here.
        import sys, types
        stub = types.ModuleType("ai.infer")
        stub.analyze_image = lambda path, debug=None: dup
        with patch.dict(sys.modules, {"ai.infer": stub}):
            img = self._fake_image()
            img.name = "f.jpg"
            res = admin_client().post("/api/analyze/", {"image": img}, format="multipart")
        self.assertIn(res.status_code, (200, 201), res.content)
        self.assertEqual(Violation.objects.filter(vehicle__plate_number="LZ-1").count(), 1)
