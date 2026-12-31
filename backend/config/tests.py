from django.test import TestCase


class HealthCheckTests(TestCase):
    def test_root_returns_api_health_status(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "message": "Eshwar Mutton Shop API is running",
                "status": "success",
            },
        )
