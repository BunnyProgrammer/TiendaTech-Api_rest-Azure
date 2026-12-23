from django.contrib import admin
from api_app.models import Producto


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['id', 'nombre', 'precio', 'stock']
    search_fields = ['nombre']
