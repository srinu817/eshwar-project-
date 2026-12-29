from rest_framework.views import APIView
from rest_framework.response import Response
from accounts.permissions import IsAdminRole
from .models import DeliveryConfig
class DeliveryConfigView(APIView):
    def get_permissions(self): return [IsAdminRole()] if self.request.method == "PATCH" else []
    def get(self, request):
        c = DeliveryConfig.objects.first()
        return Response({"delivery_charge_paise": c.delivery_charge_paise if c else 4900, "minimum_order_paise": c.minimum_order_paise if c else 50000, "pickup_enabled": c.pickup_enabled if c else True, "pincodes": c.pincodes if c else [], "slots": c.slots if c else ["09:00–11:00", "12:00–14:00", "17:00–19:00"]})
    def patch(self, request):
        c = DeliveryConfig.objects.first() or DeliveryConfig()
        for field in ("delivery_charge_paise", "minimum_order_paise", "pickup_enabled", "pincodes", "slots"):
            if field in request.data: setattr(c, field, request.data[field])
        c.save(); return self.get(request)
