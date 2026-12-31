from django.http import JsonResponse
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView
from accounts.views import CustomerRegisterView, LoginView, MeView, AddressViewSet
from rest_framework.routers import DefaultRouter
from categories.views import CategoryViewSet
from products.views import ProductViewSet
from orders.views import OrderViewSet, CheckoutView
from shop_settings.views import SettingsView
from delivery.views import DeliveryConfigView
from reports.views import DashboardView, ReportView
from inventory.views import InventoryView
from accounts.admin_views import CustomerAdminView
from coupons.views import CouponViewSet, CouponValidateView


def health_check(request):
    return JsonResponse({
        "message": "Eshwar Mutton Shop API is running",
        "status": "success",
    })


router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("products", ProductViewSet, basename="product")
router.register("orders", OrderViewSet, basename="order")
router.register("addresses", AddressViewSet, basename="address")
router.register("coupons", CouponViewSet, basename="coupon")
urlpatterns = [path("", health_check, name="health-check"), path("admin/", admin.site.urls), path("api/auth/register/", CustomerRegisterView.as_view()), path("api/auth/login/", LoginView.as_view()), path("api/auth/me/", MeView.as_view()), path("api/auth/token/refresh/", TokenRefreshView.as_view()), path("api/checkout/", CheckoutView.as_view()), path("api/coupons/validate/", CouponValidateView.as_view()), path("api/shop-settings/", SettingsView.as_view()), path("api/delivery-config/", DeliveryConfigView.as_view()), path("api/dashboard/", DashboardView.as_view()), path("api/reports/", ReportView.as_view()), path("api/inventory/", InventoryView.as_view()), path("api/customers/", CustomerAdminView.as_view()), path("api/", include(router.urls))] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
