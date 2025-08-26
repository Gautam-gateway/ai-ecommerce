from django.contrib import admin
from .models import Order, OrderItem

# This allows you to see order items directly within the order view
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('product', 'quantity', 'price') # Make items read-only here
    extra = 0

# This customizes how the Order list is displayed
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['user__email', 'id']
    inlines = [OrderItemInline]

admin.site.register(Order, OrderAdmin)