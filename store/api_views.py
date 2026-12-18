from django.conf import settings
from django.core.paginator import Paginator
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_GET

from .models import Category, Product
from .views import filter_products


def serialize_product(product: Product) -> dict:
    """Convert a Product instance into a JSON-serializable dictionary."""
    return {
        "id": product.pk,
        "name": product.name,
        "slug": product.slug,
        "sku": product.sku,
        "description": product.description,
        "price": str(product.price),
        "currency": settings.CURRENCY_CODE,
        "currency_symbol": settings.CURRENCY_SYMBOL,
        "stock": product.stock,
        "in_stock": product.in_stock,
        "image_url": product.image_url,
        "category": {
            "id": product.category.pk,
            "name": product.category.name,
            "slug": product.category.slug,
        },
        "url": product.get_absolute_url(),
        "created_at": product.created_at.isoformat(),
    }


@require_GET
def health_check(request):
    """Return service and database readiness status."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return JsonResponse({"status": "ok", "database": "ok"})


@require_GET
def api_product_list(request):
    """Return paginated, filterable active catalog products and categories as JSON."""
    category_slug = request.GET.get("category", "").strip()
    query = request.GET.get("q", "").strip()
    sort_key = request.GET.get("sort", "newest").strip()

    try:
        page_size = min(max(int(request.GET.get("page_size", 12)), 1), 50)
    except ValueError:
        page_size = 12

    products_qs = Product.objects.filter(is_active=True).select_related("category")
    products_qs = filter_products(
        products_qs,
        category_slug=category_slug,
        query=query,
        sort_key=sort_key,
    )

    paginator = Paginator(products_qs, page_size)
    page_obj = paginator.get_page(request.GET.get("page", 1))

    categories = [
        {"id": c.pk, "name": c.name, "slug": c.slug}
        for c in Category.objects.all()
    ]

    return JsonResponse(
        {
            "count": paginator.count,
            "num_pages": paginator.num_pages,
            "page": page_obj.number,
            "categories": categories,
            "results": [serialize_product(p) for p in page_obj.object_list],
        }
    )


@require_GET
def api_product_detail(request, slug: str):
    """Return a single active product as JSON."""
    product = get_object_or_404(
        Product.objects.select_related("category"),
        slug=slug,
        is_active=True,
    )
    return JsonResponse(serialize_product(product))

