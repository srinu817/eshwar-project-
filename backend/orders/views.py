from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from django.utils import timezone
from accounts.permissions import IsAdminRole, IsCustomerRole
from .models import Order, StatusHistory
from .serializers import OrderSerializer
from .services import create_order, next_available_date

class CheckoutView(APIView):
    permission_classes = [IsAuthenticated, IsCustomerRole]
    def get(self, request): return Response({"next_available_date": next_available_date().isoformat(), "cutoff_timezone": "Asia/Kolkata"})
    def post(self, request):
        order = create_order(request.user, request.data)
        return Response(OrderSerializer(order).data, status=201)
class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    http_method_names = ["get", "patch", "head", "options"]
    def get_permissions(self): return [IsAdminRole()] if self.request.user.is_authenticated and self.request.user.role in ("ADMIN", "SUPERADMIN") else [IsAuthenticated(), IsCustomerRole()]
    def get_queryset(self):
        qs = Order.objects.prefetch_related("items", "history").select_related("user")
        if self.request.user.role == "CUSTOMER": qs = qs.filter(user=self.request.user)
        q = self.request.query_params.get("search")
        if q: qs = qs.filter(customer_name__icontains=q) | qs.filter(phone__icontains=q)
        status = self.request.query_params.get("status")
        if status: qs = qs.filter(status=status)
        start = self.request.query_params.get("from")
        end = self.request.query_params.get("to")
        if start: qs = qs.filter(scheduled_date__gte=start)
        if end: qs = qs.filter(scheduled_date__lte=end)
        return qs
    def update(self, request, *args, **kwargs): return self.partial_update(request, *args, **kwargs)
    def partial_update(self, request, *args, **kwargs):
        if request.user.role not in ("ADMIN", "SUPERADMIN"): raise PermissionDenied()
        order = self.get_object()
        if "payment_status" in request.data:
            if request.data["payment_status"] not in ("UNPAID", "PAID"): return Response({"detail": "Invalid payment status."}, status=400)
            order.payment_status = request.data["payment_status"]
            order.save(update_fields=["payment_status"])
            return Response(self.get_serializer(order).data)
        new = request.data.get("status")
        if new not in Order.Status.values: return Response({"detail": "Invalid order status."}, status=400)
        if order.status in ("DELIVERED", "CANCELLED"): return Response({"detail": "This order can no longer be changed."}, status=400)
        if new == "CANCELLED":
            from django.db import transaction
            with transaction.atomic():
                for item in order.items.select_related("product"):
                    item.product.stock_grams += item.quantity_grams; item.product.save(update_fields=["stock_grams"])
                    from inventory.models import StockMovement
                    StockMovement.objects.create(product=item.product, delta_grams=item.quantity_grams, reason=f"Order #{order.id} cancelled", created_by=request.user)
        order.status = new; order.save(update_fields=["status"]); StatusHistory.objects.create(order=order, status=new, note=request.data.get("note", ""), changed_by=request.user)
        return Response(self.get_serializer(order).data)
