from rest_framework import serializers
from .models import Coupon


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = ("id", "code", "discount_type", "discount_value", "minimum_order_paise", "active")

    def validate_code(self, value):
        code = value.strip().upper()
        duplicates = Coupon.objects.filter(code__iexact=code)
        if self.instance:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise serializers.ValidationError("A coupon with this code already exists.")
        return code

    def validate(self, attrs):
        discount_type = attrs.get("discount_type", getattr(self.instance, "discount_type", None))
        value = attrs.get("discount_value", getattr(self.instance, "discount_value", None))
        if discount_type == Coupon.DiscountType.PERCENT and not 1 <= value <= 100:
            raise serializers.ValidationError({"discount_value": "Percentage must be between 1 and 100."})
        if discount_type == Coupon.DiscountType.FIXED and value < 1:
            raise serializers.ValidationError({"discount_value": "Fixed discount must be greater than zero."})
        return attrs
