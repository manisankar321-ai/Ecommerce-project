from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from store.models import Category, Product

User = get_user_model()


class AccountsAndCartMergeTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Accessories")
        self.product = Product.objects.create(
            category=self.category,
            name="USB-C Cable",
            sku="SKU-CBL-1",
            price=Decimal("19.99"),
            stock=10,
            is_active=True,
        )

    def test_signup_merges_guest_cart_and_creates_user(self):
        self.client.post(
            reverse("orders:cart_add", kwargs={"product_id": self.product.pk}),
            {"quantity": 2},
        )
        resp = self.client.post(
            reverse("accounts:signup"),
            {
                "username": "newshopper",
                "email": "shopper@example.com",
                "first_name": "New",
                "last_name": "Shopper",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(User.objects.filter(username="newshopper").exists())

        cart_data = self.client.get(reverse("api_cart_detail")).json()
        self.assertEqual(cart_data["total_items"], 2)

    def test_login_merges_guest_cart_into_user_cart(self):
        User.objects.create_user(username="existing", password="Password123!")
        self.client.post(
            reverse("orders:cart_add", kwargs={"product_id": self.product.pk}),
            {"quantity": 3},
        )
        resp = self.client.post(
            reverse("accounts:login"),
            {"username": "existing", "password": "Password123!"},
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        cart_data = self.client.get(reverse("api_cart_detail")).json()
        self.assertEqual(cart_data["total_items"], 3)
