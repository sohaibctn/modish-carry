"""modishcarry/apps/payments/apps.py"""
from django.apps import AppConfig

class PaymentsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name  = "modishcarry.apps.payments"
    label = "payments"
