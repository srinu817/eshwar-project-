from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from accounts.permissions import IsAdminRole
from products.models import Product
from .models import StockMovement

class InventoryView(APIView):
    permission_classes = [IsAdminRole]
    def get(self, request):
        products = Product.objects.select_related("category").all()
        return Response([{"product_id": p.id, "name": p.name, "category": p.category.name, "stock_grams": p.stock_grams, "low_stock_grams": p.low_stock_grams, "low": p.stock_grams <= p.low_stock_grams, "movements": list(p.movements.order_by("-created_at").values("delta_grams", "reason", "created_at")[:5])} for p in products])
    @transaction.atomic
    def post(self, request):
        try: product = Product.objects.select_for_update().get(pk=request.data.get("product_id"))
        except Product.DoesNotExist: raise ValidationError("Product not found.")
        delta = int(request.data.get("delta_grams", 0))
        if not delta: raise ValidationError("Enter a non-zero stock adjustment in grams.")
        if product.stock_grams + delta < 0: raise ValidationError("Stock cannot be reduced below zero.")
        product.stock_grams += delta; product.save(update_fields=["stock_grams"])
        StockMovement.objects.create(product=product, delta_grams=delta, reason=request.data.get("reason", "Manual adjustment"), created_by=request.user)
        return Response({"product_id": product.id, "stock_grams": product.stock_grams})
