from django.urls import path

from . import api_views

urlpatterns = [
    path("health/", api_views.health_check, name="api_health"),
    path("products/", api_views.api_product_list, name="api_product_list"),
    path("products/<slug:slug>/", api_views.api_product_detail, name="api_product_detail"),
]

