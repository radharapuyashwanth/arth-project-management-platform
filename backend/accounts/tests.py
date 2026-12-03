from rest_framework.test import APITestCase
from rest_framework import status

class AuthenticationTests(APITestCase):
    def test_register_and_login(self):
        response = self.client.post("/api/auth/register/", {"name": "Test User", "email": "test@example.com", "password": "StrongPass123!"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response = self.client.post("/api/auth/login/", {"email": "test@example.com", "password": "StrongPass123!"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_protected_endpoint_rejects_anonymous_user(self):
        response = self.client.get("/api/projects/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
