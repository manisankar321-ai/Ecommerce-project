from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("", views.order_history, name="order_history"),
    path("cart/", views.cart_detail, name="cart_detail"),
    path("cart/add/<int:product_id>/", views.cart_add, name="cart_add"),
    path("cart/update/<int:item_id>/", views.cart_update, name="cart_update"),
    path("cart/remove/<int:item_id>/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("<str:order_number>/", views.order_detail, name="order_detail"),
]

