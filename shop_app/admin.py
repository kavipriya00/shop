from django.contrib import admin

# Register your models here.
# from django.contrib import admin
from .models import SellerProfile, BuyerProfile, Category, Product, Cart, CartItem, Order, OrderItem


@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):
    list_display = ['shop_name', 'user', 'phone', 'created_at']
    search_fields = ['shop_name', 'user__username']


@admin.register(BuyerProfile)
class BuyerProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'created_at']
    search_fields = ['user__username']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'seller', 'price', 'stock', 'is_available', 'created_at']
    list_filter = ['is_available', 'category']
    search_fields = ['name', 'seller__shop_name']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'buyer', 'total_amount', 'status', 'created_at']
    list_filter = ['status']
    inlines = [OrderItemInline]


admin.site.register(Cart)
admin.site.register(CartItem)