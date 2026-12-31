from rest_framework.test import APITestCase
from categories.models import Category
from .models import Product


class ProductApiTests(APITestCase):
    def test_public_listing_returns_available_products_in_active_categories(self):
        active = Category.objects.create(name="Fresh", slug="fresh")
        inactive = Category.objects.create(name="Hidden", slug="hidden", active=False)
        visible = Product.objects.create(
            category=active,
            name="Mutton",
            slug="mutton",
            price_per_kg=90000,
            stock_grams=1000,
        )
        Product.objects.create(
            category=active,
            name="Unavailable",
            slug="unavailable",
            price_per_kg=90000,
            available=False,
        )
        Product.objects.create(
            category=inactive,
            name="Hidden cut",
            slug="hidden-cut",
            price_per_kg=90000,
        )

        response = self.client.get("/api/products/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["id"] for item in response.data["results"]], [visible.id])

