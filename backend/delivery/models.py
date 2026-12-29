from django.db import models
class DeliveryConfig(models.Model):
    delivery_charge_paise = models.PositiveIntegerField(default=4900)
    minimum_order_paise = models.PositiveIntegerField(default=50000)
    pickup_enabled = models.BooleanField(default=True)
    pincodes = models.JSONField(default=list, blank=True)
    slots = models.JSONField(default=list, blank=True)
