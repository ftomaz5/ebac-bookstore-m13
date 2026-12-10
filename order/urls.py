from rest_framework.routers import SimpleRouter

from .viewsets import OrderViewSet

router = SimpleRouter()
router.register("orders", OrderViewSet)
urlpatterns = router.urls
