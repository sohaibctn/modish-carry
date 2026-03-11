"""modishcarry/apps/products/admin.py
Shopify-style product admin with live preview, image gallery, full SEO panel.
"""
from django.contrib import admin
from django.utils.html import format_html, mark_safe
from django.utils.safestring import mark_safe
from django.urls import reverse
from .models import Category, Product, ProductImage, ProductColor, ProductVariant, Stock


# ── Inlines ──────────────────────────────────────────────────────────────────

class ProductImageInline(admin.TabularInline):
    model       = ProductImage
    extra       = 3
    fields      = ["image", "image_preview", "alt_text", "sort_order", "is_primary"]
    readonly_fields = ["image_preview"]
    ordering    = ["sort_order"]

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="height:80px;width:80px;object-fit:cover;border-radius:4px;border:1px solid #ddd;">',
                obj.image.url
            )
        return "No image"
    image_preview.short_description = "Preview"


class ProductColorInline(admin.TabularInline):
    model   = ProductColor
    extra   = 2
    fields  = ["name", "hex_value", "color_swatch", "is_default", "sort_order"]
    readonly_fields = ["color_swatch"]
    ordering = ["sort_order"]

    def color_swatch(self, obj):
        if obj.hex_value:
            return format_html(
                '<div style="width:32px;height:32px;border-radius:50%;background:{};border:2px solid #ccc;display:inline-block;"></div>',
                obj.hex_value
            )
        return "—"
    color_swatch.short_description = "Swatch"


class StockInline(admin.StackedInline):
    model   = Stock
    extra   = 0
    fields  = [
        ("quantity_on_hand", "quantity_reserved"),
        ("low_stock_alert", "track_inventory", "allow_backorder"),
    ]


class ProductVariantInline(admin.TabularInline):
    model   = ProductVariant
    extra   = 1
    fields  = ["sku", "barcode", "color", "color_hex", "size", "additional_price", "weight_grams", "image", "is_active"]
    ordering = ["color", "size"]


# ── Category admin ────────────────────────────────────────────────────────────

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display        = ["name", "slug", "sort_order", "is_active", "product_count"]
    list_editable       = ["sort_order", "is_active"]
    prepopulated_fields = {"slug": ["name"]}
    search_fields       = ["name"]

    def product_count(self, obj):
        return obj.products.filter(is_active=True).count()
    product_count.short_description = "Products"


# ── Product admin ─────────────────────────────────────────────────────────────

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    change_form_template = "admin/products/product/change_form.html"

    list_display   = [
        "thumbnail", "name", "category", "status_badge",
        "price_display", "stock_display", "is_featured", "updated_at"
    ]
    list_display_links = ["thumbnail", "name"]
    list_editable      = ["is_featured"]
    list_filter        = ["status", "category", "is_featured", "badge", "is_active"]
    search_fields      = ["name", "slug", "tags", "vendor", "meta_title"]
    prepopulated_fields = {"slug": ["name"]}
    date_hierarchy     = "created_at"
    readonly_fields    = ["created_at", "updated_at", "profit_margin_display", "seo_preview", "id"]
    save_on_top        = True

    inlines = [ProductImageInline, ProductColorInline, ProductVariantInline]

    fieldsets = (
        # ── Section 1: Basic Info ──────────────────────────────────────────
        ("Product Information", {
            "fields": (
                "name", "slug", "category", "vendor", "tags", "badge",
            ),
            "classes": ("wide",),
        }),

        # ── Section 2: Status & Visibility ────────────────────────────────
        ("Status & Visibility", {
            "fields": (
                ("status", "is_active", "is_featured"),
                ("published_at",),
            ),
        }),

        # ── Section 3: Descriptions ────────────────────────────────────────
        ("Descriptions", {
            "fields": ("short_description", "full_description"),
            "classes": ("wide",),
        }),

        # ── Section 4: Pricing ─────────────────────────────────────────────
        ("Pricing", {
            "fields": (
                ("base_price", "compare_at_price", "currency"),
                ("cost_per_item", "profit_margin_display"),
            ),
            "description": "Set Compare At Price higher than Base Price to show a sale.",
        }),

        # ── Section 5: Physical Details ────────────────────────────────────
        ("Physical Details", {
            "fields": (
                "material",
                ("dimensions", "weight_grams"),
                "strap",
                "care_instructions",
                ("country_of_origin", "hs_tariff_code"),
            ),
            "classes": ("collapse",),
        }),

        # ── Section 6: Visual Theme ────────────────────────────────────────
        ("Card Appearance (Placeholder colours)", {
            "fields": (("bg_color", "icon_color"),),
            "description": "Used when no product image is uploaded.",
            "classes": ("collapse",),
        }),

        # ── Section 7: SEO ──────────────────────────────────────────────────
        ("SEO & Search", {
            "fields": (
                "seo_preview",
                ("meta_title", "no_index"),
                "meta_description",
                "meta_keywords",
                "canonical_url",
            ),
            "description": "Optimise how this product appears in Google search results.",
        }),

        # ── Section 8: Social Sharing ──────────────────────────────────────
        ("Social Sharing (Open Graph)", {
            "fields": (
                "og_title",
                "og_description",
                "og_image",
            ),
            "classes": ("collapse",),
            "description": "Controls how this page looks when shared on Facebook, Twitter, LinkedIn etc.",
        }),

        # ── Section 9: System ──────────────────────────────────────────────
        ("System", {
            "fields": ("id", "created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    # ── List display helpers ─────────────────────────────────────────────

    def thumbnail(self, obj):
        img = obj.primary_image
        if img and img.image:
            return format_html(
                '<img src="{}" style="height:52px;width:52px;object-fit:cover;border-radius:4px;">',
                img.image.url
            )
        return format_html(
            '<div style="height:52px;width:52px;border-radius:4px;background:{};display:flex;align-items:center;'
            'justify-content:center;font-size:18px;">🛍</div>',
            obj.bg_color
        )
    thumbnail.short_description = ""

    def status_badge(self, obj):
        colours = {"active": "#2D6A4F", "draft": "#E67E22", "archived": "#888"}
        c = colours.get(obj.status, "#888")
        return format_html(
            '<span style="background:{};color:white;padding:2px 10px;border-radius:20px;font-size:11px;">{}</span>',
            c, obj.get_status_display()
        )
    status_badge.short_description = "Status"

    def price_display(self, obj):
        if obj.is_on_sale:
            return format_html(
                '<span style="color:#C1121F;font-weight:600">${}</span> '
                '<span style="text-decoration:line-through;color:#999;font-size:11px">${}</span>',
                obj.base_price, obj.compare_at_price
            )
        return format_html('<span style="font-weight:600">${}</span>', obj.base_price)
    price_display.short_description = "Price"

    def stock_display(self, obj):
        qty = obj.total_stock
        if qty <= 0:
            return format_html('<span style="color:#C1121F;font-weight:600">Out of stock</span>')
        elif qty <= 5:
            return format_html('<span style="color:#E67E22;font-weight:600">Low ({} left)</span>', qty)
        return format_html('<span style="color:#2D6A4F">{} in stock</span>', qty)
    stock_display.short_description = "Stock"

    # ── Readonly field helpers ───────────────────────────────────────────

    def profit_margin_display(self, obj):
        margin = obj.profit_margin
        if margin is None:
            return "—  (enter Cost Per Item to calculate)"
        colour = "#2D6A4F" if margin >= 50 else "#E67E22" if margin >= 20 else "#C1121F"
        return format_html(
            '<strong style="color:{}">{}% margin</strong> — '
            'Cost ${}, Sell ${}, Profit ${} per unit',
            colour, margin,
            obj.cost_per_item, obj.base_price,
            round(obj.base_price - obj.cost_per_item, 2)
        )
    profit_margin_display.short_description = "Profit Margin"

    def seo_preview(self, obj):
        """Render a Google-style SERP preview card."""
        title = obj.meta_title or obj.name or "Product Title"
        desc  = obj.meta_description or obj.short_description or "Product description will appear here."
        try:
            url = obj.get_absolute_url()
            full_url = f"modishcarry.com{url}"
        except Exception:
            full_url = "modishcarry.com/products/your-product/"

        title_len = len(title)
        desc_len  = len(desc)
        t_colour  = "#2D6A4F" if title_len <= 60 else "#C1121F"
        d_colour  = "#2D6A4F" if desc_len <= 160 else "#C1121F"

        return format_html("""
        <div style="background:#f8f9fa;border:1px solid #ddd;border-radius:8px;padding:20px;max-width:600px;font-family:Arial,sans-serif;">
          <div style="font-size:12px;color:#666;margin-bottom:6px;">{}</div>
          <div style="font-size:20px;color:#1a0dab;margin-bottom:3px;cursor:pointer;text-decoration:underline;">{}</div>
          <div style="font-size:13px;color:#4d5156;line-height:1.6;">{}</div>
        </div>
        <div style="margin-top:10px;display:flex;gap:20px;font-size:12px;">
          <span>Title: <strong style="color:{}">{}/70 chars</strong></span>
          <span>Description: <strong style="color:{}">{}/160 chars</strong></span>
        </div>
        """, full_url, title[:70], desc[:160], t_colour, title_len, d_colour, desc_len)
    seo_preview.short_description = "Google Search Preview"


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ["preview", "product", "alt_text", "sort_order", "is_primary"]
    list_editable = ["sort_order", "is_primary"]
    list_filter  = ["product__category"]
    search_fields = ["product__name", "alt_text"]
    raw_id_fields = ["product"]

    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:60px;width:60px;object-fit:cover;border-radius:4px;">', obj.image.url)
        return "—"
    preview.short_description = "Image"


@admin.register(ProductVariant)
class VariantAdmin(admin.ModelAdmin):
    list_display  = ["product", "sku", "color_chip", "size", "price_display", "stock_qty", "is_active"]
    list_editable = ["is_active"]
    list_filter   = ["is_active", "product__category"]
    search_fields = ["sku", "barcode", "product__name", "color"]
    inlines       = [StockInline]

    def color_chip(self, obj):
        if obj.color_hex:
            return format_html(
                '<span style="display:inline-flex;align-items:center;gap:6px;">'
                '<span style="width:16px;height:16px;border-radius:50%;background:{};border:1px solid #ccc;display:inline-block;"></span>{}</span>',
                obj.color_hex, obj.color
            )
        return obj.color or "—"
    color_chip.short_description = "Colour"

    def price_display(self, obj):
        return format_html("${}", obj.get_price())
    price_display.short_description = "Price"

    def stock_qty(self, obj):
        try:
            qty = obj.stock.quantity_available
            if qty <= 0:
                return format_html('<span style="color:#C1121F">0</span>')
            elif obj.stock.is_low:
                return format_html('<span style="color:#E67E22">{}</span>', qty)
            return qty
        except Exception:
            return "—"
    stock_qty.short_description = "Available"
