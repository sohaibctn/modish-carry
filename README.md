# Modish Carry — Django E-Commerce Platform

A complete, production-quality luxury e-commerce platform built with Django.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py migrate

# 3. Seed demo data (products, users, coupons)
python manage.py seed_data

# 4. Collect static files
python manage.py collectstatic --noinput

# 5. Run dev server
python manage.py runserver
```

Open http://127.0.0.1:8000

## Demo Accounts

| Role  | Email                    | Password   |
|-------|--------------------------|------------|
| Admin | admin@modishcarry.com    | admin123   |
| User  | user@modishcarry.com     | user1234   |

## Demo Coupon Codes

| Code       | Discount              |
|------------|-----------------------|
| MC10       | 10% off               |
| WELCOME20  | 20% off (min $200)    |
| FREESHIP   | Free shipping         |

## Project Structure

```
modish_carry_django/
├── manage.py
├── requirements.txt
├── modishcarry/
│   ├── settings.py          # Django settings (SQLite dev, env-configurable)
│   ├── urls.py              # Root URL configuration
│   ├── wsgi.py
│   ├── views.py             # Homepage view
│   ├── context_processors.py
│   ├── apps/
│   │   ├── authentication/  # Custom User model, login, register
│   │   ├── products/        # Category, Product, Variant, Stock models
│   │   ├── orders/          # Cart, Order, CheckoutService
│   │   ├── payments/        # Stripe payment integration
│   │   ├── reviews/         # Product reviews
│   │   ├── wishlist/        # Saved products
│   │   ├── users/           # Profile, addresses, account dashboard
│   │   ├── search/          # Full-text search
│   │   ├── coupons/         # Discount codes
│   │   └── admin_panel/     # Staff dashboard (orders, inventory, KPIs)
│   ├── templates/           # Django HTML templates
│   ├── static/
│   │   ├── css/main.css     # Luxury design system
│   │   └── js/main.js       # Cart AJAX, toasts, UI
│   └── management/commands/
│       └── seed_data.py     # Demo data loader
```

## Key Features

- **Custom User model** (email-based auth, no username)
- **Full product catalog** — categories, variants, color swatches, stock tracking
- **Shopping cart** — session + user carts, AJAX add/update/remove
- **Checkout flow** — shipping form → payment → confirmation
- **Stripe integration** — PaymentIntents (demo mode, replace keys in `.env`)
- **Coupon system** — percentage, fixed, free shipping
- **Wishlist** — authenticated users can save products
- **Reviews** — verified purchase reviews with star ratings
- **Account dashboard** — orders, addresses, profile, wishlist
- **Admin panel** — KPIs, order management, inventory, user list
- **Django admin** — full CRUD via `/django-admin/`
- **REST API** — JSON endpoints at `/api/v1/` (products, orders)

## Production Deployment

Set these environment variables:

```bash
DJANGO_SETTINGS_MODULE=modishcarry.settings
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com
STRIPE_PUBLIC_KEY=pk_live_...
STRIPE_SECRET_KEY=sk_live_...
STRIPE_WEBHOOK_SECRET=whsec_...
```

Switch to PostgreSQL by updating `DATABASES` in settings.py.

Run with Gunicorn:
```bash
gunicorn modishcarry.wsgi:application --workers 4 --bind 0.0.0.0:8000
```
