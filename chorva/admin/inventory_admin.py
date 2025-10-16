# chorva/admin/inventory_admin.py

from django.contrib import admin
from chorva.models import (
    Mahsulot, PriceList, PriceEntry, InventoryItem, StockMovement
)

@admin.register(Mahsulot)
class MahsulotAdmin(admin.ModelAdmin):
    search_fields = ('name',)

@admin.register(PriceList)
class PriceListAdmin(admin.ModelAdmin):
    list_display = ("item_type", "name", "unit", "is_active")
    list_filter = ("item_type", "is_active")
    search_fields = ("name",)
    ordering = ("item_type", "name")

@admin.register(PriceEntry)
class PriceEntryAdmin(admin.ModelAdmin):
    list_display = ("item", "valid_from", "price")
    list_filter = ("item__item_type",)
    search_fields = ("item__name",)
    date_hierarchy = "valid_from"
    ordering = ("-valid_from",)

@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ("name", "unit", "stock", "price_ref")
    list_filter = ("unit",)
    search_fields = ("name",)
    ordering = ("name",)

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("date", "item", "type", "quantity", "unit", "note")
    list_filter = ("type", "item__name")
    search_fields = ("item__name", "note")
    date_hierarchy = "date"
    ordering = ("-date",)
