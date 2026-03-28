from django.contrib import admin
from .models import Restaurant, MenuItem, Order, OrderItem


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('restaurant_id', 'name', 'address')
    search_fields = ('name',)


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ('item_id', 'name', 'restaurant', 'price')
    search_fields = ('name',)
    list_filter = ('restaurant',)


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0  # no empty extra rows


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'user', 'restaurant', 'total_amount', 'status', 'created_at')
    list_filter = ('status', 'restaurant')
    search_fields = ('user__username',)
    inlines = [OrderItemInline]  # order items directly inside order page


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'item', 'quantity')
    list_filter = ('item__restaurant',)