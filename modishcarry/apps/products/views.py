"""modishcarry/apps/products/views.py"""
from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Product, Category


def product_list(request):
    qs = Product.objects.filter(is_active=True).select_related("category").prefetch_related("colors", "variants__stock")

    cat_slug = request.GET.get("category", "")
    active_cat = None
    if cat_slug:
        active_cat = get_object_or_404(Category, slug=cat_slug, is_active=True)
        qs = qs.filter(category=active_cat)

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(short_description__icontains=q) | Q(material__icontains=q))

    sort = request.GET.get("sort", "featured")
    sort_map = {
        "price_asc":  "base_price",
        "price_desc": "-base_price",
        "newest":     "-created_at",
        "name":       "name",
        "featured":   "-is_featured",
    }
    qs = qs.order_by(sort_map.get(sort, "-is_featured"))

    min_p = request.GET.get("min_price", "")
    max_p = request.GET.get("max_price", "")
    if min_p.isdigit():
        qs = qs.filter(base_price__gte=int(min_p))
    if max_p.isdigit():
        qs = qs.filter(base_price__lte=int(max_p))

    paginator = Paginator(qs, 12)
    products  = paginator.get_page(request.GET.get("page", 1))
    categories = Category.objects.filter(is_active=True)

    return render(request, "products/list.html", {
        "products":    products,
        "categories":  categories,
        "active_cat":  active_cat,
        "sort":        sort,
        "q":           q,
        "min_price":   min_p,
        "max_price":   max_p,
    })


def product_detail(request, slug):
    product  = get_object_or_404(Product, slug=slug, is_active=True)
    variants = product.variants.filter(is_active=True).select_related("stock")
    reviews  = product.reviews.filter(is_approved=True).order_by("-created_at")
    related  = Product.objects.filter(category=product.category, is_active=True).exclude(pk=product.pk)[:4]
    colors   = product.colors.all()

    in_wishlist = False
    if request.user.is_authenticated:
        from modishcarry.apps.wishlist.models import WishlistItem
        in_wishlist = WishlistItem.objects.filter(user=request.user, product=product).exists()

    return render(request, "products/detail.html", {
        "product":     product,
        "variants":    variants,
        "reviews":     reviews,
        "related":     related,
        "colors":      colors,
        "in_wishlist": in_wishlist,
    })


def category_view(request, slug):
    category = get_object_or_404(Category, slug=slug, is_active=True)
    qs = Product.objects.filter(category=category, is_active=True).prefetch_related("colors")
    paginator = Paginator(qs, 12)
    products  = paginator.get_page(request.GET.get("page", 1))
    return render(request, "products/list.html", {
        "products":   products,
        "categories": Category.objects.filter(is_active=True),
        "active_cat": category,
        "sort":       "featured",
        "q":          "",
    })
