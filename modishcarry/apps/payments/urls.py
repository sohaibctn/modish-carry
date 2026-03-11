"""modishcarry/apps/payments/urls.py"""
from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [
    path("<uuid:order_id>/",  views.payment_view,   name="pay"),
    path("webhook/stripe/",   views.stripe_webhook, name="stripe_webhook"),
]
