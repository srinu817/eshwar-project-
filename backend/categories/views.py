from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from accounts.permissions import IsAdminRole
from .models import Category
from .serializers import CategorySerializer
from rest_framework.exceptions import ValidationError
class CategoryViewSet(viewsets.ModelViewSet):
    serializer_class = CategorySerializer
    def get_queryset(self): return Category.objects.all() if self.request.user.is_authenticated and self.request.user.role in ("ADMIN", "SUPERADMIN") else Category.objects.filter(active=True)
    def get_permissions(self): return [AllowAny()] if self.action in ("list", "retrieve") else [IsAdminRole()]
    def perform_destroy(self, instance):
        if instance.products.exists(): raise ValidationError("This category still contains products. Move those products before deleting it.")
        instance.delete()
