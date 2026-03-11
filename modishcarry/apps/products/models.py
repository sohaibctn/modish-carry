"""modishcarry/apps/products/models.py"""
import uuid
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name        = models.CharField(max_length=100)
    slug        = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    image       = models.ImageField(upload_to="categories/", blank=True, null=True)
    sort_order  = models.IntegerField(default=0)
    is_active   = models.BooleanField(default=True)

    class Meta:
        app_label           = "products"
        ordering            = ["sort_order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("products:category", kwargs={"slug": self.slug})


class Product(models.Model):
    BADGE_CHOICES = [
        ("", "None"), ("Bestseller","Bestseller"), ("New","New"),
        ("Sale","Sale"), ("Limited","Limited"), ("Exclusive","Exclusive"),
    ]
    STATUS_CHOICES = [
        ("active","Active"), ("draft","Draft"), ("archived","Archived"),
    ]

    id       = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    name     = models.CharField(max_length=200)
    slug     = models.SlugField(max_length=220, unique=True, blank=True)
    status   = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")

    short_description = models.TextField(help_text="Shown on product cards and listing pages")
    full_description  = models.TextField(blank=True, help_text="Full product description")

    base_price       = models.DecimalField(max_digits=10, decimal_places=2)
    compare_at_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                            help_text="Strike-through price shown when on sale")
    cost_per_item    = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True,
                                            help_text="Your cost — used to calculate profit margin (not shown to customers)")
    currency = models.CharField(max_length=3, default="USD")

    material          = models.CharField(max_length=200, blank=True)
    dimensions        = models.CharField(max_length=100, blank=True, help_text="e.g. 38 x 30 x 14 cm")
    strap             = models.CharField(max_length=200, blank=True)
    weight_grams      = models.PositiveIntegerField(null=True, blank=True, help_text="Used for shipping calculations")
    care_instructions = models.TextField(blank=True)
    country_of_origin = models.CharField(max_length=100, blank=True, help_text="e.g. Italy")
    hs_tariff_code    = models.CharField(max_length=20, blank=True, help_text="Harmonized System code for customs")

    is_active   = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    badge       = models.CharField(max_length=20, choices=BADGE_CHOICES, blank=True)
    tags        = models.CharField(max_length=500, blank=True, help_text="Comma-separated: leather,tote,summer")
    vendor      = models.CharField(max_length=100, blank=True, help_text="Brand or supplier name")

    bg_color   = models.CharField(max_length=20, default="#E8D5C0", help_text="Placeholder card background colour")
    icon_color = models.CharField(max_length=20, default="#8B5E3C", help_text="Placeholder icon colour")

    # SEO
    meta_title       = models.CharField(max_length=70, blank=True,
                                         help_text="Page title for search engines (50-70 chars recommended)")
    meta_description = models.TextField(max_length=160, blank=True,
                                         help_text="Meta description for search engines (120-160 chars recommended)")
    meta_keywords    = models.CharField(max_length=300, blank=True,
                                         help_text="Comma-separated keywords for search engines")
    og_title         = models.CharField(max_length=100, blank=True, help_text="Social share title (Open Graph)")
    og_description   = models.TextField(max_length=200, blank=True, help_text="Social share description (Open Graph)")
    og_image         = models.ImageField(upload_to="products/og/", blank=True, null=True,
                                          help_text="Social share image — recommended 1200x630 px")
    canonical_url    = models.URLField(blank=True, help_text="Override canonical URL (leave blank to auto-generate)")
    no_index         = models.BooleanField(default=False, help_text="Tell search engines NOT to index this page")

    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True, help_text="Schedule a future publish date")

    class Meta:
        app_label = "products"
        ordering  = ["-is_featured", "-created_at"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.meta_title:
            self.meta_title = self.name[:70]
        if not self.meta_description and self.short_description:
            self.meta_description = self.short_description[:160]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("products:detail", kwargs={"slug": self.slug})

    @property
    def display_price(self):
        return self.compare_at_price if self.compare_at_price else self.base_price

    @property
    def is_on_sale(self):
        return bool(self.compare_at_price and self.compare_at_price < self.base_price)

    @property
    def discount_percent(self):
        if self.is_on_sale:
            return int((1 - self.base_price / self.compare_at_price) * 100)
        return 0

    @property
    def profit_margin(self):
        if self.cost_per_item and self.base_price:
            return round(((self.base_price - self.cost_per_item) / self.base_price) * 100, 1)
        return None

    @property
    def avg_rating(self):
        reviews = self.reviews.filter(is_approved=True)
        if not reviews.exists():
            return 0
        return round(sum(r.rating for r in reviews) / reviews.count(), 1)

    @property
    def review_count(self):
        return self.reviews.filter(is_approved=True).count()

    @property
    def total_stock(self):
        return sum(
            v.stock.quantity_available
            for v in self.variants.filter(is_active=True)
            if hasattr(v, "stock")
        )

    @property
    def primary_image(self):
        return self.images.filter(is_primary=True).first() or self.images.first()

    def get_tags_list(self):
        return [t.strip() for t in self.tags.split(",") if t.strip()]


class ProductImage(models.Model):
    product    = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    image      = models.ImageField(upload_to="products/images/", help_text="Upload product photo")
    alt_text   = models.CharField(max_length=200, blank=True, help_text="Alt text for accessibility & SEO")
    sort_order = models.IntegerField(default=0, help_text="Lower = shown first")
    is_primary = models.BooleanField(default=False, help_text="Main image shown on product card")

    class Meta:
        app_label = "products"
        ordering  = ["sort_order", "id"]

    def __str__(self):
        return f"{self.product.name} — image {self.id}"

    def save(self, *args, **kwargs):
        if self.is_primary:
            ProductImage.objects.filter(product=self.product, is_primary=True).exclude(pk=self.pk).update(is_primary=False)
        super().save(*args, **kwargs)


class ProductColor(models.Model):
    product    = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="colors")
    name       = models.CharField(max_length=80)
    hex_value  = models.CharField(max_length=10, default="#8B5E3C")
    is_default = models.BooleanField(default=False)
    sort_order = models.IntegerField(default=0)

    class Meta:
        app_label = "products"
        ordering  = ["sort_order"]

    def __str__(self):
        return f"{self.product.name} — {self.name}"


class ProductVariant(models.Model):
    product          = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    sku              = models.CharField(max_length=100, unique=True)
    barcode          = models.CharField(max_length=100, blank=True, help_text="ISBN, UPC, GTIN, etc.")
    color            = models.CharField(max_length=80, blank=True)
    color_hex        = models.CharField(max_length=10, blank=True, default="#8B5E3C")
    size             = models.CharField(max_length=40, blank=True)
    additional_price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    weight_grams     = models.PositiveIntegerField(null=True, blank=True)
    is_active        = models.BooleanField(default=True)
    image            = models.ImageField(upload_to="products/variants/", blank=True, null=True,
                                          help_text="Variant-specific image (optional)")

    class Meta:
        app_label = "products"

    def __str__(self):
        return f"{self.product.name} / {self.color or self.sku}"

    def get_price(self):
        return self.product.display_price + self.additional_price


class Stock(models.Model):
    variant           = models.OneToOneField(ProductVariant, on_delete=models.CASCADE, related_name="stock")
    quantity_on_hand  = models.IntegerField(default=0)
    quantity_reserved = models.IntegerField(default=0)
    low_stock_alert   = models.IntegerField(default=5)
    track_inventory   = models.BooleanField(default=True, help_text="Uncheck to always show as In Stock")
    allow_backorder   = models.BooleanField(default=False, help_text="Allow purchase when out of stock")
    last_updated      = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "products"

    @property
    def quantity_available(self):
        if not self.track_inventory:
            return 9999
        return max(0, self.quantity_on_hand - self.quantity_reserved)

    @property
    def is_low(self):
        return self.track_inventory and 0 < self.quantity_available <= self.low_stock_alert

    @property
    def is_out(self):
        return self.track_inventory and self.quantity_available <= 0
