"""modishcarry/apps/orders/checkout_views.py"""
from decimal import Decimal
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from .models import Cart
from .services import CheckoutService, SHIPPING_FREE_THRESHOLD, SHIPPING_COST, TAX_RATE


@login_required
def checkout(request):
    cart  = Cart.objects.filter(user=request.user).first()
    if not cart or not cart.item_count():
        messages.warning(request, "Your bag is empty.")
        return redirect("orders:cart")

    items    = cart.items.select_related("variant__product").all()
    subtotal = cart.subtotal()
    shipping = Decimal("0") if subtotal >= SHIPPING_FREE_THRESHOLD else SHIPPING_COST
    tax      = round(subtotal * TAX_RATE, 2)
    total    = subtotal + shipping + tax

    errors = {}
    form_data = {}

    if request.method == "POST":
        form_data = {
            "full_name":    request.POST.get("full_name", "").strip(),
            "email":        request.POST.get("email", "").strip(),
            "phone":        request.POST.get("phone", ""),
            "address_line1":request.POST.get("address_line1", "").strip(),
            "address_line2":request.POST.get("address_line2", ""),
            "city":         request.POST.get("city", "").strip(),
            "state":        request.POST.get("state", ""),
            "postcode":     request.POST.get("postcode", "").strip(),
            "country":      request.POST.get("country", "US"),
            "coupon_code":  request.POST.get("coupon_code", ""),
        }
        # Validate required fields
        for field in ["full_name", "email", "address_line1", "city", "postcode"]:
            if not form_data[field]:
                errors[field] = "This field is required."

        if "@" not in form_data["email"]:
            errors["email"] = "Enter a valid email."

        if not errors:
            try:
                service = CheckoutService(request.user, cart, form_data)
                order   = service.execute()
                request.session["last_order_id"] = str(order.pk)
                return redirect("payments:pay", order_id=order.pk)
            except ValueError as e:
                messages.error(request, str(e))

    return render(request, "orders/checkout.html", {
        "items":        items,
        "subtotal":     subtotal,
        "shipping":     shipping,
        "tax":          tax,
        "total":        total,
        "form_data":    form_data,
        "errors":       errors,
        "stripe_pk":    settings.STRIPE_PUBLIC_KEY,
        "countries":    [
            ("US","United States"),("GB","United Kingdom"),("FR","France"),
            ("DE","Germany"),("IT","Italy"),("ES","Spain"),("NL","Netherlands"),("BE","Belgium"),
        ],
    })
