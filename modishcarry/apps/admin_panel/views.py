"""modishcarry/apps/admin_panel/views.py"""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
from modishcarry.apps.products.models import Product, Category, Stock
from modishcarry.apps.orders.models import Order
from modishcarry.apps.authentication.models import User


@staff_member_required
def dashboard(request):
    now    = timezone.now()
    month_ago = now - timedelta(days=30)

    total_revenue = Order.objects.filter(status="CONFIRMED").aggregate(s=Sum("total"))["s"] or 0
    month_revenue = Order.objects.filter(status="CONFIRMED", created_at__gte=month_ago).aggregate(s=Sum("total"))["s"] or 0
    order_count   = Order.objects.count()
    user_count    = User.objects.count()
    product_count = Product.objects.filter(is_active=True).count()
    recent_orders = Order.objects.prefetch_related("items").order_by("-created_at")[:10]
    top_products  = (
        Product.objects.filter(is_active=True)
        .annotate(sold=Count("orderitem"))
        .order_by("-sold")[:5]
    )

    return render(request, "admin/dashboard.html", {
        "total_revenue": total_revenue,
        "month_revenue": month_revenue,
        "order_count":   order_count,
        "user_count":    user_count,
        "product_count": product_count,
        "recent_orders": recent_orders,
        "top_products":  top_products,
    })


@staff_member_required
def product_list(request):
    products = Product.objects.select_related("category").prefetch_related("variants__stock").order_by("-created_at")
    return render(request, "admin/products.html", {"products": products})


@staff_member_required
def order_list(request):
    status = request.GET.get("status", "")
    orders = Order.objects.prefetch_related("items__product").order_by("-created_at")
    if status:
        orders = orders.filter(status=status)
    return render(request, "admin/orders.html", {
        "orders":  orders,
        "status":  status,
        "statuses": Order.Status.choices,
    })


@staff_member_required
def order_update_status(request, order_id):
    order  = get_object_or_404(Order, pk=order_id)
    new_st = request.POST.get("status")
    if new_st in dict(Order.Status.choices):
        order.status = new_st
        order.save(update_fields=["status"])
    return redirect("admin_panel:orders")


@staff_member_required
def inventory(request):
    stocks = Stock.objects.select_related("variant__product").order_by("quantity_on_hand")
    return render(request, "admin/inventory.html", {"stocks": stocks})


@staff_member_required
def users_list(request):
    users = User.objects.annotate(order_count=Count("orders")).order_by("-date_joined")
    return render(request, "admin/users.html", {"users": users})
