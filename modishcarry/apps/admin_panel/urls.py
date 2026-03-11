"""modishcarry/apps/admin_panel/urls.py"""
from django.urls import path
from . import views

app_name = "admin_panel"

urlpatterns = [
    path("",                          views.dashboard,          name="dashboard"),
    path("products/",                 views.product_list,       name="products"),
    path("orders/",                   views.order_list,         name="orders"),
    path("orders/<uuid:order_id>/status/", views.order_update_status, name="order_status"),
    path("inventory/",                views.inventory,          name="inventory"),
    path("users/",                    views.users_list,         name="users"),
]
