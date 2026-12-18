from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from store.models import Product

from .forms import CheckoutForm
from .models import Order
from .services import (
    CartError,
    add_to_cart,
    create_order_from_cart,
    get_or_create_cart,
    update_cart_item,
)


def _safe_redirect_url(request, fallback_url: str) -> str:
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return fallback_url


def _can_view_order(request, order: Order) -> bool:
    if request.user.is_authenticated and (
        request.user.is_staff or order.user_id == request.user.pk
    ):
        return True
    recent = request.session.get("recent_order_numbers", [])
    return order.order_number in recent


def _remember_order_in_session(request, order_number: str) -> None:
    recent = list(request.session.get("recent_order_numbers", []))
    if order_number not in recent:
        recent.append(order_number)
        request.session["recent_order_numbers"] = recent[-20:]


def cart_detail(request):
    """Display the current shopping cart and line items."""
    cart = get_or_create_cart(request)
    items = cart.items.select_related("product", "product__category").all()
    return render(
        request,
        "orders/cart_detail.html",
        {
            "cart": cart,
            "items": items,
        },
    )


@require_POST
def cart_add(request, product_id: int):
    """Add a product to the shopping cart."""
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = get_or_create_cart(request)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    try:
        add_to_cart(cart, product, quantity=quantity)
        messages.success(request, f"Added {product.name} to your cart.")
    except CartError as exc:
        messages.error(request, str(exc))

    return redirect(_safe_redirect_url(request, product.get_absolute_url()))


@require_POST
def cart_update(request, item_id: int):
    """Update quantity of an existing cart line item."""
    cart = get_or_create_cart(request)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        messages.error(request, "Invalid quantity provided.")
        return redirect("orders:cart_detail")

    try:
        updated = update_cart_item(cart, item_id, quantity)
        if updated is None:
            messages.info(request, "Item removed from your cart.")
        else:
            messages.success(request, f"Updated quantity for {updated.product.name}.")
    except CartError as exc:
        messages.error(request, str(exc))

    return redirect("orders:cart_detail")


@require_POST
def cart_remove(request, item_id: int):
    """Remove an item from the shopping cart."""
    cart = get_or_create_cart(request)
    try:
        update_cart_item(cart, item_id, 0)
        messages.info(request, "Item removed from your cart.")
    except CartError as exc:
        messages.error(request, str(exc))
    return redirect("orders:cart_detail")


def checkout(request):
    """Display checkout summary and place an order from the current cart."""
    cart = get_or_create_cart(request)
    items = list(cart.items.select_related("product").all())
    if not items:
        messages.info(request, "Your cart is empty. Add items before checking out.")
        return redirect("store:product_list")

    initial = {}
    if request.user.is_authenticated:
        full_name = request.user.get_full_name().strip() or request.user.username
        initial = {
            "customer_name": full_name,
            "customer_email": request.user.email,
            "shipping_address": request.user.shipping_address,
        }

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                order = create_order_from_cart(
                    cart,
                    customer_name=form.cleaned_data["customer_name"],
                    customer_email=form.cleaned_data["customer_email"],
                    shipping_address=form.cleaned_data["shipping_address"],
                    user=request.user,
                )
            except CartError as exc:
                messages.error(request, str(exc))
            else:
                _remember_order_in_session(request, order.order_number)
                messages.success(
                    request,
                    f"Order {order.order_number} placed successfully!",
                )
                return redirect("orders:order_detail", order_number=order.order_number)
    else:
        form = CheckoutForm(initial=initial)

    return render(
        request,
        "orders/checkout.html",
        {
            "cart": cart,
            "items": items,
            "form": form,
        },
    )


def order_detail(request, order_number: str):
    """Show confirmation and line-item breakdown for a placed order."""
    order = get_object_or_404(
        Order.objects.prefetch_related("items"),
        order_number=order_number,
    )
    if not _can_view_order(request, order):
        raise Http404("Order not found.")

    return render(request, "orders/order_detail.html", {"order": order})


@login_required
def order_history(request):
    """List orders placed by the currently authenticated user."""
    orders = (
        Order.objects.filter(user=request.user)
        .prefetch_related("items")
        .order_by("-created_at")
    )
    return render(request, "orders/order_history.html", {"orders": orders})
