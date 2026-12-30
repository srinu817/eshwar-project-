from django.db import models
class ShopSettings(models.Model):
    name = models.CharField(max_length=120, default="Suresh Mutton Shop")
    address = models.CharField(max_length=250, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    cutoff_time = models.TimeField(default="18:00")
    opening_time = models.TimeField(default="08:00")
    closing_time = models.TimeField(default="21:00")
    weekly_holidays = models.JSONField(default=list, blank=True)
    special_holidays = models.JSONField(default=list, blank=True)
    orders_paused = models.BooleanField(default=False)
    logo = models.ImageField(upload_to="shop/", blank=True)
