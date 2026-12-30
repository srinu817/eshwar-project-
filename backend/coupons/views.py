from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsAdminRole, IsCustomerRole
from .models import Coupon
from .serializers import CouponSerializer
from .services import coupon_discount


class CouponViewSet(viewsets.ModelViewSet):
    queryset = Coupon.objects.all().order_by("-id")
    serializer_class = CouponSerializer
    permission_classes = [IsAdminRole]


class CouponValidateView(APIView):
    permission_classes = [IsAuthenticated, IsCustomerRole]

    def post(self, request):
        try:
            subtotal = int(request.data.get("subtotal_paise"))
        except (TypeError, ValueError):
            raise ValidationError({"subtotal_paise": "A valid order subtotal is required."})
        if subtotal < 0:
            raise ValidationError({"subtotal_paise": "Subtotal cannot be negative."})
        coupon, discount = coupon_discount(request.data.get("code"), subtotal)
        return Response({
            "code": coupon.code,
            "discount_paise": discount,
            "discount_type": coupon.discount_type,
            "discount_value": coupon.discount_value,
        })
