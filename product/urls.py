from rest_framework.routers import SimpleRouter

from .viewsets import CategoryViewSet, ProductViewSet

router = SimpleRouter()
router.register("categories", CategoryViewSet)
router.register("products", ProductViewSet)
urlpatterns = router.urls
