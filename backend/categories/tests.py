from rest_framework.test import APITestCase
from .models import Category


class CategoryApiTests(APITestCase):
    def test_public_listing_returns_only_active_categories(self):
        active = Category.objects.create(name="Fresh", slug="fresh")
        Category.objects.create(name="Hidden", slug="hidden", active=False)

        response = self.client.get("/api/categories/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["id"] for item in response.data["results"]], [active.id])

