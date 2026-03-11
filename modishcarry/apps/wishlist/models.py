"""modishcarry/apps/wishlist/models.py"""
from django.db import models
from django.contrib.auth import get_user_model
from modishcarry.apps.products.models import Product

User = get_user_model()


class WishlistItem(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name="wishlist_items")
    product    = models.ForeignKey(Product, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label    = "wishlist"
        unique_together = ["user", "product"]
        ordering     = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} → {self.product.name}"
