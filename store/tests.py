from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from store.models import Category, Product
from store.templatetags.currency import currency


class StoreViewsAndApiTests(TestCase):
    def setUp(self):
        self.electronics = Category.objects.create(name="Electronics")
        self.books = Category.objects.create(name="Books")
        self.keyboard = Product.objects.create(
            category=self.electronics,
            name="Mechanical Keyboard",
            sku="SKU-KB-1",
            price=Decimal("120.00"),
            stock=10,
            is_active=True,
        )
        self.draft_item = Product.objects.create(
            category=self.electronics,
            name="Hidden Prototype",
            sku="SKU-HID-1",
            price=Decimal("999.00"),
            stock=5,
            is_active=False,
        )
        self.book = Product.objects.create(
            category=self.books,
            name="Django Handbook",
            sku="SKU-BK-1",
            price=Decimal("35.00"),
            stock=4,
            is_active=True,
        )

    def test_catalog_page_hides_inactive_products_and_filters_by_category(self):
        response = self.client.get(reverse("store:product_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mechanical Keyboard")
        self.assertContains(response, "Django Handbook")
        self.assertNotContains(response, "Hidden Prototype")

        filtered = self.client.get(
            reverse("store:product_list"), {"category": self.books.slug}
        )
        self.assertContains(filtered, "Django Handbook")
        self.assertNotContains(filtered, "Mechanical Keyboard")

    def test_product_detail_returns_404_for_inactive_product(self):
        ok_resp = self.client.get(self.keyboard.get_absolute_url())
        self.assertEqual(ok_resp.status_code, 200)

        hidden_resp = self.client.get(self.draft_item.get_absolute_url())
        self.assertEqual(hidden_resp.status_code, 404)

    def test_api_health_and_products_endpoints(self):
        health = self.client.get(reverse("api_health"))
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json(), {"status": "ok", "database": "ok"})

        products_resp = self.client.get(reverse("api_product_list"), {"q": "Keyboard"})
        self.assertEqual(products_resp.status_code, 200)
        payload = products_resp.json()
        self.assertEqual(payload["count"], 1)
        self.assertEqual(payload["results"][0]["sku"], "SKU-KB-1")

        detail_resp = self.client.get(
            reverse("api_product_detail", kwargs={"slug": self.keyboard.slug})
        )
        self.assertEqual(detail_resp.status_code, 200)
        self.assertEqual(detail_resp.json()["price"], "120.00")
        self.assertEqual(detail_resp.json()["currency"], "INR")

    def test_currency_filter_formats_inr_with_indian_grouping(self):
        self.assertEqual(currency(Decimal("4999.00")), "₹4,999")
        self.assertEqual(currency(Decimal("129999.50")), "₹1,29,999.50")

    def test_display_image_url_prefers_real_photo_then_svg_fallback(self):
        photo_product = Product.objects.create(
            category=self.electronics,
            name="Real Photo Keyboard",
            sku="EL-KB-075",
            price=Decimal("4999.00"),
            stock=5,
        )
        self.assertEqual(photo_product.display_image_url, "/static/images/EL-KB-075.jpg")
        self.assertEqual(self.keyboard.display_image_url, "/static/images/default-product.svg")

    def test_seed_store_command_is_idempotent(self):
        call_command("seed_store")
        count_after_first = Product.objects.count()
        call_command("seed_store")
        self.assertEqual(Product.objects.count(), count_after_first)
