from rest_framework import serializers

from .models import Category, Order, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name")


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        source="category", queryset=Category.objects.all(), write_only=True,
    )

    class Meta:
        model = Product
        fields = ("id", "name", "price", "description", "active", "category", "category_id")


class OrderSerializer(serializers.ModelSerializer):
    products = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Product.objects.all(), allow_empty=False,
    )

    class Meta:
        model = Order
        fields = ("id", "products", "created_at")
        read_only_fields = ("created_at",)
