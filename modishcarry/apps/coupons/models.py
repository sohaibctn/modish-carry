"""modishcarry/apps/coupons/models.py"""
from decimal import Decimal
from django.db import models
from django.utils import timezone


class Coupon(models.Model):
    TYPE_CHOICES = [("PERCENT","Percentage"),("FIXED","Fixed Amount"),("FREE_SHIP","Free Shipping")]

    code            = models.CharField(max_length=50, unique=True)
    coupon_type     = models.CharField(max_length=20, choices=TYPE_CHOICES, default="PERCENT")
    value           = models.DecimalField(max_digits=8, decimal_places=2)
    min_order_value = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_uses        = models.IntegerField(default=1000)
    times_used      = models.IntegerField(default=0)
    valid_from      = models.DateTimeField(default=timezone.now)
    valid_until     = models.DateTimeField(null=True, blank=True)
    is_active       = models.BooleanField(default=True)

    class Meta:
        app_label = "coupons"

    def __str__(self):
        return self.code

    def is_valid(self, subtotal=Decimal("0")):
        now = timezone.now()
        if not self.is_active:
            return False
        if self.valid_until and now > self.valid_until:
            return False
        if self.times_used >= self.max_uses:
            return False
        if subtotal < self.min_order_value:
            return False
        return True

    def calculate_discount(self, subtotal):
        if not self.is_valid(subtotal):
            return Decimal("0")
        if self.coupon_type == "PERCENT":
            return round(subtotal * self.value / 100, 2)
        if self.coupon_type == "FIXED":
            return min(self.value, subtotal)
        return Decimal("0")
