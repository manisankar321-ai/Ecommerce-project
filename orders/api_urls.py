from django.urls import path

from . import api_views

urlpatterns = [
    path("cart/", api_views.api_cart_detail, name="api_cart_detail"),
    path("cart/items/", api_views.api_cart_add_item, name="api_cart_add_item"),
    path("cart/items/<int:item_id>/", api_views.api_cart_modify_item, name="api_cart_modify_item"),
    path("orders/", api_views.api_orders, name="api_orders"),
    path("orders/<str:order_number>/", api_views.api_order_detail, name="api_order_detail"),
]

