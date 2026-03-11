"""modishcarry/apps/users/views.py"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from .models import UserProfile, UserAddress
from modishcarry.apps.orders.models import Order


@login_required
def dashboard(request):
    orders = Order.objects.filter(user=request.user)
    total_spent = orders.aggregate(s=Sum("total"))["s"] or 0
    wishlist_count = request.user.wishlist_items.count()
    recent = orders[:5]
    return render(request, "account/dashboard.html", {
        "order_count":    orders.count(),
        "total_spent":    total_spent,
        "wishlist_count": wishlist_count,
        "recent_orders":  recent,
    })


@login_required
def profile_edit(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        request.user.first_name = request.POST.get("first_name", "").strip()
        request.user.last_name  = request.POST.get("last_name",  "").strip()
        request.user.save(update_fields=["first_name", "last_name"])
        profile.phone              = request.POST.get("phone", "")
        profile.preferred_currency = request.POST.get("currency", "USD")
        profile.marketing_opt_in   = "marketing" in request.POST
        profile.save()
        messages.success(request, "Profile updated.")
        return redirect("users:dashboard")
    return render(request, "account/profile.html", {"profile": profile})


@login_required
def address_list(request):
    addresses = UserAddress.objects.filter(user=request.user)
    return render(request, "account/addresses.html", {"addresses": addresses})


@login_required
def address_create(request):
    if request.method == "POST":
        UserAddress.objects.create(
            user      = request.user,
            label     = request.POST.get("label", "Home"),
            full_name = request.POST.get("full_name", ""),
            line1     = request.POST.get("line1", ""),
            line2     = request.POST.get("line2", ""),
            city      = request.POST.get("city", ""),
            state     = request.POST.get("state", ""),
            postcode  = request.POST.get("postcode", ""),
            country   = request.POST.get("country", "US"),
            is_default= "is_default" in request.POST,
        )
        messages.success(request, "Address saved.")
        return redirect("users:addresses")
    countries = [("US","United States"),("GB","United Kingdom"),("FR","France"),("DE","Germany"),("IT","Italy")]
    return render(request, "account/address_form.html", {"countries": countries})


@login_required
def address_delete(request, pk):
    get_object_or_404(UserAddress, pk=pk, user=request.user).delete()
    messages.success(request, "Address removed.")
    return redirect("users:addresses")
