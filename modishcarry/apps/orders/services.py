"""modishcarry/apps/orders/services.py"""
from decimal import Decimal
from django.db import transaction
from .models import Cart, Order, OrderItem


SHIPPING_FREE_THRESHOLD = Decimal("300.00")
SHIPPING_COST           = Decimal("12.00")
TAX_RATE                = Decimal("0.08")


class CheckoutService:
    def __init__(self, user, cart, form_data):
        self.user      = user
        self.cart      = cart
        self.form_data = form_data
        self.coupon    = None

    @transaction.atomic
    def execute(self):
        items = list(self.cart.items.select_related("variant__product", "variant__stock").all())
        if not items:
            raise ValueError("Cart is empty.")

        self._check_stock(items)

        subtotal = self.cart.subtotal()
        discount = self._apply_coupon(subtotal)
        after    = subtotal - discount
        shipping = Decimal("0") if after >= SHIPPING_FREE_THRESHOLD else SHIPPING_COST
        tax      = round(after * TAX_RATE, 2)
        total    = after + shipping + tax

        d = self.form_data
        order = Order.objects.create(
            user             = self.user,
            subtotal         = subtotal,
            discount         = discount,
            shipping_cost    = shipping,
            tax              = tax,
            total            = total,
            coupon_code      = d.get("coupon_code", ""),
            shipping_name    = d["full_name"],
            shipping_email   = d["email"],
            shipping_phone   = d.get("phone", ""),
            shipping_line1   = d["address_line1"],
            shipping_line2   = d.get("address_line2", ""),
            shipping_city    = d["city"],
            shipping_state   = d.get("state", ""),
            shipping_postcode= d["postcode"],
            shipping_country = d["country"],
        )

        for item in items:
            OrderItem.objects.create(
                order          = order,
                product        = item.variant.product,
                variant        = item.variant,
                name_snapshot  = item.variant.product.name,
                color_snapshot = item.variant.color,
                sku_snapshot   = item.variant.sku,
                quantity       = item.quantity,
                unit_price     = item.unit_price(),
                line_total     = item.line_total(),
            )
            # Reserve stock
            if hasattr(item.variant, "stock"):
                s = item.variant.stock
                s.quantity_reserved += item.quantity
                s.save(update_fields=["quantity_reserved", "last_updated"])

        # Increment coupon
        if self.coupon:
            self.coupon.times_used = (self.coupon.times_used or 0) + 1
            self.coupon.save(update_fields=["times_used"])

        self.cart.items.all().delete()
        return order

    def _check_stock(self, items):
        for item in items:
            stock = getattr(item.variant, "stock", None)
            if stock and stock.quantity_available < item.quantity:
                raise ValueError(f"Not enough stock for {item.variant.product.name} ({item.variant.color}).")

    def _apply_coupon(self, subtotal):
        code = self.form_data.get("coupon_code", "").upper().strip()
        if not code:
            return Decimal("0")
        try:
            from modishcarry.apps.coupons.models import Coupon
            c = Coupon.objects.get(code=code, is_active=True)
            discount = c.calculate_discount(subtotal)
            self.coupon = c
            return discount
        except Exception:
            return Decimal("0")
