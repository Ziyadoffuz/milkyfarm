# chorva/admin/hr_admin.py

from django.contrib import admin
from chorva.models import (
    Employee, BonusAccrual, EmployeeTxn, EmployeeBalance
)

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "full_name", "position", "start_date",
        "base_salary", "bonus_per_month", "bonus_cycle_months", "is_active"
    )
    list_filter = ("is_active", "bonus_cycle_months")
    search_fields = ("full_name", "position")
    date_hierarchy = "start_date"
    ordering = ("full_name",)

@admin.register(BonusAccrual)
class BonusAccrualAdmin(admin.ModelAdmin):
    list_display = ("employee", "year", "month", "amount", "paid")
    list_filter = ("year", "month", "paid")
    search_fields = ("employee__full_name",)
    ordering = ("-year", "-month")

@admin.register(EmployeeTxn)
class EmployeeTxnAdmin(admin.ModelAdmin):
    list_display = (
        "date", "employee", "type", "quantity", "unit",
        "amount", "price_item", "price_applied", "notes"
    )
    list_filter = ("type", "price_item__item_type")
    search_fields = ("employee__full_name", "notes")
    date_hierarchy = "date"
    ordering = ("-date", "-id")
    autocomplete_fields = ("employee", "price_item")

@admin.register(EmployeeBalance)
class EmployeeBalanceAdmin(admin.ModelAdmin):
    list_display = (
        "employee", "year", "month",
        "base_salary", "bonus_paid", "previous_balance",
        "cash_received", "milk_taken_amt", "product_taken_amt",
        "closing_balance", "status"
    )
    list_filter = ("year", "month", "status")
    search_fields = ("employee__full_name",)
    ordering = ("-year", "-month")
    readonly_fields = ("closing_balance",)
    date_hierarchy = "created_at"
