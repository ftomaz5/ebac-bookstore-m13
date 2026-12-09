from django.test import TestCase

from .models import Category, Product
from .serializers import CategorySerializer, OrderSerializer, ProductSerializer


class SerializerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Fiction")
        cls.product = Product.objects.create(
            name="Book", price="25.90", category=cls.category,
        )

    def test_category_create(self):
        serializer = CategorySerializer(data={"name": "History"})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        category = serializer.save()
        self.assertEqual(serializer.data, {"id": category.pk, "name": "History"})

    def test_category_missing_and_duplicate(self):
        for data in ({}, {"name": "Fiction"}):
            with self.subTest(data=data):
                serializer = CategorySerializer(data=data)
                self.assertFalse(serializer.is_valid())
                self.assertIn("name", serializer.errors)

    def test_product_create_and_nested_category(self):
        serializer = ProductSerializer(data={
            "name": "New book", "price": "12.50", "category_id": self.category.pk,
        })
        self.assertTrue(serializer.is_valid(), serializer.errors)
        product = serializer.save()
        self.assertEqual(product.category_id, self.category.pk)
        self.assertEqual(set(serializer.data), {
            "id", "name", "price", "description", "active", "category",
        })
        self.assertEqual(serializer.data["price"], "12.50")
        self.assertEqual(serializer.data["category"], {
            "id": self.category.pk, "name": "Fiction",
        })

    def test_product_rejects_missing_fields(self):
        serializer = ProductSerializer(data={})
        self.assertFalse(serializer.is_valid())
        self.assertEqual(set(serializer.errors), {"name", "price", "category_id"})

    def test_product_rejects_zero_price_and_unknown_category(self):
        serializer = ProductSerializer(data={
            "name": "Book", "price": "0.00", "category_id": self.category.pk + 1000,
        })
        self.assertFalse(serializer.is_valid())
        self.assertEqual(set(serializer.errors), {"price", "category_id"})

    def test_order_create_and_relationship(self):
        serializer = OrderSerializer(data={"products": [self.product.pk]})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        order = serializer.save()
        self.assertEqual(list(order.products.all()), [self.product])
        self.assertEqual(set(serializer.data), {"id", "products", "created_at"})
        self.assertEqual(serializer.data["products"], [self.product.pk])
        self.assertTrue(serializer.data["created_at"])

    def test_order_rejects_missing_empty_and_unknown_products(self):
        for data in ({}, {"products": []}, {"products": [self.product.pk + 1000]}):
            with self.subTest(data=data):
                serializer = OrderSerializer(data=data)
                self.assertFalse(serializer.is_valid())
                self.assertIn("products", serializer.errors)
