from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Category, Product


SORT_OPTIONS = {
    "newest": "-created_at",
    "price_asc": "price",
    "price_desc": "-price",
    "name": "name",
}


def filter_products(queryset, *, category_slug: str = "", query: str = "", sort_key: str = "newest"):
    """Apply category, search query, and sort filters to a Product queryset."""
    if category_slug:
        queryset = queryset.filter(category__slug=category_slug)
    if query:
        queryset = queryset.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(sku__icontains=query)
        )
    order_by = SORT_OPTIONS.get(sort_key, "-created_at")
    return queryset.order_by(order_by, "id")


def product_list(request):
    """Render the storefront catalog with category filters, search, and pagination."""
    category_slug = request.GET.get("category", "").strip()
    query = request.GET.get("q", "").strip()
    sort_key = request.GET.get("sort", "newest").strip()

    products_qs = Product.objects.filter(is_active=True).select_related("category")
    products_qs = filter_products(
        products_qs,
        category_slug=category_slug,
        query=query,
        sort_key=sort_key,
    )

    paginator = Paginator(products_qs, 24)
    page_obj = paginator.get_page(request.GET.get("page"))

    categories = Category.objects.all()
    active_category = (
        categories.filter(slug=category_slug).first() if category_slug else None
    )

    return render(
        request,
        "store/product_list.html",
        {
            "page_obj": page_obj,
            "categories": categories,
            "active_category": active_category,
            "query": query,
            "sort_key": sort_key,
        },
    )


def product_detail(request, slug: str):
    """Render a single active product page."""
    product = get_object_or_404(
        Product.objects.select_related("category"),
        slug=slug,
        is_active=True,
    )
    related_products = (
        Product.objects.filter(category=product.category, is_active=True)
        .exclude(pk=product.pk)
        .select_related("category")[:4]
    )
    return render(
        request,
        "store/product_detail.html",
        {
            "product": product,
            "related_products": related_products,
        },
    )
