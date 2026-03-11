"""modishcarry/views.py"""
from django.shortcuts import render
from modishcarry.apps.products.models import Product, Category


def homepage(request):
    featured   = Product.objects.filter(is_active=True, is_featured=True).prefetch_related("colors")[:8]
    categories = Category.objects.filter(is_active=True).order_by("sort_order")
    new_arrivals = Product.objects.filter(is_active=True).order_by("-created_at")[:4]
    return render(request, "home.html", {
        "featured":     featured,
        "categories":   categories,
        "new_arrivals": new_arrivals,
    })
