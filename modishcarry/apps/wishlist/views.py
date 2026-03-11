"""modishcarry/apps/wishlist/views.py"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from modishcarry.apps.products.models import Product
from .models import WishlistItem


@login_required
def wishlist_view(request):
    items = WishlistItem.objects.filter(user=request.user).select_related("product__category").prefetch_related("product__colors")
    return render(request, "account/wishlist.html", {"items": items})


@login_required
def toggle_wishlist(request, product_slug):
    product = get_object_or_404(Product, slug=product_slug, is_active=True)
    item, created = WishlistItem.objects.get_or_create(user=request.user, product=product)
    if not created:
        item.delete()
        messages.info(request, f"{product.name} removed from wishlist.")
    else:
        messages.success(request, f"{product.name} saved to wishlist.")
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "/"
    return redirect(next_url)
