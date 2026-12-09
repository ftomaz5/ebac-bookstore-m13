from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from catalog.models import Product
from catalog.serializers import ProductSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category").order_by("pk")
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def destroy(self, request, *args, **kwargs):
        product = self.get_object()
        if product.orders.exists():
            return Response(
                {"detail": "O produto pertence a um pedido."},
                status=status.HTTP_409_CONFLICT,
            )
        self.perform_destroy(product)
        return Response(status=status.HTTP_204_NO_CONTENT)
