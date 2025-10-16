# chorva/models/__init__.py

# Barcha modellarni o'z modullaridan import qilamiz,
# shunda Django ularni bitta joydan topa oladi.

from .animal_models import (
    AnimalGroup, Animal, WeightRecord, FeedingRecord, BreedingRecord,
    HealthRecord, MilkYield, CalvingRecord
)

from .financial_models import (
    Kassa, Kontragent, Hisob, Qarz, Tranzaksiya, PaymentBatch, AuditLog,
    DaromadTranzaksiya, XarajatTranzaksiya, OtkazmaTranzaksiya
)

from .inventory_models import (
    Mahsulot, PriceList, PriceEntry, InventoryItem, StockMovement
)

from .hr_models import (
    Employee, BonusAccrual, EmployeeTxn, EmployeeBalance, Payslip
)

__all__ = [
    'AnimalGroup', 'Animal', 'WeightRecord', 'FeedingRecord', 'BreedingRecord',
    'HealthRecord', 'MilkYield', 'CalvingRecord',
    'Kassa', 'Kontragent', 'Hisob', 'Qarz', 'Tranzaksiya', 'PaymentBatch', 'AuditLog',
    'DaromadTranzaksiya', 'XarajatTranzaksiya', 'OtkazmaTranzaksiya',
    'Mahsulot', 'PriceList', 'PriceEntry', 'InventoryItem', 'StockMovement',
    'Employee', 'BonusAccrual', 'EmployeeTxn', 'EmployeeBalance', 'Payslip',
]