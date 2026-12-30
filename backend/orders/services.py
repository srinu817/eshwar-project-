from datetime import datetime, time, timedelta
from decimal import Decimal, InvalidOperation
from math import asin, cos, radians, sin, sqrt
from zoneinfo import ZoneInfo
from django.db import transaction
from django.db.models import F
from rest_framework.exceptions import ValidationError
from products.models import Product
from delivery.models import DeliveryConfig
from coupons.services import coupon_discount
from shop_settings.models import ShopSettings
from .models import Order, OrderItem, StatusHistory
from inventory.models import StockMovement

DELIVERY_RADIUS_KM = 10


def distance_km(latitude1, longitude1, latitude2, longitude2):
    lat1, lon1, lat2, lon2 = map(radians, map(float, (latitude1, longitude1, latitude2, longitude2)))
    lat_delta, lon_delta = lat2 - lat1, lon2 - lon1
    value = sin(lat_delta / 2) ** 2 + cos(lat1) * cos(lat2) * sin(lon_delta / 2) ** 2
    return 6371 * 2 * asin(sqrt(min(1.0, value)))

def next_available_date(now=None):
    now = now or datetime.now(ZoneInfo("Asia/Kolkata"))
    cfg = ShopSettings.objects.first()
    cutoff = cfg.cutoff_time if cfg else time(18, 0)
    day = now.date() if now.time() < cutoff else now.date() + timedelta(days=1)
    for _ in range(15):
        weekly = cfg.weekly_holidays if cfg else []
        special = cfg.special_holidays if cfg else []
        if day.weekday() not in weekly and day.isoformat() not in special: return day
        day += timedelta(days=1)
    return day

def next_working_date(day, cfg):
    weekly = cfg.weekly_holidays if cfg else []
    special = cfg.special_holidays if cfg else []
    for _ in range(15):
        if day.weekday() not in weekly and day.isoformat() not in special: return day
        day += timedelta(days=1)
    return day

@transaction.atomic
def create_order(user, data):
    cfg = ShopSettings.objects.first()
    if cfg and cfg.orders_paused: raise ValidationError("Online ordering is temporarily paused.")
    allowed_date = next_available_date()
    from datetime import date
    requested = data.get("scheduled_date")
    try: requested_date = date.fromisoformat(str(requested))
    except (TypeError, ValueError): raise ValidationError({"scheduled_date": "Choose a valid delivery date."})
    if requested_date < allowed_date: raise ValidationError({"scheduled_date": f"The next available date is {allowed_date.isoformat()}."})
    if next_working_date(requested_date, cfg) != requested_date: raise ValidationError({"scheduled_date": f"That date is a shop holiday. The next working day is {next_working_date(requested_date, cfg).isoformat()}."})
    fulfilment = data.get("fulfilment", "DELIVERY")
    if fulfilment not in ("DELIVERY", "PICKUP"): raise ValidationError({"fulfilment": "Choose delivery or pickup."})
    delivery_cfg = DeliveryConfig.objects.first()
    customer_name = str(data.get("customer_name", user.get_full_name() or user.username)).strip()
    phone = str(data.get("phone", user.phone)).strip()
    if not customer_name: raise ValidationError({"customer_name": "Enter the customer name."})
    if not phone or len("".join(ch for ch in phone if ch.isdigit())) < 10: raise ValidationError({"phone": "Enter a valid mobile number."})
    if fulfilment == "DELIVERY" and (not str(data.get("address", "")).strip() or not str(data.get("pincode", "")).strip()): raise ValidationError({"address": "A delivery address and pincode are required."})
    latitude = data.get("delivery_latitude")
    longitude = data.get("delivery_longitude")
    if (latitude is None) != (longitude is None): raise ValidationError({"location": "Select both map coordinates, or leave the map pin empty."})
    if latitude is not None:
        try: latitude, longitude = Decimal(str(latitude)), Decimal(str(longitude))
        except (InvalidOperation, TypeError, ValueError): raise ValidationError({"location": "The selected map location is invalid."})
        if not latitude.is_finite() or not longitude.is_finite() or not Decimal("-90") <= latitude <= Decimal("90") or not Decimal("-180") <= longitude <= Decimal("180"):
            raise ValidationError({"location": "The selected map location is outside valid coordinates."})
    if fulfilment == "DELIVERY":
        shop = ShopSettings.objects.first()
        if not shop or shop.latitude is None or shop.longitude is None:
            raise ValidationError({"location": "The shop delivery location has not been configured yet. Please contact the shop."})
        if latitude is None:
            raise ValidationError({"location": "Select your delivery pin on the map so we can confirm it is within 10 km."})
        if distance_km(shop.latitude, shop.longitude, latitude, longitude) > DELIVERY_RADIUS_KM:
            raise ValidationError({"location": "Delivery is available only within 10 km of the shop."})
    if fulfilment == "PICKUP" and delivery_cfg and not delivery_cfg.pickup_enabled: raise ValidationError("Pickup is currently unavailable.")
    if fulfilment == "DELIVERY" and delivery_cfg and delivery_cfg.pincodes and data.get("pincode") not in delivery_cfg.pincodes: raise ValidationError({"pincode": "Delivery is not available for this pincode."})
    items = data.get("items", [])
    if not items: raise ValidationError("Your cart is empty.")
    subtotal = 0; resolved = []
    for entry in items:
        try: product = Product.objects.select_for_update().get(pk=entry["product_id"], available=True)
        except (Product.DoesNotExist, KeyError): raise ValidationError("A selected product is unavailable.")
        try: grams = int(entry.get("quantity_grams", 0))
        except (ValueError, TypeError): raise ValidationError("Choose a valid product quantity.")
        if grams < product.min_order_grams or grams > product.max_order_grams or grams % 50: raise ValidationError(f"Choose a valid quantity for {product.name}.")
        if product.stock_grams < grams: raise ValidationError(f"Only {product.stock_grams}g of {product.name} is currently available.")
        line = (product.price_per_kg * grams + 500) // 1000
        subtotal += line; resolved.append((product, grams, line))
    minimum = delivery_cfg.minimum_order_paise if delivery_cfg else 0
    if subtotal < minimum: raise ValidationError({"items": f"Minimum order value is ₹{minimum / 100:.0f}."})
    coupon_code = str(data.get("coupon_code", "")).strip()
    discount = 0
    if coupon_code:
        coupon, discount = coupon_discount(coupon_code, subtotal)
        coupon_code = coupon.code
    fee = 0 if fulfilment == "PICKUP" else (delivery_cfg.delivery_charge_paise if delivery_cfg else 0)
    order = Order.objects.create(user=user, customer_name=customer_name, phone=phone, address=data.get("address", ""), pincode=data.get("pincode", ""), delivery_latitude=latitude, delivery_longitude=longitude, fulfilment=fulfilment, scheduled_date=requested, time_slot=data.get("time_slot", ""), payment_method="COD", subtotal_paise=subtotal, coupon_code=coupon_code, discount_paise=discount, delivery_paise=fee, total_paise=subtotal-discount+fee)
    for product, grams, line in resolved:
        changed = Product.objects.filter(pk=product.pk, stock_grams__gte=grams).update(stock_grams=F("stock_grams")-grams)
        if not changed: raise ValidationError(f"{product.name} no longer has enough stock. Please review your basket.")
        StockMovement.objects.create(product=product, delta_grams=-grams, reason=f"Order #{order.id}", created_by=user)
        OrderItem.objects.create(order=order, product=product, product_name=product.name, quantity_grams=grams, price_per_kg_paise=product.price_per_kg, line_total_paise=line)
    StatusHistory.objects.create(order=order, status=order.status, note="Order placed", changed_by=user)
    return order
