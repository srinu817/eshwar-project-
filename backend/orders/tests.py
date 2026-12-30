from datetime import datetime, time
from zoneinfo import ZoneInfo
from django.test import TestCase
from accounts.models import User
from categories.models import Category
from delivery.models import DeliveryConfig
from products.models import Product
from shop_settings.models import ShopSettings
from .services import create_order, next_available_date

class CutoffAndCheckoutTests(TestCase):
    def test_cutoff_and_weekly_holiday_skip(self):
        ShopSettings.objects.create(cutoff_time=time(18, 0), weekly_holidays=[0])
        before = datetime(2026, 12, 29, 17, 59, tzinfo=ZoneInfo("Asia/Kolkata"))
        after = datetime(2026, 12, 29, 18, 0, tzinfo=ZoneInfo("Asia/Kolkata"))
        self.assertEqual(next_available_date(before).isoformat(), "2026-12-29")
        self.assertEqual(next_available_date(after).isoformat(), "2026-12-30")
        monday = datetime(2026, 12, 27, 18, 1, tzinfo=ZoneInfo("Asia/Kolkata"))
        self.assertEqual(next_available_date(monday).isoformat(), "2026-12-29")

    def test_checkout_recalculates_money_and_decrements_grams(self):
        user = User.objects.create_user(username="buyer", password="a-long-safe-pass-472!", role=User.Role.CUSTOMER)
        category = Category.objects.create(name="Fresh Mutton", slug="fresh-mutton")
        product = Product.objects.create(category=category, name="Shoulder", slug="shoulder", price_per_kg=90000, stock_grams=1500)
        DeliveryConfig.objects.create(delivery_charge_paise=4900, minimum_order_paise=0)
        ShopSettings.objects.create(latitude=17.385, longitude=78.4867)
        date = next_available_date().isoformat()
        order = create_order(user, {"customer_name": "Buyer", "phone": "9876543210", "fulfilment": "DELIVERY", "address": "12 Market Road", "scheduled_date": date, "pincode": "500001", "delivery_latitude": 17.385, "delivery_longitude": 78.4867, "items": [{"product_id": product.id, "quantity_grams": 500}]})
        product.refresh_from_db()
        self.assertEqual(product.stock_grams, 1000)
        self.assertEqual(order.subtotal_paise, 45000)
        self.assertEqual(order.total_paise, 49900)
        self.assertEqual(order.items.get().price_per_kg_paise, 90000)
        self.assertAlmostEqual(float(order.delivery_latitude), 17.385, places=6)
        self.assertAlmostEqual(float(order.delivery_longitude), 78.4867, places=6)

    def test_delivery_is_restricted_to_ten_km_and_requires_a_pin(self):
        user = User.objects.create_user(username="nearby", password="a-long-safe-pass-472!", role=User.Role.CUSTOMER)
        category = Category.objects.create(name="Ribs", slug="ribs")
        product = Product.objects.create(category=category, name="Ribs", slug="ribs-cut", price_per_kg=90000, stock_grams=1000)
        ShopSettings.objects.create(latitude=17.385, longitude=78.4867)
        base = {"phone": "9876543210", "address": "Market Road", "pincode": "500001", "fulfilment": "DELIVERY", "scheduled_date": next_available_date().isoformat(), "items": [{"product_id": product.id, "quantity_grams": 500}]}
        with self.assertRaisesMessage(Exception, "Select your delivery pin"):
            create_order(user, base)
        with self.assertRaisesMessage(Exception, "only within 10 km"):
            create_order(user, {**base, "delivery_latitude": 17.50, "delivery_longitude": 78.4867})

    def test_coupon_discount_is_recalculated_on_order(self):
        from coupons.models import Coupon
        user = User.objects.create_user(username="couponbuyer", password="a-long-safe-pass-472!", role=User.Role.CUSTOMER)
        category = Category.objects.create(name="Leg", slug="leg")
        product = Product.objects.create(category=category, name="Leg", slug="leg-cut", price_per_kg=90000, stock_grams=1000)
        Coupon.objects.create(code="SAVE10", discount_type="PERCENT", discount_value=10, minimum_order_paise=0)
        order = create_order(user, {"phone": "9876543210", "fulfilment": "PICKUP", "scheduled_date": next_available_date().isoformat(), "coupon_code": "save10", "items": [{"product_id": product.id, "quantity_grams": 500}]})
        self.assertEqual(order.coupon_code, "SAVE10")
        self.assertEqual(order.subtotal_paise, 45000)
        self.assertEqual(order.discount_paise, 4500)
        self.assertEqual(order.total_paise, 40500)

    def test_customer_order_cannot_exceed_stock(self):
        user = User.objects.create_user(username="buyer2", password="a-long-safe-pass-472!", role=User.Role.CUSTOMER)
        category = Category.objects.create(name="Boneless", slug="boneless")
        product = Product.objects.create(category=category, name="Boneless", slug="boneless-cut", price_per_kg=90000, stock_grams=300)
        with self.assertRaisesMessage(Exception, "Only 300g"):
            create_order(user, {"phone": "9876543210", "fulfilment": "PICKUP", "scheduled_date": next_available_date().isoformat(), "items": [{"product_id": product.id, "quantity_grams": 500}]})
