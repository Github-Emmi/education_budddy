# tests.py
from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status

User = get_user_model()

class AuthFlowTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.register_url = "/api/auth/register/"
        self.login_url = "/api/auth/login/"

    def test_register_user_success(self):
        payload = {
            "username": "testuser",
            "email": "test@example.com",
            "password": "testpass123",
            "password2": "testpass123",
            "education_level": "secondary"
        }
        response = self.client.post(self.register_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("user", response.data)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        # Confirm user exists in DB
        self.assertTrue(User.objects.filter(username="testuser").exists())

    def test_register_password_mismatch(self):
        payload = {
            "username": "baduser",
            "email": "bad@example.com",
            "password": "testpass123",
            "password2": "wrongpass",
            "education_level": "secondary"
        }
        response = self.client.post(self.register_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)  # handled by serializer
        self.assertIn("errors", response.data)
        self.assertIn("Passwords must match.", str(response.data))

    def test_login_success_with_username(self):
        # First, create a user
        user = User.objects.create_user(
            username="loginuser",
            email="login@example.com",
            password="testpass123",
            education_level="primary"
        )

        payload = {"username": "loginuser", "password": "testpass123"}
        response = self.client.post(self.login_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("user", response.data)
        self.assertEqual(response.data["user"]["username"], "loginuser")

    def test_login_fail_wrong_password(self):
        User.objects.create_user(
            username="wrongpassuser",
            email="wrong@example.com",
            password="correctpass",
            education_level="tertiary"
        )

        payload = {"username": "wrongpassuser", "password": "incorrect"}
        response = self.client.post(self.login_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("errors", response.data)
        self.assertIn("Unable to log in with provided credentials.", str(response.data))
