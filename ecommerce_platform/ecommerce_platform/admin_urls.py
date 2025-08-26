# ecommerce_platform/ecommerce_platform/admin_urls.py

from django.urls import path, include

urlpatterns = [
    # This file now acts as the central router for your admin API.
    path('', include('products.admin_urls')),
    path('', include('orders.admin_urls')),
    path('', include('users.admin_urls')),
    path('', include('chat.admin_urls')),
]