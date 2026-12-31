import os
from io import StringIO
from unittest.mock import patch
from django.core.management import call_command
from django.core.management.base import CommandError
from rest_framework.test import APITestCase
from .models import User

class AuthenticationRoleTests(APITestCase):
    def test_public_registration_always_creates_customer(self):
        password = "a-long-safe-pass-472!"
        response = self.client.post("/api/auth/register/", {"username": "newbuyer", "email": "buyer@example.test", "password": password, "role": "SUPERADMIN"}, format="json")
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="newbuyer")
        self.assertEqual(user.role, User.Role.CUSTOMER)
        self.assertTrue(user.check_password(password))

    def test_registration_rejects_invalid_email_and_weak_password(self):
        response = self.client.post(
            "/api/auth/register/",
            {"username": "newbuyer", "email": "not-an-email", "password": "weak"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.data)
        self.assertIn("password", response.data)
        self.assertFalse(User.objects.filter(username="newbuyer").exists())

    def test_customer_cannot_use_admin_login_audience(self):
        User.objects.create_user(username="buyer", password="a-long-safe-pass-472!", role=User.Role.CUSTOMER)
        response = self.client.post("/api/auth/login/", {"username": "buyer", "password": "a-long-safe-pass-472!", "audience": "admin"}, format="json")
        self.assertEqual(response.status_code, 401)

    def test_registration_rejects_case_insensitive_duplicate_username(self):
        User.objects.create_user(username="existingbuyer", password="a-long-safe-pass-472!")
        response = self.client.post(
            "/api/auth/register/",
            {"username": "ExistingBuyer", "email": "new@example.test", "password": "a-long-safe-pass-472!"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("username", response.data)

    def test_registration_rejects_case_insensitive_duplicate_email(self):
        User.objects.create_user(
            username="existingbuyer",
            email="buyer@example.test",
            password="a-long-safe-pass-472!",
        )
        response = self.client.post(
            "/api/auth/register/",
            {"username": "newbuyer", "email": "BUYER@example.test", "password": "a-long-safe-pass-472!"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.data)

    def test_customer_login_returns_jwt_and_current_user(self):
        user = User.objects.create_user(
            username="jwtbuyer",
            password="a-long-safe-pass-472!",
            role=User.Role.CUSTOMER,
        )
        response = self.client.post(
            "/api/auth/login/",
            {"username": "jwtbuyer", "password": "a-long-safe-pass-472!"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["id"], user.id)
        self.assertTrue(response.data["access"])
        self.assertTrue(response.data["refresh"])

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {response.data['access']}")
        current = self.client.get("/api/auth/me/")
        self.assertEqual(current.status_code, 200)
        self.assertEqual(current.data["username"], "jwtbuyer")

    def test_admin_login_returns_jwt_for_admin_audience(self):
        User.objects.create_superuser(
            username="shopadmin",
            email="admin@example.test",
            password="a-long-safe-pass-472!",
            role=User.Role.SUPERADMIN,
        )
        response = self.client.post(
            "/api/auth/login/",
            {"username": "shopadmin", "password": "a-long-safe-pass-472!", "audience": "admin"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["user"]["role"], User.Role.SUPERADMIN)
        self.assertTrue(response.data["access"])
        self.assertTrue(response.data["refresh"])

    def test_current_user_requires_authentication(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

    def test_production_frontend_origin_passes_cors_preflight(self):
        response = self.client.options(
            "/api/auth/register/",
            HTTP_ORIGIN="https://frontend-5hw2.onrender.com",
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="content-type",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response["Access-Control-Allow-Origin"],
            "https://frontend-5hw2.onrender.com",
        )

    def test_initial_admin_command_is_idempotent_without_replacing_password(self):
        credentials = {
            "DJANGO_SUPERUSER_USERNAME": "productionadmin",
            "DJANGO_SUPERUSER_EMAIL": "admin@example.test",
            "DJANGO_SUPERUSER_PASSWORD": "a-long-safe-pass-472!",
        }
        with patch.dict(os.environ, credentials):
            output = StringIO()
            call_command("create_initial_admin", stdout=output)
            user = User.objects.get(username="productionadmin")
            self.assertTrue(user.is_staff)
            self.assertTrue(user.is_superuser)
            self.assertEqual(user.role, User.Role.SUPERADMIN)
            self.assertTrue(user.check_password(credentials["DJANGO_SUPERUSER_PASSWORD"]))
            self.assertNotIn(credentials["DJANGO_SUPERUSER_PASSWORD"], output.getvalue())

            os.environ["DJANGO_SUPERUSER_PASSWORD"] = "a-different-long-pass-821!"
            call_command("create_initial_admin", stdout=StringIO())
            user.refresh_from_db()
            self.assertEqual(User.objects.filter(username="productionadmin").count(), 1)
            self.assertTrue(user.check_password(credentials["DJANGO_SUPERUSER_PASSWORD"]))

    def test_initial_admin_command_does_not_promote_existing_customer(self):
        user = User.objects.create_user(username="existingbuyer", password="a-long-safe-pass-472!")
        with patch.dict(os.environ, {"DJANGO_SUPERUSER_USERNAME": user.username}):
            with self.assertRaises(CommandError):
                call_command("create_initial_admin", stdout=StringIO())
        user.refresh_from_db()
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
