"""modishcarry/apps/users/urls.py"""
from django.urls import path
from . import views

app_name = "users"

urlpatterns = [
    path("",             views.dashboard,     name="dashboard"),
    path("profile/",     views.profile_edit,  name="profile"),
    path("addresses/",   views.address_list,  name="addresses"),
    path("addresses/add/",    views.address_create, name="address_add"),
    path("addresses/<int:pk>/delete/", views.address_delete, name="address_delete"),
]
