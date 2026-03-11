"""modishcarry/urls.py"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    path("",           views.homepage,      name="home"),
    path("django-admin/", admin.site.urls),
    path("auth/",      include("modishcarry.apps.authentication.urls", namespace="auth")),
    path("products/",  include("modishcarry.apps.products.urls",       namespace="products")),
    path("cart/",      include("modishcarry.apps.orders.urls",         namespace="orders")),
    path("checkout/",  include("modishcarry.apps.orders.checkout_urls",namespace="checkout")),
    path("payments/",  include("modishcarry.apps.payments.urls",       namespace="payments")),
    path("account/",   include("modishcarry.apps.users.urls",          namespace="users")),
    path("wishlist/",  include("modishcarry.apps.wishlist.urls",       namespace="wishlist")),
    path("reviews/",   include("modishcarry.apps.reviews.urls",        namespace="reviews")),
    path("search/",    include("modishcarry.apps.search.urls",         namespace="search")),
    path("admin-panel/", include("modishcarry.apps.admin_panel.urls",  namespace="admin_panel")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL,  document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
