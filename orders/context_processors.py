from .services import get_or_create_cart


def cart_summary(request):
    """Expose current cart item count to all templates."""
    if not hasattr(request, "session"):
        return {"cart_item_count": 0}
    cart = get_or_create_cart(request)
    return {"cart_item_count": cart.total_items}

