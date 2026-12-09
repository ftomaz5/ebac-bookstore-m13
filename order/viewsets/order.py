from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from catalog.models import Order
from catalog.serializers import OrderSerializer


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.prefetch_related("products").order_by("pk")
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
