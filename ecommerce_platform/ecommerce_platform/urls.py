from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # The built-in Django admin interface
    path('admin/', admin.site.urls),

    # --- Customer-Facing API Routes ---
    # These URLs are for the main React application that your customers see.
    path('api/auth/', include('users.urls')),
    path('api/', include('products.urls')), # Includes /api/products/ and /api/categories/
    path('api/', include('orders.urls')),    # Includes /api/orders/ and /api/payment/
    path('api/chat/', include('chat.urls')),

    # --- THE FIX IS HERE ---
    # We now have a single, clean entry point for ALL admin-related API calls.
    # This single line points to our new central admin URL hub.
    path('api/admin/', include('ecommerce_platform.admin_urls')),
]

# This is for serving media files (like product images) during development.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)