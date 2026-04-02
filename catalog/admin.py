from django.contrib import admin
from .models import Catalog, Product


@admin.register(Catalog)
class CatalogAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'catalog', 'price', 'is_active', 'stock')
    list_filter = ('is_active', 'catalog')
    search_fields = ('name', 'description')
