from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from products.models import Product


class ProductSmartSearchTests(APITestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
            password="password123",
        )
        token = RefreshToken.for_user(user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        Product.objects.create(
            product_name="Fast USB-C Charger",
            product_description="Compact wall adapter for phones and tablets.",
            category="Chargers",
            tags=["electronics", "fast-charging"],
        )
        Product.objects.create(
            product_name="USB-C Cable",
            product_description="Durable charging cable for phones.",
            category="Cables",
            tags=["electronics", "charger-accessory"],
        )
        Product.objects.create(
            product_name="Wireless Charging Pad",
            product_description="Fast charger for compatible phones.",
            category="Chargers",
            tags=["wireless", "desk"],
        )
        Product.objects.create(
            product_name="Laptop Sleeve",
            product_description="Protective sleeve for travel.",
            category="Accessories",
            tags=["office"],
        )

    def test_search_uses_and_logic_for_all_keywords(self):
        response = self.client.get(reverse("product-search"), {"q": "fast charger"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [result["product_name"] for result in response.data["results"]]
        self.assertEqual(names, ["Fast USB-C Charger", "Wireless Charging Pad"])
        self.assertNotIn("USB-C Cable", names)

    def test_search_ranks_name_matches_above_tag_and_description_matches(self):
        response = self.client.get(reverse("product-search"), {"q": "charger"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.data["results"]
        self.assertEqual(results[0]["product_name"], "Fast USB-C Charger")
        self.assertEqual(results[0]["relevance_score"], 10)
        self.assertGreater(results[0]["relevance_score"], results[1]["relevance_score"])

    def test_search_supports_minor_typos(self):
        response = self.client.get(reverse("product-search"), {"q": "chager"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [result["product_name"] for result in response.data["results"]]
        self.assertIn("Fast USB-C Charger", names)
        self.assertIn("Wireless Charging Pad", names)

    def test_search_returns_paginated_response(self):
        response = self.client.get(reverse("product-search"), {"q": "charger", "page": 1, "page_size": 2})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 3)
        self.assertIsNotNone(response.data["next"])
        self.assertIsNone(response.data["previous"])
        self.assertEqual(len(response.data["results"]), 2)

    def test_suggestions_return_top_five_lightweight_names(self):
        for index in range(6):
            Product.objects.create(
                product_name=f"Charger Dock {index}",
                product_description="Desktop charger dock.",
                category="Chargers",
                tags=["dock"],
            )

        response = self.client.get(reverse("product-suggestions"), {"q": "char"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 5)
        self.assertEqual(set(response.data[0].keys()), {"id", "name"})
