"""modishcarry/apps/authentication/forms.py"""
from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm

User = get_user_model()

W = {"class": "mc-input"}


class LoginForm(AuthenticationForm):
    username = forms.EmailField(widget=forms.EmailInput(attrs={**W, "placeholder": "your@email.com"}), label="Email")
    password = forms.CharField(widget=forms.PasswordInput(attrs={**W, "placeholder": "Password"}))


class RegisterForm(forms.ModelForm):
    first_name = forms.CharField(max_length=80, widget=forms.TextInput(attrs={**W, "placeholder": "First name"}))
    last_name  = forms.CharField(max_length=80, widget=forms.TextInput(attrs={**W, "placeholder": "Last name"}))
    password1  = forms.CharField(label="Password",         widget=forms.PasswordInput(attrs={**W, "placeholder": "Min 8 characters"}))
    password2  = forms.CharField(label="Confirm password", widget=forms.PasswordInput(attrs={**W, "placeholder": "Repeat password"}))

    class Meta:
        model  = User
        fields = ["email", "first_name", "last_name"]
        widgets = {"email": forms.EmailInput(attrs={**W, "placeholder": "your@email.com"})}

    def clean(self):
        d = super().clean()
        if d.get("password1") != d.get("password2"):
            raise forms.ValidationError("Passwords do not match.")
        return d

    def clean_password1(self):
        p = self.cleaned_data.get("password1", "")
        if len(p) < 8:
            raise forms.ValidationError("Minimum 8 characters.")
        return p

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user
