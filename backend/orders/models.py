from django.db import models
from django.conf import settings
from products.models import Product

class Order(models.Model):
    class Status(models.TextChoices):
        PENDING="PENDING", "Pending"; CONFIRMED="CONFIRMED", "Confirmed"; PREPARING="PREPARING", "Preparing"; READY="READY_FOR_PICKUP", "Ready for pickup"; OUT="OUT_FOR_DELIVERY", "Out for delivery"; DELIVERED="DELIVERED", "Delivered"; CANCELLED="CANCELLED", "Cancelled"
    class Fulfilment(models.TextChoices): DELIVERY="DELIVERY", "Delivery"; PICKUP="PICKUP", "Pickup"
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders")
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.PENDING)
    customer_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    pincode = models.CharField(max_length=10, blank=True)
    delivery_latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    delivery_longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    fulfilment = models.CharField(max_length=10, choices=Fulfilment.choices)
    scheduled_date = models.DateField()
    time_slot = models.CharField(max_length=80, blank=True)
    payment_method = models.CharField(max_length=20, default="COD")
    payment_status = models.CharField(max_length=20, default="UNPAID")
    subtotal_paise = models.PositiveIntegerField()
    coupon_code = models.CharField(max_length=40, blank=True)
    discount_paise = models.PositiveIntegerField(default=0)
    delivery_paise = models.PositiveIntegerField(default=0)
    total_paise = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ["-created_at"]
class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    product_name = models.CharField(max_length=140)
    quantity_grams = models.PositiveIntegerField()
    price_per_kg_paise = models.PositiveIntegerField()
    line_total_paise = models.PositiveIntegerField()
class StatusHistory(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="history")
    status = models.CharField(max_length=24)
    note = models.CharField(max_length=250, blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
