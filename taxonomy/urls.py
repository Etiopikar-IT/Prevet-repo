from rest_framework.routers import DefaultRouter

from .views import PublicCategoriesViewSet, PublicSectorsViewSet


router = DefaultRouter()

router.register(
    "sectors",
    PublicSectorsViewSet,
    basename="sector",
)

router.register(
    "categories",
    PublicCategoriesViewSet,
    basename="category",
)

urlpatterns = router.urls