"""modishcarry/context_processors.py"""
from modishcarry.apps.products.models import Category


def global_context(request):
    cart_count    = 0
    wishlist_count = 0

    if request.user.is_authenticated:
        try:
            from modishcarry.apps.orders.models import Cart
            cart = Cart.objects.filter(user=request.user).first()
            if cart:
                cart_count = sum(i.quantity for i in cart.items.all())
        except Exception:
            pass
        try:
            from modishcarry.apps.wishlist.models import WishlistItem
            wishlist_count = WishlistItem.objects.filter(user=request.user).count()
        except Exception:
            pass

    categories = Category.objects.filter(is_active=True).order_by("sort_order")

    return {
        "cart_count":     cart_count,
        "wishlist_count": wishlist_count,
        "nav_categories": categories,
    }
