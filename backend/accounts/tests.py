import os
from io import StringIO
from unittest.mock import patch
from django.core.management import call_command
from django.core.management.base import CommandError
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
