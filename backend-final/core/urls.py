from django.urls import path
from rest_framework.routers import DefaultRouter

from .contact_views import contact_view
from .challan_views import challan_status_view
from .views import CameraViewSet, VehicleViewSet, ViolationViewSet
from .api import create_detection
from .views_ai import AnalyzeView
from .views_stats import StatsView
from .auth_views import login_view, register_view, me_view, TokenRefreshView
from .owner_views import VehicleOwnerViewSet, owner_lookup_view

router = DefaultRouter()
router.register("cameras", CameraViewSet)
router.register("vehicles", VehicleViewSet)
router.register("violations", ViolationViewSet)
router.register("owners", VehicleOwnerViewSet)        # Task 1: owner CRUD

urlpatterns = [
    # Auth (password login kept for admin/staff)
    path("auth/login/", login_view, name="auth-login"),
    path("auth/register/", register_view, name="auth-register"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("auth/me/", me_view, name="auth-me"),

    # Task 3: public email + plate verification / challan lookup
    path("auth/lookup/", owner_lookup_view, name="owner-lookup"),
    path("challan-status/", challan_status_view, name="challan-status"),

    # AI + detection
    path("analyze/", AnalyzeView.as_view(), name="analyze"),
    path("detections/", create_detection, name="detections-create"),
    path("contact/", contact_view, name="contact"),

    # Stats for dashboard
    path("stats/", StatsView.as_view(), name="stats"),
]

urlpatterns += router.urls
