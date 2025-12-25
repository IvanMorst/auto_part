from django.contrib import admin
from django.utils.safestring import mark_safe

from .models import Category, Product, ProductImage, CarBrand, CarModel


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3
    fields = ['image', 'alt_text', 'is_main', 'order']
    readonly_fields = ['preview']

    def preview(self, obj):
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" style="max-height: 100px;" />')
        return "Нет изображения"

    preview.short_description = 'Предпросмотр'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'article', 'category', 'price', 'stock', 'available', 'created', 'image_preview']
    list_filter = ['available', 'created', 'category', 'compatible_cars']
    list_editable = ['price', 'stock', 'available']
    search_fields = ['name', 'article', 'description']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline]
    filter_horizontal = ['compatible_cars']
    readonly_fields = ['created', 'updated', 'main_image_preview']

    def image_preview(self, obj):
        main_img = obj.main_image
        if main_img:
            return mark_safe(f'<img src="{main_img.url}" style="max-height: 50px;" />')
        return "—"

    image_preview.short_description = 'Изображение'

    def main_image_preview(self, obj):
        main_img = obj.main_image
        if main_img:
            return mark_safe(f'<img src="{main_img.url}" style="max-height: 200px;" />')
        return "Нет изображения"

    main_image_preview.short_description = 'Главное изображение'
# УБЕДИТЕСЬ, ЧТО НЕТ ДУБЛИРУЮЩЕЙ РЕГИСТРАЦИИ!
# НЕ ДОЛЖНО БЫТЬ ЕЩЕ ОДНОЙ СТРОКИ @admin.register(Product) ИЛИ admin.site.register(Product)

@admin.register(CarBrand)
class CarBrandAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(CarModel)
class CarModelAdmin(admin.ModelAdmin):
    list_display = ['brand', 'name', 'production_years']
    list_filter = ['brand']
    search_fields = ['name', 'brand__name']

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'is_main', 'order']
    list_filter = ['product', 'is_main']
    list_editable = ['is_main', 'order']