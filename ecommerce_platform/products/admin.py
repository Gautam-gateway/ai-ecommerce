from django.contrib import admin
from .models import Product, Category

# Simple registration for Product and Category
admin.site.register(Product)
admin.site.register(Category)