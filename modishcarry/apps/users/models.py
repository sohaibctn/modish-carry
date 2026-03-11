"""modishcarry/apps/users/models.py"""
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class UserProfile(models.Model):
    CURRENCY = [("USD","USD"),("GBP","GBP"),("EUR","EUR")]
    user               = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    phone              = models.CharField(max_length=30, blank=True)
    date_of_birth      = models.DateField(null=True, blank=True)
    preferred_currency = models.CharField(max_length=3, choices=CURRENCY, default="USD")
    marketing_opt_in   = models.BooleanField(default=True)

    class Meta:
        app_label = "users"

    def __str__(self):
        return f"Profile: {self.user.email}"


class UserAddress(models.Model):
    COUNTRIES = [("US","United States"),("GB","United Kingdom"),("FR","France"),("DE","Germany"),("IT","Italy")]
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name="addresses")
    label      = models.CharField(max_length=40, default="Home")
    full_name  = models.CharField(max_length=160)
    line1      = models.CharField(max_length=200)
    line2      = models.CharField(max_length=200, blank=True)
    city       = models.CharField(max_length=100)
    state      = models.CharField(max_length=100, blank=True)
    postcode   = models.CharField(max_length=20)
    country    = models.CharField(max_length=2, choices=COUNTRIES, default="US")
    is_default = models.BooleanField(default=False)

    class Meta:
        app_label = "users"
        ordering  = ["-is_default", "label"]

    def save(self, *args, **kwargs):
        if self.is_default:
            UserAddress.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)
