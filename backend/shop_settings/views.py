from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from accounts.permissions import IsAdminRole
from .models import ShopSettings
class SettingsView(APIView):
    def get_permissions(self): return [AllowAny()] if self.request.method == "GET" else [IsAdminRole()]
    def get(self, request):
        s = ShopSettings.objects.first()
        if not s: return Response({"name": "Suresh Mutton Shop", "cutoff_time": "18:00:00", "weekly_holidays": [], "special_holidays": [], "orders_paused": False})
        return Response({"id": s.id, "name": s.name, "address": s.address, "phone": s.phone, "cutoff_time": s.cutoff_time, "opening_time": s.opening_time, "closing_time": s.closing_time, "weekly_holidays": s.weekly_holidays, "special_holidays": s.special_holidays, "orders_paused": s.orders_paused})
    def patch(self, request):
        s = ShopSettings.objects.first() or ShopSettings()
        for field in ("name", "address", "phone", "cutoff_time", "opening_time", "closing_time", "weekly_holidays", "special_holidays", "orders_paused"):
            if field in request.data: setattr(s, field, request.data[field])
        s.save(); return self.get(request)
