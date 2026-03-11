"""modishcarry/apps/orders/views.py"""
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from .models import Cart, CartItem, Order
from modishcarry.apps.products.models import ProductVariant


def _get_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user, defaults={"session_key": ""})
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key, user=None)
    return cart


def cart_detail(request):
    cart  = _get_cart(request)
    items = cart.items.select_related("variant__product", "variant__stock").all()
    return render(request, "orders/cart.html", {"cart": cart, "items": items})


@require_POST
def cart_add(request):
    try:
        body       = json.loads(request.body)
        variant_id = body.get("variant_id")
        quantity   = max(1, int(body.get("quantity", 1)))
        variant    = get_object_or_404(ProductVariant, pk=variant_id, is_active=True)
        cart       = _get_cart(request)
        item, created = CartItem.objects.get_or_create(cart=cart, variant=variant)
        item.quantity = item.quantity + quantity if not created else quantity
        item.save()
        return JsonResponse({"success": True, "cart_count": cart.item_count(), "message": f"{variant.product.name} added to bag."})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)


@require_POST
def cart_update(request):
    try:
        body     = json.loads(request.body)
        item_id  = body.get("item_id")
        quantity = int(body.get("quantity", 0))
        cart     = _get_cart(request)
        item     = get_object_or_404(CartItem, pk=item_id, cart=cart)
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save()
        return JsonResponse({"success": True, "cart_count": cart.item_count()})
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)


def cart_remove(request, item_id):
    cart = _get_cart(request)
    CartItem.objects.filter(pk=item_id, cart=cart).delete()
    messages.success(request, "Item removed.")
    return redirect("orders:cart")


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items__product")
    return render(request, "orders/order_list.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, "orders/order_detail.html", {"order": order})


def order_success(request):
    order_id = request.session.get("last_order_id")
    order = None
    if order_id:
        try:
            order = Order.objects.prefetch_related("items__product").get(pk=order_id, user=request.user)
        except (Order.DoesNotExist, Exception):
            pass
    return render(request, "orders/success.html", {"order": order})
