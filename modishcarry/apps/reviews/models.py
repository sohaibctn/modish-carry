"""modishcarry/apps/reviews/models.py"""
from django.db import models
from django.contrib.auth import get_user_model
from modishcarry.apps.products.models import Product

User = get_user_model()


class Review(models.Model):
    product     = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    user        = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    author_name = models.CharField(max_length=100, default="Anonymous")
    location    = models.CharField(max_length=100, blank=True)
    rating      = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    title       = models.CharField(max_length=200, blank=True)
    body        = models.TextField()
    is_approved = models.BooleanField(default=True)
    verified    = models.BooleanField(default=False)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "reviews"
        ordering  = ["-created_at"]

    def __str__(self):
        return f"{self.product.name} — {self.rating}★ by {self.author_name}"
