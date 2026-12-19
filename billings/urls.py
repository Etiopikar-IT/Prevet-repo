# billing/urls.py
from rest_framework.routers import DefaultRouter
from .views import (
    PublicPackagesViewSet,
    PublicPaymentMethodsViewSet,
    CompanyApplicantRequestViewSet,
)

router = DefaultRouter()
router.register("packages", PublicPackagesViewSet, basename="package")
router.register("payment-methods", PublicPaymentMethodsViewSet, basename="payment-method")
router.register("requests", CompanyApplicantRequestViewSet, basename="applicant-request")

urlpatterns = router.urls