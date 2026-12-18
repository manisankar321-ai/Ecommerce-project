import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from orders.models import Order
from store.models import Category, Product

User = get_user_model()


class CartAndOrderFlowTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Electronics")
        self.product = Product.objects.create(
            category=self.category,
            name="Studio Mic",
            sku="SKU-MIC-1",
            price=Decimal("75.00"),
            stock=5,
            is_active=True,
        )

    def test_full_cart_and_checkout_flow_decrements_stock(self):
        add_resp = self.client.post(
            reverse("orders:cart_add", kwargs={"product_id": self.product.pk}),
            {"quantity": 2},
            follow=True,
        )
        self.assertEqual(add_resp.status_code, 200)

        cart_resp = self.client.get(reverse("orders:cart_detail"))
        self.assertContains(cart_resp, "Studio Mic")
        self.assertContains(cart_resp, "₹150")

        checkout_resp = self.client.post(
            reverse("orders:checkout"),
            {
                "customer_name": "Ada Lovelace",
                "customer_email": "ada@example.com",
                "shipping_address": "10 Analytical Engine Way",
            },
            follow=True,
        )
        self.assertEqual(checkout_resp.status_code, 200)
        self.assertEqual(Order.objects.count(), 1)

        order = Order.objects.first()
        self.assertEqual(order.total_amount, Decimal("150.00"))
        self.assertContains(checkout_resp, order.order_number)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)

        # Cart should now be empty
        empty_cart = self.client.get(reverse("api_cart_detail")).json()
        self.assertEqual(empty_cart["total_items"], 0)

    def test_cannot_add_more_than_available_stock(self):
        self.client.post(
            reverse("orders:cart_add", kwargs={"product_id": self.product.pk}),
            {"quantity": 99},
        )
        cart_data = self.client.get(reverse("api_cart_detail")).json()
        self.assertEqual(cart_data["total_items"], 0)

    def test_json_api_cart_and_order_lifecycle(self):
        add_resp = self.client.post(
            reverse("api_cart_add_item"),
            data=json.dumps({"product_id": self.product.pk, "quantity": 2}),
            content_type="application/json",
        )
        self.assertEqual(add_resp.status_code, 201)
        cart_payload = add_resp.json()
        self.assertEqual(cart_payload["total_items"], 2)
        item_id = cart_payload["items"][0]["id"]

        patch_resp = self.client.patch(
            reverse("api_cart_modify_item", kwargs={"item_id": item_id}),
            data=json.dumps({"quantity": 3}),
            content_type="application/json",
        )
        self.assertEqual(patch_resp.status_code, 200)
        self.assertEqual(patch_resp.json()["subtotal"], "225.00")

        order_resp = self.client.post(
            reverse("api_orders"),
            data=json.dumps(
                {
                    "customer_name": "Grace Hopper",
                    "customer_email": "grace@example.com",
                    "shipping_address": "1 Compiler Blvd",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(order_resp.status_code, 201)
        order_data = order_resp.json()
        self.assertEqual(order_data["total_amount"], "225.00")

        detail_resp = self.client.get(
            reverse("api_order_detail", kwargs={"order_number": order_data["order_number"]})
        )
        self.assertEqual(detail_resp.status_code, 200)

    def test_order_privacy_prevents_viewing_other_users_orders(self):
        owner = User.objects.create_user(username="owner", password="Password123!")
        other = User.objects.create_user(username="other", password="Password123!")
        order = Order.objects.create(
            user=owner,
            customer_name="Owner",
            customer_email="owner@example.com",
            shipping_address="Secret St",
            total_amount=Decimal("50.00"),
        )

        self.client.force_login(other)
        resp = self.client.get(
            reverse("orders:order_detail", kwargs={"order_number": order.order_number})
        )
        self.assertEqual(resp.status_code, 404)

        self.client.force_login(owner)
        owner_resp = self.client.get(
            reverse("orders:order_detail", kwargs={"order_number": order.order_number})
        )
        self.assertEqual(owner_resp.status_code, 200)
