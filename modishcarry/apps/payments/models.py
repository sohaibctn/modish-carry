"""modishcarry/apps/payments/models.py"""
import uuid
from django.db import models
from modishcarry.apps.orders.models import Order


class Payment(models.Model):
    STATUS = [("PENDING","Pending"),("SUCCEEDED","Succeeded"),("FAILED","Failed"),("REFUNDED","Refunded")]

    id            = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order         = models.OneToOneField(Order, on_delete=models.PROTECT, related_name="payment")
    stripe_pi_id  = models.CharField(max_length=200, blank=True)
    amount        = models.DecimalField(max_digits=10, decimal_places=2)
    currency      = models.CharField(max_length=3, default="USD")
    status        = models.CharField(max_length=20, choices=STATUS, default="PENDING")
    last4         = models.CharField(max_length=4, blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "payments"

    def __str__(self):
        return f"Payment {self.id} — {self.status}"
