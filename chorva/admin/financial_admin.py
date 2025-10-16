# chorva/admin/financial_admin.py

from django.contrib import admin
from django.db.models import Sum, F, Value
from decimal import Decimal
from django.db.models.functions import Coalesce
from chorva.models import (
    Kassa, Kontragent, Hisob, Qarz, Tranzaksiya, MilkYield,
    DaromadTranzaksiya, XarajatTranzaksiya, OtkazmaTranzaksiya, AuditLog
)

@admin.register(Kassa)
class KassaAdmin(admin.ModelAdmin):
    list_display = ('name', 'current_balance')
    readonly_fields = ('current_balance',)
    search_fields = ['name']

@admin.register(Hisob)
class HisobAdmin(admin.ModelAdmin):
    list_display = ('name', 'hisob_type', 'special_type')
    list_filter = ('hisob_type', 'special_type')
    search_fields = ['name']

class QarzInline(admin.TabularInline):
    model = Qarz
    extra = 0
    fields = ('qarz_type', 'boshlangich_summa', 'remaining_balance', 'status', 'berilgan_sana')
    readonly_fields = ('remaining_balance',)
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False

class TranzaksiyaForKontragentInline(admin.TabularInline):
    model = Tranzaksiya
    extra = 0
    fields = ('sana', 'hisob', 'summa', 'description')
    
    def has_add_permission(self, request, obj=None):
        return False

@admin.register(Kontragent)
class KontragentAdmin(admin.ModelAdmin):
    list_display = ('name', 'kontragent_type', 'qoldiq_qarz', 'jami_sut_miqdori')
    list_filter = ('kontragent_type',)
    search_fields = ('name',)
    readonly_fields = ('qoldiq_qarz', 'jami_sut_miqdori')
    inlines = [QarzInline, TranzaksiyaForKontragentInline]

    @admin.display(description="Qoldiq Qarzdorlik (so'm)")
    def qoldiq_qarz(self, obj):
        qs = Qarz.objects.filter(
            kontragent=obj,
            status__in=[Qarz.QarzStatus.OCHIQ, Qarz.QarzStatus.QISMAN]
        )
        agg = qs.aggregate(
            total_initial=Coalesce(Sum('boshlangich_summa'), Decimal('0')),
            total_paid=Coalesce(Sum('tranzaksiyalar__summa'), Decimal('0')),
        )
        remaining = (agg['total_initial'] or Decimal('0')) - (agg['total_paid'] or Decimal('0'))
        return f"{int(remaining):,}".replace(",", " ")

    @admin.display(description="Jami Olgan Suti (L)")
    def jami_sut_miqdori(self, obj):
        if obj.kontragent_type == Kontragent.KontragentType.MIJOZ:
            total_milk = MilkYield.objects.filter(customer=obj).aggregate(
                total=Coalesce(Sum('amount_liters'), Decimal('0'))
            )['total']
            return total_milk
        return "-"

@admin.register(Qarz)
class QarzAdmin(admin.ModelAdmin):
    list_display = ('kontragent', 'qarz_type', 'boshlangich_summa', 'paid_amount', 'remaining_balance', 'status')
    list_filter = ('status', 'qarz_type')
    readonly_fields = ('paid_amount', 'remaining_balance')
    search_fields = ('kontragent__name', 'description')
    autocomplete_fields = ('kontragent','milk_yield')

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('kontragent','milk_yield')

class TranzaksiyaBaseAdmin(admin.ModelAdmin):
    list_display = ('sana', 'hisob', 'summa', 'description', 'from_kassa', 'to_kassa', 'kontragent')
    list_filter = ('sana', 'hisob', 'from_kassa', 'to_kassa')
    search_fields = ('description', 'kontragent__name')
    autocomplete_fields = ('kontragent', 'animal', 'tegishli_qarz')

@admin.register(DaromadTranzaksiya)
class DaromadAdmin(TranzaksiyaBaseAdmin):
    fields = ('sana', 'to_kassa', 'hisob', 'summa', 'description', 'kontragent', 'animal', 'tegishli_qarz')
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(hisob__hisob_type='daromad')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "hisob":
            kwargs["queryset"] = Hisob.objects.filter(hisob_type='daromad')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

@admin.register(XarajatTranzaksiya)
class XarajatAdmin(TranzaksiyaBaseAdmin):
    fields = ('sana', 'from_kassa', 'hisob', 'summa', 'description', 'kontragent', 'animal', 'tegishli_qarz')
    
    def get_queryset(self, request):
        return super().get_queryset(request).filter(hisob__hisob_type='xarajat')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "hisob":
            kwargs["queryset"] = Hisob.objects.filter(hisob_type='xarajat')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

@admin.register(OtkazmaTranzaksiya)
class OtkazmaAdmin(TranzaksiyaBaseAdmin):
    fields = ('sana', 'from_kassa', 'to_kassa', 'summa', 'description')

    def get_queryset(self, request):
        return super().get_queryset(request).filter(hisob__hisob_type='transfer')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "hisob":
            kwargs["queryset"] = Hisob.objects.filter(hisob_type='transfer')
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("timestamp", "user", "model_name", "object_id", "action", "batch_id")
    list_filter  = ("model_name", "action")
    search_fields = ("object_id", "batch_id", "request_id")
    ordering = ("-timestamp",)
