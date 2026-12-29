from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from accounts.permissions import IsAdminRole
from .models import Product
from .serializers import ProductSerializer
class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    def get_queryset(self):
        qs = Product.objects.select_related("category")
        if not (self.request.user.is_authenticated and self.request.user.role in ("ADMIN", "SUPERADMIN")): qs = qs.filter(available=True, category__active=True)
        query = self.request.query_params.get("search")
        return qs.filter(name__icontains=query) if query else qs
    def get_permissions(self): return [AllowAny()] if self.action in ("list", "retrieve") else [IsAdminRole()]
    def perform_destroy(self, instance):
        instance.available = False
        instance.save(update_fields=["available"])
