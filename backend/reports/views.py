from datetime import timedelta
from django.utils import timezone
from django.db.models import Sum, Count
from rest_framework.views import APIView
from rest_framework.response import Response
from django.http import HttpResponse
from accounts.permissions import IsAdminRole
from orders.models import Order, OrderItem
from products.models import Product
class DashboardView(APIView):
    permission_classes = [IsAdminRole]
    def get(self, request):
        today = timezone.localdate(); orders = Order.objects.exclude(status="CANCELLED")
        paid = orders.filter(payment_status="PAID")
        last7 = paid.filter(created_at__date__gte=today-timedelta(days=6))
        daily = []
        for n in range(6, -1, -1):
            d = today-timedelta(days=n); day = paid.filter(created_at__date=d)
            daily.append({"date": d.strftime("%a"), "sales": (day.aggregate(v=Sum("total_paise"))["v"] or 0)/100})
        best = OrderItem.objects.exclude(order__status="CANCELLED").values("product_name").annotate(grams=Sum("quantity_grams")).order_by("-grams")[:5]
        return Response({"total_orders": orders.count(), "today_orders": orders.filter(created_at__date=today).count(), "pending_orders": orders.filter(status="PENDING").count(), "confirmed_orders": orders.filter(status="CONFIRMED").count(), "completed_orders": orders.filter(status="DELIVERED").count(), "revenue_rupees": (paid.aggregate(v=Sum("total_paise"))["v"] or 0)/100, "low_stock": Product.objects.filter(stock_grams__lte=__import__("django.db.models", fromlist=["F"]).F("low_stock_grams")).count(), "daily_sales": daily, "weekly_sales_rupees": (last7.aggregate(v=Sum("total_paise"))["v"] or 0)/100, "monthly_sales_rupees": (paid.filter(created_at__month=today.month, created_at__year=today.year).aggregate(v=Sum("total_paise"))["v"] or 0)/100, "best_sellers": list(best)})
class ReportView(APIView):
    permission_classes = [IsAdminRole]
    def get(self, request):
        base = Order.objects.exclude(status="CANCELLED")
        rows = Order.objects.values("status").annotate(count=Count("id"), total=Sum("total_paise")).order_by("status")
        products = OrderItem.objects.exclude(order__status="CANCELLED").values("product_name").annotate(orders=Count("order", distinct=True), grams=Sum("quantity_grams"), total=Sum("line_total_paise")).order_by("-grams")
        customers = base.values("customer_name", "phone").annotate(orders=Count("id"), total=Sum("total_paise")).order_by("-orders")[:100]
        payments = base.values("payment_method", "payment_status").annotate(orders=Count("id"), total=Sum("total_paise")).order_by("payment_method", "payment_status")
        fulfilment = base.values("fulfilment").annotate(orders=Count("id"), total=Sum("total_paise")).order_by("fulfilment")
        fmt = request.query_params.get("format")
        if fmt == "xlsx":
            from openpyxl import Workbook
            book = Workbook(); sheet = book.active; sheet.title = "Suresh orders"
            sheet.append(["Status", "Orders", "Total (INR)"])
            for row in rows: sheet.append([row["status"], row["count"], (row["total"] or 0) / 100])
            prod = book.create_sheet("Product sales"); prod.append(["Product", "Orders", "Quantity (g)", "Sales (INR)"])
            for row in products: prod.append([row["product_name"], row["orders"], row["grams"] or 0, (row["total"] or 0) / 100])
            cust = book.create_sheet("Customer orders"); cust.append(["Customer", "Phone", "Orders", "Order value (INR)"])
            for row in customers: cust.append([row["customer_name"], row["phone"], row["orders"], (row["total"] or 0) / 100])
            pay = book.create_sheet("Payment report"); pay.append(["Method", "Status", "Orders", "Order value (INR)"])
            for row in payments: pay.append([row["payment_method"], row["payment_status"], row["orders"], (row["total"] or 0) / 100])
            ful = book.create_sheet("Delivery and pickup"); ful.append(["Fulfilment", "Orders", "Order value (INR)"])
            for row in fulfilment: ful.append([row["fulfilment"], row["orders"], (row["total"] or 0) / 100])
            out = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"); out["Content-Disposition"] = 'attachment; filename="eshwar-orders.xlsx"'; book.save(out); return out
        if fmt == "pdf":
            from reportlab.pdfgen import canvas
            out = HttpResponse(content_type="application/pdf"); out["Content-Disposition"] = 'attachment; filename="eshwar-orders.pdf"'
            pdf = canvas.Canvas(out); pdf.setTitle("Suresh order report"); pdf.drawString(50, 790, "Suresh · Order status report"); y = 750
            for row in rows: pdf.drawString(50, y, f'{row["status"]}: {row["count"]} orders · INR {(row["total"] or 0) / 100:.2f}'); y -= 24
            pdf.save(); return out
        return Response({"orders_by_status": list(rows), "product_sales": list(products), "customer_orders": list(customers), "payments": list(payments), "fulfilment": list(fulfilment)})
