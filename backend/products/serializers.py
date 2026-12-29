from rest_framework import serializers
from .models import Product
class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    price_rupees = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()
    class Meta: model = Product; fields = "__all__"
    def validate_price_per_kg(self, value):
        if value <= 0: raise serializers.ValidationError("Price per kilogram must be greater than zero.")
        return value
    def validate(self, attrs):
        minimum = attrs.get("min_order_grams", getattr(self.instance, "min_order_grams", 250))
        maximum = attrs.get("max_order_grams", getattr(self.instance, "max_order_grams", 5000))
        if minimum <= 0 or maximum < minimum: raise serializers.ValidationError("Maximum order quantity must be at least the positive minimum quantity.")
        return attrs
    def get_price_rupees(self, obj): return obj.price_per_kg / 100
    def get_image_url(self, obj):
        req = self.context.get("request")
        return req.build_absolute_uri(obj.image.url) if obj.image and req else (obj.image.url if obj.image else "")
