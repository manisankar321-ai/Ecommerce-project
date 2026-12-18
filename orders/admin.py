from django.contrib import admin

from .models import Cart, CartItem, Order, OrderItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ("added_at",)


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "session_key", "total_items", "subtotal", "updated_at")
    inlines = [CartItemInline]
    readonly_fields = ("created_at", "updated_at")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "product_name", "unit_price", "quantity")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "customer_name", "customer_email", "status", "total_amount", "created_at")
    list_filter = ("status", "created_at")
    list_editable = ("status",)
    search_fields = ("order_number", "customer_name", "customer_email")
    readonly_fields = ("order_number", "total_amount", "created_at", "updated_at")
    inlines = [OrderItemInline]
