# chorva/views/__init__.py

from .animal_views import (
    AnimalViewSet, AnimalGroupViewSet, WeightRecordViewSet, FeedingRecordViewSet,
    BreedingRecordViewSet, HealthRecordViewSet, MilkYieldViewSet, CalvingRecordViewSet
)
from .financial_views import (
    MahsulotViewSet, KassaViewSet, KontragentViewSet, HisobViewSet, QarzViewSet,
    TranzaksiyaViewSet, AuditLogViewSet, get_hisob_details
)
from .inventory_views import (
    InventoryItemViewSet, StockMovementViewSet, PriceListViewSet, PriceEntryViewSet,
    milk_daily_capture_v2
)
from .hr_views import (
    EmployeeViewSet, BonusAccrualViewSet, EmployeeTxnViewSet, EmployeeBalanceViewSet,
    employee_take_product_v2, employee_give_cash_v2, employee_month_summary_v2,
    employee_month_close_v2, employee_pay_salary_v1
)
from .report_views import (
    cash_flow_api, pnl_api, cash_trend_api, kontragent_profit_api,
    export_transactions_excel, receipt_pdf
)

__all__ = [
    'AnimalViewSet', 'AnimalGroupViewSet', 'WeightRecordViewSet', 'FeedingRecordViewSet',
    'BreedingRecordViewSet', 'HealthRecordViewSet', 'MilkYieldViewSet', 'CalvingRecordViewSet',
    'MahsulotViewSet', 'KassaViewSet', 'KontragentViewSet', 'HisobViewSet', 'QarzViewSet',
    'TranzaksiyaViewSet', 'AuditLogViewSet', 'get_hisob_details',
    'InventoryItemViewSet', 'StockMovementViewSet', 'PriceListViewSet', 'PriceEntryViewSet',
    'milk_daily_capture_v2',
    'EmployeeViewSet', 'BonusAccrualViewSet', 'EmployeeTxnViewSet', 'EmployeeBalanceViewSet',
    'employee_take_product_v2', 'employee_give_cash_v2', 'employee_month_summary_v2',
    'employee_month_close_v2',
    'cash_flow_api', 'pnl_api', 'cash_trend_api', 'kontragent_profit_api',
    'export_transactions_excel', 'receipt_pdf', employee_pay_salary_v1,
]
