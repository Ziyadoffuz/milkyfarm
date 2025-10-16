# chorva/admin/animal_admin.py

from django.contrib import admin
from chorva.models import (
    AnimalGroup, Animal, WeightRecord, FeedingRecord,
    BreedingRecord, HealthRecord, MilkYield, CalvingRecord
)

@admin.register(AnimalGroup)
class AnimalGroupAdmin(admin.ModelAdmin):
    search_fields = ('name',)

@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = ('tag_number', 'name', 'status', 'gender', 'breed', 'is_active')
    list_filter = ('status', 'gender', 'breed', 'is_active', 'groups')
    search_fields = ('tag_number', 'name')
    filter_horizontal = ('groups',)

@admin.register(WeightRecord)
class WeightRecordAdmin(admin.ModelAdmin):
    list_display = ('animal', 'date', 'weight_kg')
    autocomplete_fields = ['animal']

@admin.register(FeedingRecord)
class FeedingRecordAdmin(admin.ModelAdmin):
    list_display = ('animal', 'date', 'ration_type', 'amount_kg')
    autocomplete_fields = ['animal']

@admin.register(BreedingRecord)
class BreedingRecordAdmin(admin.ModelAdmin):
    list_display = ('cow', 'insemination_date', 'bull', 'is_successful')
    autocomplete_fields = ['cow', 'bull']

@admin.register(HealthRecord)
class HealthRecordAdmin(admin.ModelAdmin):
    list_display = ('animal', 'event_type', 'event_date', 'veterinarian')
    autocomplete_fields = ['animal']

@admin.register(MilkYield)
class MilkYieldAdmin(admin.ModelAdmin):
    list_display = ('cow', 'yield_date', 'amount_liters')
    autocomplete_fields = ['cow']
    search_fields = ('cow__tag_number', 'cow__name')
    list_filter = ('yield_date',)
    date_hierarchy = 'yield_date'

@admin.register(CalvingRecord)
class CalvingRecordAdmin(admin.ModelAdmin):
    list_display = ('cow', 'calving_date', 'calf')
    autocomplete_fields = ['cow', 'calf']
