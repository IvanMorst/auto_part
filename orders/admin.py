from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    raw_id_fields = ['product']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'first_name', 'last_name', 'email',
                    'city', 'status', 'paid', 'created', 'total_items', 'get_total_cost']
    list_filter = ['paid', 'status', 'created', 'updated']
    list_editable = ['status', 'paid']
    search_fields = ['first_name', 'last_name', 'email', 'id']
    inlines = [OrderItemInline]
    readonly_fields = ['created', 'updated']

    def total_items(self, obj):
        return obj.total_items

    total_items.short_description = 'Товаров'

    def get_total_cost(self, obj):
        return f"{obj.get_total_cost()} руб."

    get_total_cost.short_description = 'Сумма'