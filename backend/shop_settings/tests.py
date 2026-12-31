from rest_framework.test import APITestCase
from .models import ShopSettings


class ShopSettingsApiTests(APITestCase):
    def test_public_endpoint_returns_defaults_without_a_settings_row(self):
        response = self.client.get("/api/shop-settings/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Suresh Mutton Shop")
        self.assertIsNone(response.data["latitude"])

    def test_public_endpoint_returns_saved_settings(self):
        ShopSettings.objects.create(name="Test Shop", address="Market Road", phone="9876543210")

        response = self.client.get("/api/shop-settings/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Test Shop")
        self.assertEqual(response.data["address"], "Market Road")

