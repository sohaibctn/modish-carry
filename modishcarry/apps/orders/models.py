"""modishcarry/apps/orders/models.py"""
import uuid
from django.db import models
from django.contrib.auth import get_user_model
from modishcarry.apps.products.models import Product, ProductVariant

User = get_user_model()


class Cart(models.Model):
    id          = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user        = models.OneToOneField(User, null=True, blank=True, on_delete=models.CASCADE, related_name="cart")
    session_key = models.CharField(max_length=100, blank=True, db_index=True)
    coupon_code = models.CharField(max_length=50, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "orders"

    def subtotal(self):
        return sum(i.line_total() for i in self.items.all())

    def item_count(self):
        return sum(i.quantity for i in self.items.all())


class CartItem(models.Model):
    cart     = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    variant  = models.ForeignKey(ProductVariant, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        app_label    = "orders"
        unique_together = ["cart", "variant"]

    def unit_price(self):
        return self.variant.get_price()

    def line_total(self):
        return self.unit_price() * self.quantity


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING    = "PENDING",    "Pending"
        CONFIRMED  = "CONFIRMED",  "Confirmed"
        PROCESSING = "PROCESSING", "Processing"
        SHIPPED    = "SHIPPED",    "Shipped"
        DELIVERED  = "DELIVERED",  "Delivered"
        CANCELLED  = "CANCELLED",  "Cancelled"
        REFUNDED   = "REFUNDED",   "Refunded"

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_number = models.CharField(max_length=20, unique=True, editable=False)
    user         = models.ForeignKey(User, on_delete=models.PROTECT, related_name="orders")
    status       = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    # Shipping address snapshot
    shipping_name     = models.CharField(max_length=160)
    shipping_email    = models.EmailField()
    shipping_phone    = models.CharField(max_length=30, blank=True)
    shipping_line1    = models.CharField(max_length=200)
    shipping_line2    = models.CharField(max_length=200, blank=True)
    shipping_city     = models.CharField(max_length=100)
    shipping_state    = models.CharField(max_length=100, blank=True)
    shipping_postcode = models.CharField(max_length=20)
    shipping_country  = models.CharField(max_length=2, default="US")

    # Financials
    subtotal        = models.DecimalField(max_digits=10, decimal_places=2)
    discount        = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_cost   = models.DecimalField(max_digits=8,  decimal_places=2, default=0)
    tax             = models.DecimalField(max_digits=8,  decimal_places=2, default=0)
    total           = models.DecimalField(max_digits=10, decimal_places=2)
    coupon_code     = models.CharField(max_length=50, blank=True)

    tracking_number = models.CharField(max_length=100, blank=True)
    carrier         = models.CharField(max_length=80, blank=True)
    notes           = models.TextField(blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "orders"
        ordering  = ["-created_at"]

    def __str__(self):
        return self.order_number

    def save(self, *args, **kwargs):
        if not self.order_number:
            from django.utils import timezone
            year  = timezone.now().year
            count = Order.objects.filter(created_at__year=year).count() + 1
            self.order_number = f"MC-{year}-{count:06d}"
        super().save(*args, **kwargs)

    @property
    def status_badge(self):
        colors = {
            "PENDING":    "warning",
            "CONFIRMED":  "info",
            "PROCESSING": "primary",
            "SHIPPED":    "info",
            "DELIVERED":  "success",
            "CANCELLED":  "danger",
            "REFUNDED":   "secondary",
        }
        return colors.get(self.status, "secondary")


class OrderItem(models.Model):
    order        = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product      = models.ForeignKey(Product, on_delete=models.PROTECT)
    variant      = models.ForeignKey(ProductVariant, null=True, on_delete=models.SET_NULL)
    name_snapshot= models.CharField(max_length=200)
    color_snapshot = models.CharField(max_length=80, blank=True)
    sku_snapshot = models.CharField(max_length=100, blank=True)
    quantity     = models.PositiveIntegerField()
    unit_price   = models.DecimalField(max_digits=10, decimal_places=2)
    line_total   = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        app_label = "orders"
