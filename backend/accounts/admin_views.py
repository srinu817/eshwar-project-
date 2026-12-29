from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import NotFound
from .models import User
from .permissions import IsAdminRole
from orders.models import Order
class CustomerAdminView(APIView):
    permission_classes = [IsAdminRole]
    def get(self, request):
        qs = User.objects.filter(role="CUSTOMER").order_by("-date_joined")
        q = request.query_params.get("search")
        if q: qs = qs.filter(username__icontains=q) | qs.filter(email__icontains=q) | qs.filter(phone__icontains=q)
        return Response([{"id": u.id, "username": u.username, "name": u.get_full_name(), "email": u.email, "phone": u.phone, "active": u.is_active, "joined": u.date_joined, "order_count": Order.objects.filter(user=u).count()} for u in qs[:300]])
    def patch(self, request):
        try: user = User.objects.get(pk=request.data.get("id"), role="CUSTOMER")
        except User.DoesNotExist: raise NotFound("Customer not found.")
        user.is_active = bool(request.data.get("active")); user.save(update_fields=["is_active"])
        return Response({"id": user.id, "active": user.is_active})
