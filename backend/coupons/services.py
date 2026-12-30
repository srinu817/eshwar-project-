from rest_framework.exceptions import ValidationError
from .models import Coupon


def coupon_discount(code, subtotal_paise):
    normalized_code = str(code or "").strip().upper()
    coupon = Coupon.objects.filter(code__iexact=normalized_code, active=True).first()
    if not coupon:
        raise ValidationError({"coupon_code": "This coupon code is invalid or inactive."})
    if subtotal_paise < coupon.minimum_order_paise:
        raise ValidationError({"coupon_code": f"This coupon requires a minimum order of ₹{coupon.minimum_order_paise / 100:.0f}."})
    if coupon.discount_type == Coupon.DiscountType.PERCENT:
        discount = (subtotal_paise * coupon.discount_value + 50) // 100
    else:
        discount = min(coupon.discount_value, subtotal_paise)
    return coupon, discount
