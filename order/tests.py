from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from catalog.models import Category, Order, Product


class OrderAuthenticationTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model()
        cls.owner = users.objects.create_user(username="customer")
        cls.other = users.objects.create_user(username="other")
        cls.token = Token.objects.create(user=cls.owner)
        cls.own_order = Order.objects.create(owner=cls.owner)
        cls.other_order = Order.objects.create(owner=cls.other)
        cls.legacy_order = Order.objects.create()
        category = Category.objects.create(name="Tecnologia")
        cls.product = Product.objects.create(name="Django", price="39.90", category=category)
        for order in (cls.own_order, cls.other_order, cls.legacy_order):
            order.products.add(cls.product)

    def test_orders_reject_requests_without_token(self):
        response = self.client.get(reverse("order-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response["WWW-Authenticate"], "Token")

    def test_orders_require_token_even_with_session(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse("order-list"))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_list_contains_only_own_orders(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.get(reverse("order-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual([row["id"] for row in response.data["results"]], [self.own_order.pk])

    def test_detail_is_available_to_its_owner(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.get(reverse("order-detail", args=[self.own_order.pk]))
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_other_and_legacy_orders_are_hidden(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        for order in (self.other_order, self.legacy_order):
            with self.subTest(order=order.pk):
                response = self.client.get(reverse("order-detail", args=[order.pk]))
                self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_owner_supplied_by_client_does_not_override_authenticated_user(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.post(reverse("order-list"), {
            "products": [self.product.pk], "owner": self.other.pk,
        }, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.get(pk=response.data["id"]).owner_id, self.owner.pk)
