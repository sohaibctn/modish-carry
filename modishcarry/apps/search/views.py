"""modishcarry/apps/search/views.py"""
from django.shortcuts import render
from django.db.models import Q
from modishcarry.apps.products.models import Product, Category


def search_view(request):
    q  = request.GET.get("q", "").strip()
    results = []
    if q:
        results = Product.objects.filter(
            is_active=True
        ).filter(
            Q(name__icontains=q) |
            Q(short_description__icontains=q) |
            Q(full_description__icontains=q) |
            Q(material__icontains=q) |
            Q(category__name__icontains=q)
        ).prefetch_related("colors").distinct()[:24]
    return render(request, "products/search.html", {"q": q, "results": results})
