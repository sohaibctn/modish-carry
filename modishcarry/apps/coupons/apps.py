"""modishcarry/apps/coupons/apps.py"""
from django.apps import AppConfig

class CouponsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name  = "modishcarry.apps.coupons"
    label = "coupons"
