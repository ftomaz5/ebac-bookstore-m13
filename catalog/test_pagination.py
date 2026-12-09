from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Category, Product


class BookstorePaginationTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        category = Category.objects.create(name="Tecnologia")
        Product.objects.bulk_create(
            [
                Product(name=f"Livro {index:02d}", price="20.00", category=category)
                for index in range(13)
            ]
        )

    def test_default_first_page_and_page_links(self):
        url = reverse("product-list")
        first = self.client.get(url)
        self.assertEqual(first.status_code, 200)
        page = first.json()
        self.assertEqual(page["count"], 13)
        self.assertIsNone(page["previous"])
        self.assertIn("page=2", page["next"])
        self.assertEqual([item["name"] for item in page["results"]], [
            "Livro 00", "Livro 01", "Livro 02", "Livro 03", "Livro 04",
        ])

        second = self.client.get(page["next"])
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.json()["results"][0]["name"], "Livro 05")
        self.assertIsNotNone(second.json()["previous"])

    def test_custom_page_size_and_maximum(self):
        url = reverse("product-list")
        for requested in (10, 100):
            with self.subTest(page_size=requested):
                response = self.client.get(url, {"page_size": requested})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(len(response.json()["results"]), 10)
        last = self.client.get(url, {"page": 2, "page_size": 10})
        self.assertEqual(last.status_code, 200)
        self.assertEqual(len(last.json()["results"]), 3)
        self.assertIsNone(last.json()["next"])

    def test_out_of_range_page_returns_not_found(self):
        response = self.client.get(reverse("product-list"), {"page": 99})
        self.assertEqual(response.status_code, 404)
