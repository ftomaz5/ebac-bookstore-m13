from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Category, Order, Product


class BookstoreViewSetTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(username="api-test")
        cls.token = Token.objects.create(user=cls.user)
        cls.category = Category.objects.create(name="Tecnologia")
        cls.product = Product.objects.create(
            name="Django", price="39.90", category=cls.category,
        )

    def test_lists_all_three_resources(self):
        order = Order.objects.create(owner=self.user)
        order.products.add(self.product)
        for name, item in (
            ("category-list", self.category),
            ("product-list", self.product),
            ("order-list", order),
        ):
            with self.subTest(route=name):
                headers = {"HTTP_AUTHORIZATION": f"Token {self.token.key}"} if name == "order-list" else {}
                response = self.client.get(reverse(name), **headers)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["count"], 1)
                self.assertEqual(response.json()["results"][0]["id"], item.pk)

    def test_creates_category(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(reverse("category-list"), {"name": "Ficcao"})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Category.objects.filter(name="Ficcao").exists())

    def test_creates_product_and_returns_nested_category(self):
        self.client.force_authenticate(self.user)
        response = self.client.post(reverse("product-list"), {
            "name": "REST", "price": "20.00", "category_id": self.category.pk,
        }, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["category"]["id"], self.category.pk)

    def test_creates_order_and_persists_products(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.post(
            reverse("order-list"), {"products": [self.product.pk]}, format="json",
        )
        self.assertEqual(response.status_code, 201)
        order = Order.objects.get(pk=response.json()["id"])
        self.assertEqual(order.owner, self.user)
        self.assertEqual(list(order.products.all()), [self.product])

    def test_rejects_order_without_products(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.post(
            reverse("order-list"), {"products": []}, format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("products", response.json())

    def test_retrieves_single_product(self):
        response = self.client.get(reverse("product-detail", args=[self.product.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["id"], self.product.pk)

    def test_deletes_order_but_keeps_its_product(self):
        order = Order.objects.create(owner=self.user)
        order.products.add(self.product)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.delete(reverse("order-detail", args=[order.pk]))
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Order.objects.filter(pk=order.pk).exists())
        self.assertTrue(Product.objects.filter(pk=self.product.pk).exists())

    def test_blocks_deletion_of_linked_objects(self):
        order = Order.objects.create()
        order.products.add(self.product)
        self.client.force_authenticate(self.user)
        for name, item in (
            ("category-detail", self.category),
            ("product-detail", self.product),
        ):
            with self.subTest(route=name):
                response = self.client.delete(reverse(name, args=[item.pk]))
                self.assertEqual(response.status_code, 409)
                self.assertTrue(type(item).objects.filter(pk=item.pk).exists())

    def test_anonymous_user_cannot_write(self):
        response = self.client.post(reverse("category-list"), {"name": "Anonima"})
        self.assertIn(response.status_code, (401, 403))
