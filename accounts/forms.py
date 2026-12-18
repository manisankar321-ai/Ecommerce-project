from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import User


class SignUpForm(UserCreationForm):
    """Registration form for new storefront customers."""

    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name", "last_name")


class ProfileForm(forms.ModelForm):
    """Profile update form for customer contact and shipping defaults."""

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone", "shipping_address")
        widgets = {
            "shipping_address": forms.Textarea(attrs={"rows": 3}),
        }

