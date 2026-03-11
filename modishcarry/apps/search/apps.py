"""modishcarry/apps/search/apps.py"""
from django.apps import AppConfig

class SearchConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name  = "modishcarry.apps.search"
    label = "search"
