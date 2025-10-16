# chorva/serializers/__init__.py

from .animal_serializers import (
    AnimalGroupSerializer, AnimalSerializer, WeightRecordSerializer,
    FeedingRecordSerializer, BreedingRecordSerializer, HealthRecordSerializer,
    MilkYieldSerializer, CalvingRecordSerializer
)

from .financial_serializers import (
    KassaSerializer, KontragentSerializer, HisobSerializer, QarzSerializer,
    TranzaksiyaSerializer, AuditLogSerializer
)

from .inventory_serializers import (
    MahsulotSerializer, PriceListSerializer, PriceEntrySerializer,
    InventoryItemSerializer, StockMovementSerializer,
    # --- XATO TUZATILDI: YANGI SERIALIZER EKSPORT QILINDI ---
    MilkDailyCaptureSerializer
)

from .hr_serializers import (
    EmployeeSerializer, BonusAccrualSerializer, EmployeeTxnSerializer,
    EmployeeBalanceSerializer, PaySalarySerializer
)


__all__ = [
    'AnimalGroupSerializer', 'AnimalSerializer', 'WeightRecordSerializer',
    'FeedingRecordSerializer', 'BreedingRecordSerializer', 'HealthRecordSerializer',
    'MilkYieldSerializer', 'CalvingRecordSerializer',
    'KassaSerializer', 'KontragentSerializer', 'HisobSerializer', 'QarzSerializer',
    'TranzaksiyaSerializer', 'AuditLogSerializer',
    'MahsulotSerializer', 'PriceListSerializer', 'PriceEntrySerializer',
    'InventoryItemSerializer', 'StockMovementSerializer',
    # --- XATO TUZATILDI: __all__ RO'YXATIGA QO'SHILDI ---
    'MilkDailyCaptureSerializer',
    'EmployeeSerializer', 'BonusAccrualSerializer', 'EmployeeTxnSerializer',
    'EmployeeBalanceSerializer', PaySalarySerializer
]