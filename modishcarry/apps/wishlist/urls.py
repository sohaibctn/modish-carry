"""modishcarry/apps/wishlist/urls.py"""
from django.urls import path
from . import views

app_name = "wishlist"

urlpatterns = [
    path("",                          views.wishlist_view,   name="list"),
    path("<slug:product_slug>/toggle/", views.toggle_wishlist, name="toggle"),
]
