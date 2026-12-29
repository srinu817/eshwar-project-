from rest_framework.test import APITestCase
from .models import User

class AuthenticationRoleTests(APITestCase):
    def test_public_registration_always_creates_customer(self):
        response = self.client.post("/api/auth/register/", {"username": "newbuyer", "email": "buyer@example.test", "password": "a-long-safe-pass-472!", "role": "SUPERADMIN"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(User.objects.get(username="newbuyer").role, User.Role.CUSTOMER)

    def test_customer_cannot_use_admin_login_audience(self):
        User.objects.create_user(username="buyer", password="a-long-safe-pass-472!", role=User.Role.CUSTOMER)
        response = self.client.post("/api/auth/login/", {"username": "buyer", "password": "a-long-safe-pass-472!", "audience": "admin"}, format="json")
        self.assertEqual(response.status_code, 401)
