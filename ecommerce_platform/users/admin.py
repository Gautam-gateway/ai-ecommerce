from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

# Customize the display for your CustomUser model
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    # Fields to display in the user list
    list_display = ('email', 'username', 'is_staff', 'date_joined')
    # Fields to search by
    search_fields = ('email', 'username')

    # This is needed because you changed the USERNAME_FIELD
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('phone', 'address')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('phone', 'address')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)