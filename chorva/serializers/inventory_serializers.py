# chorva/serializers/inventory_serializers.py

from rest_framework import serializers
from chorva.models import (
    Mahsulot, PriceList, PriceEntry, InventoryItem, StockMovement
)

# --- YANGI KOD QO'SHILDI ---

class CustomerMilkSerializer(serializers.Serializer):
    kontragent_id = serializers.IntegerField()
    liters = serializers.DecimalField(max_digits=7, decimal_places=2)

class EmployeeMilkSerializer(serializers.Serializer):
    employee_id = serializers.IntegerField()
    liters = serializers.DecimalField(max_digits=7, decimal_places=2)

class MilkDailyCaptureSerializer(serializers.Serializer):
    sana = serializers.DateField()
    ertalab = serializers.DecimalField(max_digits=7, decimal_places=2, required=False, default=0)
    kechki = serializers.DecimalField(max_digits=7, decimal_places=2, required=False, default=0)
    calves = serializers.DecimalField(max_digits=7, decimal_places=2, required=False, default=0)
    internal = serializers.DecimalField(max_digits=7, decimal_places=2, required=False, default=0)
    kassa_id = serializers.IntegerField(required=True)
    customers = CustomerMilkSerializer(many=True, required=False, default=[])
    employees = EmployeeMilkSerializer(many=True, required=False, default=[])

# --- MAVJUD KOD ---

class MahsulotSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mahsulot
        fields = '__all__'

class PriceListSerializer(serializers.ModelSerializer):
    class Meta:
        model = PriceList
        fields = "__all__"

class PriceEntrySerializer(serializers.ModelSerializer):
    item = PriceListSerializer(read_only=True)
    item_id = serializers.PrimaryKeyRelatedField(queryset=PriceList.objects.all(), source="item", write_only=True)
    class Meta:
        model = PriceEntry
        fields = ("id","item","item_id","valid_from","price")

class InventoryItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InventoryItem
        fields = "__all__"

class StockMovementSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockMovement
        fields = "__all__"

