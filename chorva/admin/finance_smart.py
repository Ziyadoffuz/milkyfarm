# chorva/admin/finance_smart.py
from django.contrib import admin
from django.utils.html import format_html
from chorva.models.financial_models import FinanceRule, RecurringTemplate, SplitPart
from chorva.models import Hisob, Kassa, Kontragent, Tranzaksiya

# --- FinanceRule ---
@admin.register(FinanceRule)
class FinanceRuleAdmin(admin.ModelAdmin):
    list_display = (
        "id", "name", "is_active", "priority",
        "match_text", "counterparty", "set_hisob", "set_kassa", "stop_on_match",
    )
    list_filter = ("is_active", "set_hisob", "set_kassa")
    search_fields = ("name", "match_text", "counterparty__name")
    ordering = ("priority", "id")
    autocomplete_fields = ("counterparty", "set_hisob", "set_kassa")

# --- RecurringTemplate ---
@admin.register(RecurringTemplate)
class RecurringTemplateAdmin(admin.ModelAdmin):
    list_display = (
        "id", "name", "every", "day_of_month", "weekday", "amount",
        "hisob", "kassa", "counterparty", "next_run_at", "preview",
    )
    list_filter = ("every", "hisob")
    search_fields = ("name", "description", "counterparty__name")
    autocomplete_fields = ("hisob", "kassa", "counterparty")

    @admin.display(description="Preview")
    def preview(self, obj: RecurringTemplate):
        meta = []
        if obj.every == "DAILY":
            meta.append("har kuni")
        elif obj.every == "WEEKLY":
            meta.append(f"haftalab (weekday={obj.weekday or '-'})")
        else:
            meta.append(f"oylab (day={obj.day_of_month or 1})")
        return ", ".join(meta)

# --- SplitPart ---
@admin.register(SplitPart)
class SplitPartAdmin(admin.ModelAdmin):
    list_display = ("id", "transaction_link", "hisob", "amount")
    search_fields = ("transaction__description", "hisob__name")
    autocomplete_fields = ("transaction", "hisob")

    @admin.display(description="Tranzaksiya")
    def transaction_link(self, obj: SplitPart):
        tx = obj.transaction
        return format_html(
            '<a href="/admin/chorva/tranzaksiya/{}/change/">#{}</a> — {}',
            tx.pk, tx.pk, tx.description or ""
        )
