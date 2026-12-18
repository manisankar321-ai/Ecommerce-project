import json

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET, require_http_methods

from store.models import Product

from .models import Cart, Order
from .services import (
    CartError,
    add_to_cart,
    create_order_from_cart,
    get_or_create_cart,
    update_cart_item,
)
from .views import _can_view_order, _remember_order_in_session


def _parse_json_body(request) -> tuple[dict | None, JsonResponse | None]:
    try:
        data = json.loads(request.body.decode("utf-8") or "{}")
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, JsonResponse({"error": "Invalid JSON body."}, status=400)
    if not isinstance(data, dict):
        return None, JsonResponse({"error": "JSON payload must be an object."}, status=400)
    return data, None


def serialize_cart(cart: Cart) -> dict:
    """Convert a Cart and its items into a JSON-serializable dictionary."""
    items = list(cart.items.select_related("product").all())
    return {
        "id": cart.pk,
        "total_items": sum(item.quantity for item in items),
        "subtotal": str(cart.subtotal),
        "currency": settings.CURRENCY_CODE,
        "currency_symbol": settings.CURRENCY_SYMBOL,
        "items": [
            {
                "id": item.pk,
                "product_id": item.product_id,
                "product_name": item.product.name,
                "product_slug": item.product.slug,
                "unit_price": str(item.product.price),
                "quantity": item.quantity,
                "line_total": str(item.line_total),
                "available_stock": item.product.stock,
            }
            for item in items
        ],
    }


def serialize_order(order: Order) -> dict:
    """Convert an Order and its line items into a JSON-serializable dictionary."""
    return {
        "order_number": order.order_number,
        "status": order.status,
        "customer_name": order.customer_name,
        "customer_email": order.customer_email,
        "shipping_address": order.shipping_address,
        "total_amount": str(order.total_amount),
        "currency": settings.CURRENCY_CODE,
        "currency_symbol": settings.CURRENCY_SYMBOL,
        "created_at": order.created_at.isoformat(),
        "items": [
            {
                "product_id": item.product_id,
                "product_name": item.product_name,
                "unit_price": str(item.unit_price),
                "quantity": item.quantity,
                "line_total": str(item.line_total),
            }
            for item in order.items.all()
        ],
    }


@require_GET
def api_cart_detail(request):
    """Return the current session/user cart as JSON."""
    cart = get_or_create_cart(request)
    return JsonResponse(serialize_cart(cart))


@require_http_methods(["POST"])
def api_cart_add_item(request):
    """Add a product to the current cart via JSON payload."""
    data, error = _parse_json_body(request)
    if error:
        return error

    product_id = data.get("product_id")
    quantity = data.get("quantity", 1)
    if not isinstance(product_id, int) or not isinstance(quantity, int):
        return JsonResponse(
            {"error": "product_id and quantity must be integers."},
            status=400,
        )

    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = get_or_create_cart(request)
    try:
        add_to_cart(cart, product, quantity=quantity)
    except CartError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    return JsonResponse(serialize_cart(cart), status=201)


@require_http_methods(["PATCH", "DELETE"])
def api_cart_modify_item(request, item_id: int):
    """Update quantity (PATCH) or remove (DELETE) a cart line item."""
    cart = get_or_create_cart(request)

    if request.method == "DELETE":
        try:
            update_cart_item(cart, item_id, 0)
        except CartError as exc:
            return JsonResponse({"error": str(exc)}, status=404)
        return JsonResponse(serialize_cart(cart))

    data, error = _parse_json_body(request)
    if error:
        return error

    quantity = data.get("quantity")
    if not isinstance(quantity, int):
        return JsonResponse({"error": "quantity must be an integer."}, status=400)

    try:
        update_cart_item(cart, item_id, quantity)
    except CartError as exc:
        status_code = 404 if "not found" in str(exc).lower() else 400
        return JsonResponse({"error": str(exc)}, status=status_code)

    return JsonResponse(serialize_cart(cart))


@require_http_methods(["GET", "POST"])
def api_orders(request):
    """List authenticated user's orders (GET) or create an order from cart (POST)."""
    if request.method == "GET":
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Authentication required."}, status=401)
        orders = (
            Order.objects.filter(user=request.user)
            .prefetch_related("items")
            .order_by("-created_at")
        )
        return JsonResponse({"results": [serialize_order(o) for o in orders]})

    data, error = _parse_json_body(request)
    if error:
        return error

    customer_name = (data.get("customer_name") or "").strip()
    customer_email = (data.get("customer_email") or "").strip()
    shipping_address = (data.get("shipping_address") or "").strip()
    if not customer_name or not customer_email or not shipping_address:
        return JsonResponse(
            {
                "error": "customer_name, customer_email, and shipping_address are required."
            },
            status=400,
        )

    cart = get_or_create_cart(request)
    try:
        order = create_order_from_cart(
            cart,
            customer_name=customer_name,
            customer_email=customer_email,
            shipping_address=shipping_address,
            user=request.user,
        )
    except CartError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    _remember_order_in_session(request, order.order_number)
    order = Order.objects.prefetch_related("items").get(pk=order.pk)
    return JsonResponse(serialize_order(order), status=201)


@require_GET
def api_order_detail(request, order_number: str):
    """Return a single order as JSON if the requester owns it or placed it in session."""
    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        order_number=order_number,
    )
    if not _can_view_order(request, order):
        return JsonResponse({"error": "Order not found."}, status=404)
    return JsonResponse(serialize_order(order))

