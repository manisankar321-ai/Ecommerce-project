from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("accounts.urls")),
    path("orders/", include("orders.urls")),
    path("api/", include("store.api_urls")),
    path("api/", include("orders.api_urls")),
    path("", include("store.urls")),
]
