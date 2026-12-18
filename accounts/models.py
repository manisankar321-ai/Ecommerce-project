from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model supporting customer profile and shipping defaults."""

    phone = models.CharField(max_length=30, blank=True)
    shipping_address = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.username
