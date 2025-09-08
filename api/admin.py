from django.contrib import admin
from django.contrib.auth.models import User as AuthUser
from django.contrib.auth.admin import UserAdmin as AuthUserAdmin
from .models import User, Address, Category, Product, Order, OrderItem, Payment, Cart, CartItem, Review
# main project urls.py
from django.urls import path
# Search box


class AddressAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'address_line', 'city',
                    'state', 'postal_code', 'country', 'is_default')
    search_fields = ('user__name', 'address_line', 'city',
                     'state', 'postal_code', 'country')
    list_filter = ('country', 'is_default', 'created_at')


class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'phone', 'created_at')
    search_fields = ('name', 'email')
    list_filter = ('created_at',)
    ordering = ('-created_at',)


class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'category', 'price', 'stock')
    list_filter = ('category', 'created_at')
    search_fields = ('name', 'category__name')


class CategoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1  # how many empty slots to show


class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'id')
    inlines = [OrderItemInline]  # Show related OrderItems
    list_editable = ('user',)
    actions = ['mark_as_shipped']

    def mark_as_shipped(self, request, queryset):
        updated = queryset.update(status='shipped')
        self.message_user(request, f"{updated} orders marked as shipped")
    mark_as_shipped.short_description = "Mark selected orders as shipped"


# Use built-in User admin
admin.site.register(Product, ProductAdmin)
admin.site.register(Category, CategoryAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(Payment)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Review)  # Simple registration
admin.site.register(User, UserAdmin)
admin.site.register(Address, AddressAdmin)
