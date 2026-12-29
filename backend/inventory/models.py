from django.db import models
from django.conf import settings
from products.models import Product
class StockMovement(models.Model):
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="movements")
    delta_grams = models.IntegerField()
    reason = models.CharField(max_length=180)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
