from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """Admin configuration for custom User model."""

    fieldsets = UserAdmin.fieldsets + (
        ("Customer Details", {"fields": ("phone", "shipping_address")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Customer Details", {"fields": ("email", "phone", "shipping_address")}),
    )
    list_display = ("username", "email", "first_name", "last_name", "is_staff")
