"""modishcarry/apps/reviews/views.py"""
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from modishcarry.apps.products.models import Product
from .models import Review


@login_required
@require_POST
def add_review(request, product_slug):
    product = get_object_or_404(Product, slug=product_slug, is_active=True)
    rating  = int(request.POST.get("rating", 5))
    body    = request.POST.get("body", "").strip()
    if body:
        Review.objects.create(
            product     = product,
            user        = request.user,
            author_name = request.user.get_full_name(),
            rating      = rating,
            body        = body,
            verified    = True,
        )
        messages.success(request, "Your review has been submitted. Thank you!")
    return redirect("products:detail", slug=product_slug)
