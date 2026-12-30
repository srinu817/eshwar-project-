from decimal import Decimal, InvalidOperation
from rest_framework.exceptions import ValidationError
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from accounts.permissions import IsAdminRole
from .models import ShopSettings
class SettingsView(APIView):
    def get_permissions(self): return [AllowAny()] if self.request.method == "GET" else [IsAdminRole()]
    def get(self, request):
        s = ShopSettings.objects.first()
        if not s: return Response({"name": "Suresh Mutton Shop", "latitude": None, "longitude": None, "cutoff_time": "18:00:00", "weekly_holidays": [], "special_holidays": [], "orders_paused": False})
        return Response({"id": s.id, "name": s.name, "address": s.address, "phone": s.phone, "latitude": s.latitude, "longitude": s.longitude, "cutoff_time": s.cutoff_time, "opening_time": s.opening_time, "closing_time": s.closing_time, "weekly_holidays": s.weekly_holidays, "special_holidays": s.special_holidays, "orders_paused": s.orders_paused})
    def patch(self, request):
        s = ShopSettings.objects.first() or ShopSettings()
        latitude = request.data.get("latitude", s.latitude)
        longitude = request.data.get("longitude", s.longitude)
        if (latitude in (None, "")) != (longitude in (None, "")):
            raise ValidationError({"location": "Set both shop coordinates or clear both."})
        if latitude not in (None, ""):
            try:
                latitude, longitude = Decimal(str(latitude)), Decimal(str(longitude))
            except (InvalidOperation, TypeError, ValueError):
                raise ValidationError({"location": "Shop coordinates must be valid numbers."})
            if not latitude.is_finite() or not longitude.is_finite() or not Decimal("-90") <= latitude <= Decimal("90") or not Decimal("-180") <= longitude <= Decimal("180"):
                raise ValidationError({"location": "Shop coordinates are outside valid latitude or longitude ranges."})
        for field in ("name", "address", "phone", "latitude", "longitude", "cutoff_time", "opening_time", "closing_time", "weekly_holidays", "special_holidays", "orders_paused"):
            if field in request.data:
                setattr(s, field, None if field in ("latitude", "longitude") and request.data[field] == "" else request.data[field])
        s.save(); return self.get(request)
