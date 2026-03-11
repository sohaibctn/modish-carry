"""modishcarry/apps/orders/urls.py"""
from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    path("",                      views.cart_detail,  name="cart"),
    path("add/",                  views.cart_add,     name="add"),
    path("update/",               views.cart_update,  name="update"),
    path("remove/<int:item_id>/", views.cart_remove,  name="remove"),
    path("history/",              views.order_list,   name="list"),
    path("success/",              views.order_success, name="success"),
    path("<uuid:order_id>/",      views.order_detail, name="detail"),
]
