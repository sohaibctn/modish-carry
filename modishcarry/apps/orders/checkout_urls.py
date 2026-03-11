"""modishcarry/apps/orders/checkout_urls.py"""
from django.urls import path
from .checkout_views import checkout

app_name = "checkout"

urlpatterns = [
    path("", checkout, name="checkout"),
]
