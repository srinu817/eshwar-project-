from rest_framework.test import APITestCase
from .models import DeliveryConfig


class DeliveryConfigApiTests(APITestCase):
    def test_public_endpoint_returns_defaults_without_a_config_row(self):
        response = self.client.get("/api/delivery-config/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["delivery_charge_paise"], 4900)
        self.assertTrue(response.data["pickup_enabled"])

    def test_public_endpoint_returns_saved_configuration(self):
        DeliveryConfig.objects.create(delivery_charge_paise=2500, pickup_enabled=False)

        response = self.client.get("/api/delivery-config/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["delivery_charge_paise"], 2500)
        self.assertFalse(response.data["pickup_enabled"])
