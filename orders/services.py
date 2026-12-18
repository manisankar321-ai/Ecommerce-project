from decimal import Decimal

from django.db import transaction
from django.db.models import F

from store.models import Product

from .models import Cart, CartItem, Order, OrderItem


class CartError(ValueError):
    """Domain validation error for cart and checkout operations."""


def _ensure_session_key(request) -> str:
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def get_or_create_cart(request) -> Cart:
    """Return the active Cart for the current user or session, merging guest items on login."""
    session_key = _ensure_session_key(request)
    if request.user.is_authenticated:
        user_cart, _ = Cart.objects.get_or_create(user=request.user)
        guest_cart_id = request.session.pop("guest_cart_id", None)
        guest_cart = None
        if guest_cart_id:
            guest_cart = (
                Cart.objects.filter(pk=guest_cart_id, user__isnull=True)
                .prefetch_related("items__product")
                .first()
            )
        if guest_cart is None:
            guest_cart = (
                Cart.objects.filter(session_key=session_key, user__isnull=True)
                .prefetch_related("items__product")
                .first()
            )
        if guest_cart and guest_cart.pk != user_cart.pk:
            for guest_item in guest_cart.items.all():
                existing = CartItem.objects.filter(
                    cart=user_cart, product=guest_item.product
                ).first()
                desired_qty = guest_item.quantity + (existing.quantity if existing else 0)
                capped_qty = min(desired_qty, guest_item.product.stock)
                if capped_qty > 0:
                    if existing:
                        existing.quantity = capped_qty
                        existing.save(update_fields=["quantity"])
                    else:
                        CartItem.objects.create(
                            cart=user_cart,
                            product=guest_item.product,
                            quantity=capped_qty,
                        )
            guest_cart.delete()
        return user_cart

    cart, _ = Cart.objects.get_or_create(session_key=session_key, user=None)
    if request.session.get("guest_cart_id") != cart.pk:
        request.session["guest_cart_id"] = cart.pk
    return cart


def add_to_cart(cart: Cart, product: Product, quantity: int = 1) -> CartItem:
    """Add a product to the cart or increment its quantity after stock validation."""
    if quantity < 1:
        raise CartError("Quantity must be at least 1.")
    if not product.is_active:
        raise CartError(f"{product.name} is currently unavailable.")

    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={"quantity": quantity},
    )
    new_quantity = quantity if created else item.quantity + quantity
    if new_quantity > product.stock:
        if created:
            item.delete()
        raise CartError(
            f"Only {product.stock} unit(s) of {product.name} available in stock."
        )
    if not created:
        item.quantity = new_quantity
        item.save(update_fields=["quantity"])
    return item


def update_cart_item(cart: Cart, item_id: int, quantity: int) -> CartItem | None:
    """Update a cart item's quantity, or remove it if quantity <= 0."""
    item = CartItem.objects.select_related("product").filter(cart=cart, pk=item_id).first()
    if item is None:
        raise CartError("Cart item not found.")

    if quantity <= 0:
        item.delete()
        return None

    if not item.product.is_active:
        raise CartError(f"{item.product.name} is no longer available.")
    if quantity > item.product.stock:
        raise CartError(
            f"Only {item.product.stock} unit(s) of {item.product.name} available in stock."
        )

    item.quantity = quantity
    item.save(update_fields=["quantity"])
    return item


@transaction.atomic
def create_order_from_cart(
    cart: Cart,
    *,
    customer_name: str,
    customer_email: str,
    shipping_address: str,
    user=None,
) -> Order:
    """Atomically convert cart contents into an Order and decrement product stock."""
    cart_items = list(cart.items.select_related("product").order_by("id"))
    if not cart_items:
        raise CartError("Your cart is empty.")

    product_ids = [item.product_id for item in cart_items]
    locked_products = {
        p.pk: p
        for p in Product.objects.select_for_update().filter(pk__in=product_ids)
    }

    total_amount = Decimal("0.00")
    order_items_to_create: list[OrderItem] = []

    for item in cart_items:
        product = locked_products.get(item.product_id)
        if product is None or not product.is_active:
            raise CartError(f"{item.product.name} is no longer available.")
        if item.quantity > product.stock:
            raise CartError(
                f"Insufficient stock for {product.name} (requested {item.quantity}, available {product.stock})."
            )
        total_amount += product.price * item.quantity

    order = Order.objects.create(
        user=user if (user and user.is_authenticated) else None,
        customer_name=customer_name.strip(),
        customer_email=customer_email.strip(),
        shipping_address=shipping_address.strip(),
        total_amount=total_amount.quantize(Decimal("0.01")),
    )

    for item in cart_items:
        product = locked_products[item.product_id]
        order_items_to_create.append(
            OrderItem(
                order=order,
                product=product,
                product_name=product.name,
                unit_price=product.price,
                quantity=item.quantity,
            )
        )
        Product.objects.filter(pk=product.pk).update(stock=F("stock") - item.quantity)

    OrderItem.objects.bulk_create(order_items_to_create)
    cart.items.all().delete()
    return order
