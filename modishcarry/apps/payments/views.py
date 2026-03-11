"""modishcarry/apps/payments/views.py"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from django.contrib import messages
from django.conf import settings
from modishcarry.apps.orders.models import Order
from .models import Payment


@login_required
def payment_view(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)

    if request.method == "POST":
        # In production: verify Stripe PaymentIntent here
        pi_id = request.POST.get("payment_intent_id", "pi_demo")
        Payment.objects.update_or_create(
            order=order,
            defaults={
                "stripe_pi_id": pi_id,
                "amount":  order.total,
                "currency": "USD",
                "status":  "SUCCEEDED",
                "last4":   request.POST.get("last4", "4242"),
            }
        )
        order.status = Order.Status.CONFIRMED
        order.save(update_fields=["status"])
        request.session["last_order_id"] = str(order.pk)
        messages.success(request, "Payment confirmed! Your order is placed.")
        return redirect("orders:success")

    return render(request, "payments/payment.html", {
        "order":      order,
        "stripe_pk":  settings.STRIPE_PUBLIC_KEY,
    })


@csrf_exempt
def stripe_webhook(request):
    import json, stripe
    from django.conf import settings

    payload    = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    try:
        event = stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
    except Exception:
        return HttpResponse(status=400)

    if event["type"] == "payment_intent.succeeded":
        pi       = event["data"]["object"]
        order_id = pi.get("metadata", {}).get("order_id")
        if order_id:
            Order.objects.filter(pk=order_id).update(status=Order.Status.CONFIRMED)
            Payment.objects.filter(order_id=order_id).update(status="SUCCEEDED")

    return HttpResponse(status=200)
