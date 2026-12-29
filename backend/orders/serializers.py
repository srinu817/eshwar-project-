from rest_framework import serializers
from .models import Order, OrderItem, StatusHistory
class OrderItemSerializer(serializers.ModelSerializer):
    class Meta: model = OrderItem; fields = ("id", "product", "product_name", "quantity_grams", "price_per_kg_paise", "line_total_paise")
class StatusHistorySerializer(serializers.ModelSerializer):
    class Meta: model = StatusHistory; fields = ("status", "note", "created_at")
class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    history = StatusHistorySerializer(many=True, read_only=True)
    class Meta: model = Order; fields = "__all__"
