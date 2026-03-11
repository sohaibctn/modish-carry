"""modishcarry/management/commands/seed_data.py"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from modishcarry.apps.products.models import Category, Product, ProductColor, ProductVariant, Stock
from modishcarry.apps.reviews.models import Review
from modishcarry.apps.coupons.models import Coupon

User = get_user_model()


class Command(BaseCommand):
    help = "Seed the database with demo products, users and coupons"

    def handle(self, *args, **options):
        self.stdout.write("Seeding database...")
        self._seed_users()
        self._seed_categories()
        self._seed_products()
        self._seed_coupons()
        self.stdout.write(self.style.SUCCESS("✓ Database seeded successfully!"))

    def _seed_users(self):
        User.objects.filter(email="admin@modishcarry.com").delete()
        User.objects.filter(email="user@modishcarry.com").delete()

        User.objects.create_superuser(
            email="admin@modishcarry.com",
            password="admin123",
            first_name="Admin",
            last_name="User",
        )
        User.objects.create_user(
            email="user@modishcarry.com",
            password="user1234",
            first_name="Sophie",
            last_name="Martin",
        )
        self.stdout.write("  ✓ Users created")

    def _seed_categories(self):
        cats = [
            {"name": "Tote Bags",       "slug": "tote",          "sort_order": 1},
            {"name": "Crossbody Bags",  "slug": "crossbody",     "sort_order": 2},
            {"name": "Handbags",        "slug": "handbag",       "sort_order": 3},
            {"name": "Mini Backpacks",  "slug": "mini-backpack", "sort_order": 4},
        ]
        for c in cats:
            Category.objects.update_or_create(slug=c["slug"], defaults=c)
        self.stdout.write("  ✓ Categories created")

    def _seed_products(self):
        tote  = Category.objects.get(slug="tote")
        cross = Category.objects.get(slug="crossbody")
        hand  = Category.objects.get(slug="handbag")
        mini  = Category.objects.get(slug="mini-backpack")

        products_data = [
            dict(
                category=tote, name="Lumière Tote", slug="lumiere-tote",
                short_description="A generous tote shaped for the modern wardrobe. Hand-stitched saddle seams meet polished brass hardware.",
                full_description="The Lumière Tote is the result of meticulous craftsmanship and understated design philosophy. Each piece is cut from a single hide of vegetable-tanned leather, allowing the natural character of the material to develop a rich patina over time.",
                base_price=385.00, material="Full-grain vegetable-tanned leather",
                dimensions="38 × 30 × 14 cm", strap="Dual top handles + detachable shoulder strap",
                care_instructions="Store in the provided dust bag. Clean with a dry cloth. Condition every 3 months.",
                is_featured=True, badge="Bestseller", bg_color="#E8D5C0", icon_color="#8B5E3C",
                colors=[("Cognac","#8B5E3C",True),("Ivory","#F5F0E8",False),("Noir","#1A1A1A",False)],
                stock=8,
                reviews=[
                    (5,"Sophie M.","London, UK","Absolutely stunning. The cognac leather has a warmth photographs can't capture. I've received more compliments on this tote than anything else I own."),
                    (5,"Emma L.","New York, USA","The quality is exceptional. You can feel the difference the moment you hold it. The stitching is immaculate."),
                ]
            ),
            dict(
                category=cross, name="Riviera Crossbody", slug="riviera-crossbody",
                short_description="Refined lines and a slim profile. The ideal companion from gallery to dinner.",
                full_description="Inspired by the clean Mediterranean horizon, the Riviera Crossbody distils luxury to its purest form. The adjustable chain strap transitions effortlessly from shoulder to hand carry.",
                base_price=295.00, compare_at_price=260.00, material="Pebbled calfskin leather",
                dimensions="26 × 18 × 6 cm", strap="Adjustable leather & chain strap",
                care_instructions="Avoid prolonged moisture. Condition with leather cream every season.",
                is_featured=True, badge="New", bg_color="#E8D8CC", icon_color="#C8AA90",
                colors=[("Nude Beige","#C8AA90",True),("Dusty Rose","#C4909A",False),("Forest","#3D5A3E",False)],
                stock=14,
                reviews=[
                    (5,"Isabella R.","Milan, Italy","The chain strap detail is exquisite. This bag transitions from day to evening effortlessly."),
                ]
            ),
            dict(
                category=hand, name="Maison Handbag", slug="maison-handbag",
                short_description="Structured elegance for the discerning collector. A study in proportion.",
                full_description="The Maison Handbag occupies the intersection of architectural precision and couture sensibility. Its semi-rigid frame holds the shape impeccably, while the contrast suede panelling adds textural depth.",
                base_price=520.00, material="Smooth calfskin with suede contrast",
                dimensions="32 × 24 × 10 cm", strap="Top handle + optional long strap",
                care_instructions="Use a leather conditioner monthly. Keep stuffed when not in use.",
                is_featured=True, badge="", bg_color="#D0CCCC", icon_color="#1A1A1A",
                colors=[("Noir","#1A1A1A",True),("Burgundy","#6B2D3E",False),("Cognac","#8B5E3C",False)],
                stock=5,
                reviews=[]
            ),
            dict(
                category=mini, name="Alpine Mini Backpack", slug="alpine-mini-backpack",
                short_description="Where utility meets artisan craft. The Alpine redefines the everyday carry.",
                full_description="The Alpine Mini Backpack bridges the gap between adventure and elegance. Premium waxed canvas offers natural water resistance while the hand-burnished leather trim develops a unique patina.",
                base_price=340.00, material="Waxed canvas & leather trim",
                dimensions="28 × 36 × 12 cm", strap="Padded leather backpack straps",
                care_instructions="Wax canvas can be re-waxed annually. Clean with a damp cloth.",
                is_featured=False, badge="Limited", bg_color="#D4D8C8", icon_color="#6B7A5A",
                colors=[("Olive","#6B7A5A",True),("Tan","#C4A882",False),("Midnight","#1A2035",False)],
                stock=3,
                reviews=[]
            ),
            dict(
                category=tote, name="Soleil Tote", slug="soleil-tote",
                short_description="Sunlit minimalism. Carries everything while revealing nothing but refinement.",
                full_description="The Soleil Tote is architecturally inspired — clean planes, no excess. Each panel is precision-cut and hand-stitched by artisans with over 20 years of experience.",
                base_price=420.00, material="Smooth calfskin, gold hardware",
                dimensions="42 × 32 × 15 cm", strap="Wide flat handles + crossbody strap",
                care_instructions="Store stuffed to maintain shape. Condition regularly.",
                is_featured=True, badge="", bg_color="#E8E4D8", icon_color="#C4AA88",
                colors=[("Ivory","#F5F0E8",True),("Sand","#C4AA88",False),("Sage","#7A8C72",False)],
                stock=11,
                reviews=[]
            ),
            dict(
                category=cross, name="Dusk Crossbody", slug="dusk-crossbody",
                short_description="A whisper of colour, an echo of craftsmanship.",
                full_description="The Dusk Crossbody draws from the palette of the late afternoon sky. Its relaxed silhouette belies the precision of its construction — a hidden gusset expands for fuller loads.",
                base_price=275.00, compare_at_price=245.00, material="Soft pebbled leather",
                dimensions="24 × 17 × 8 cm", strap="Adjustable leather strap, 60–120 cm",
                care_instructions="Avoid prolonged exposure to rain. Wipe clean with a soft cloth.",
                is_featured=False, badge="Sale", bg_color="#E0D0D4", icon_color="#C4909A",
                colors=[("Dusty Rose","#C4909A",True),("Ivory","#F5F0E8",False),("Noir","#1A1A1A",False)],
                stock=7,
                reviews=[]
            ),
            dict(
                category=hand, name="Terrasse Handbag", slug="terrasse-handbag",
                short_description="Commands every room with quiet confidence and structured elegance.",
                full_description="Inspired by Parisian architecture, the Terrasse Handbag features clean geometric lines and a structured silhouette. The grained calfskin is hand-burnished at the edges.",
                base_price=480.00, material="Grained leather, palladium hardware",
                dimensions="30 × 22 × 12 cm", strap="Short top handles, detachable shoulder strap",
                care_instructions="Professional leather clean recommended annually.",
                is_featured=True, badge="Exclusive", bg_color="#D4C0C8", icon_color="#6B2D3E",
                colors=[("Burgundy","#6B2D3E",True),("Noir","#1A1A1A",False),("Taupe","#8A7A6A",False)],
                stock=4,
                reviews=[]
            ),
            dict(
                category=mini, name="Forest Mini Backpack", slug="forest-mini-backpack",
                short_description="Understated luxury for the modern explorer. Deep forest tones, enduring craft.",
                full_description="The Forest Mini Backpack is an investment in enduring style. Constructed from a single continuous piece of full-grain leather, it develops a singular character over years of use.",
                base_price=360.00, compare_at_price=320.00, material="Full-grain leather",
                dimensions="26 × 34 × 10 cm", strap="Adjustable leather straps with brass hardware",
                care_instructions="Condition every 3–4 months. Store in dust bag.",
                is_featured=False, badge="Sale", bg_color="#C8D4C8", icon_color="#2D5A3E",
                colors=[("Forest Green","#2D5A3E",True),("Cognac","#8B5E3C",False),("Noir","#1A1A1A",False)],
                stock=6,
                reviews=[]
            ),
        ]

        for pd in products_data:
            colors   = pd.pop("colors")
            stock_qty= pd.pop("stock")
            rev_data = pd.pop("reviews")

            product, _ = Product.objects.update_or_create(slug=pd["slug"], defaults=pd)
            ProductColor.objects.filter(product=product).delete()
            for i, (name, hex_val, is_default) in enumerate(colors):
                ProductColor.objects.create(product=product, name=name, hex_value=hex_val, is_default=is_default, sort_order=i)
                variant, _ = ProductVariant.objects.update_or_create(
                    product=product, color=name,
                    defaults={"sku": f"MC-{product.slug[:8].upper()}-{name[:3].upper()}", "color_hex": hex_val}
                )
                Stock.objects.update_or_create(variant=variant, defaults={"quantity_on_hand": stock_qty})

            Review.objects.filter(product=product).delete()
            for rating, author, location, body in rev_data:
                Review.objects.create(product=product, author_name=author, location=location, rating=rating, body=body, is_approved=True, verified=True)

        self.stdout.write("  ✓ Products, variants, stock and reviews created")

    def _seed_coupons(self):
        Coupon.objects.update_or_create(
            code="MC10",
            defaults={"coupon_type": "PERCENT", "value": 10, "min_order_value": 0, "is_active": True}
        )
        Coupon.objects.update_or_create(
            code="WELCOME20",
            defaults={"coupon_type": "PERCENT", "value": 20, "min_order_value": 200, "is_active": True}
        )
        Coupon.objects.update_or_create(
            code="FREESHIP",
            defaults={"coupon_type": "FREE_SHIP", "value": 0, "is_active": True}
        )
        self.stdout.write("  ✓ Coupons created  (MC10, WELCOME20, FREESHIP)")
