from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import AccessToken


class AuthenticationTests(APITestCase):
    def test_register_returns_jwt_token(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "john",
                "email": "john@example.com",
                "password": "password123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["username"], "john")
        self.assertIn("token", response.data)

    def test_login_rejects_invalid_credentials(self):
        get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
            password="password123",
        )

        response = self.client.post(
            reverse("login"),
            {"username": "john", "password": "wrong-password"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data["error"], "Invalid credentials.")

    def test_login_returns_jwt_token(self):
        user = get_user_model().objects.create_user(
            username="john",
            email="john@example.com",
            password="password123",
        )

        response = self.client.post(
            reverse("login"),
            {"username": "john", "password": "password123"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["user"]["id"], user.id)
        self.assertIn("token", response.data)

        token = AccessToken(response.data["token"])
        self.assertEqual(str(token["user_id"]), str(user.id))

    def test_jwt_protected_endpoint_requires_valid_token(self):
        unauthenticated_response = self.client.post(
            reverse("product-create"),
            {
                "product_name": "Pixel 8",
                "product_description": "Flagship smartphone.",
                "category": "Smartphones",
                "tags": ["mobile"],
            },
            format="json",
        )

        self.assertEqual(unauthenticated_response.status_code, status.HTTP_401_UNAUTHORIZED)

        user = get_user_model().objects.create_user(
            username="jane",
            email="jane@example.com",
            password="password123",
        )
        token = AccessToken.for_user(user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

        authenticated_response = self.client.post(
            reverse("product-create"),
            {
                "product_name": "Pixel 8",
                "product_description": "Flagship smartphone.",
                "category": "Smartphones",
                "tags": ["mobile"],
            },
            format="json",
        )

        self.assertEqual(authenticated_response.status_code, status.HTTP_201_CREATED)
