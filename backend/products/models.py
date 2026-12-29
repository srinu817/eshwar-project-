from django.db import models
from categories.models import Category
class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    name = models.CharField(max_length=140)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    price_per_kg = models.PositiveIntegerField(help_text="Price in paise per kg")
    stock_grams = models.PositiveIntegerField(default=0)
    low_stock_grams = models.PositiveIntegerField(default=1000)
    min_order_grams = models.PositiveIntegerField(default=250)
    max_order_grams = models.PositiveIntegerField(default=5000)
    image = models.ImageField(upload_to="products/", blank=True)
    available = models.BooleanField(default=True)
    featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.name
