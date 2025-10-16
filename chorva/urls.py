# chorva/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter

# Mavjud importlaringiz o‘z holicha qolsin:
from .views import (
    AnimalViewSet, AnimalGroupViewSet, WeightRecordViewSet, FeedingRecordViewSet,
    BreedingRecordViewSet, HealthRecordViewSet, MilkYieldViewSet, CalvingRecordViewSet,
    MahsulotViewSet, KassaViewSet, KontragentViewSet, HisobViewSet, QarzViewSet,
    TranzaksiyaViewSet, get_hisob_details,
    cash_flow_api, pnl_api, cash_trend_api, kontragent_profit_api,
    export_transactions_excel, receipt_pdf, AuditLogViewSet,  InventoryItemViewSet, StockMovementViewSet,
    PriceListViewSet, PriceEntryViewSet,
    EmployeeViewSet, BonusAccrualViewSet, EmployeeTxnViewSet, EmployeeBalanceViewSet,
    milk_daily_capture_v2, employee_take_product_v2, employee_give_cash_v2,
    employee_month_summary_v2, employee_month_close_v2, employee_pay_salary_v1,
)

# Yangi import (faqat health uchun):
from .health import healthz

app_name = "chorva"

router = DefaultRouter()
router.register(r'animals', AnimalViewSet)
router.register(r'animal-groups', AnimalGroupViewSet)
router.register(r'weight-records', WeightRecordViewSet)
router.register(r'feeding-records', FeedingRecordViewSet)
router.register(r'breeding-records', BreedingRecordViewSet)
router.register(r'health-records', HealthRecordViewSet)
router.register(r'milk-yields', MilkYieldViewSet)
router.register(r'calving-records', CalvingRecordViewSet)
router.register(r'mahsulotlar', MahsulotViewSet)
router.register(r'kassalar', KassaViewSet)
router.register(r'kontragentlar', KontragentViewSet)
router.register(r'hisoblar', HisobViewSet)
router.register(r'qarzlar', QarzViewSet, basename='qarz')
router.register(r'tranzaksiyalar', TranzaksiyaViewSet)
router.register(r'audit-logs', AuditLogViewSet, basename='auditlog')
router.register(r'inventory-items', InventoryItemViewSet)
router.register(r'stock-movements', StockMovementViewSet, basename='stock-movements')
router.register(r'pricelist', PriceListViewSet)
router.register(r'priceentries', PriceEntryViewSet)
router.register(r'employees', EmployeeViewSet)
router.register(r'bonus-accruals', BonusAccrualViewSet, basename='bonus-accruals')
router.register(r'employee-txns', EmployeeTxnViewSet)
router.register(r'employee-balances', EmployeeBalanceViewSet, basename='employee-balances')

urlpatterns = [
    # Healthcheck
    path('healthz/', healthz, name='healthz'),

    # Mavjud endpointlar
    path('get-hisob-details/<int:hisob_id>/', get_hisob_details, name='get_hisob_details'),

    # REPORT & EXPORT
    path('reports/cash-flow/', cash_flow_api, name='cash_flow'),
    path('reports/pnl/', pnl_api, name='pnl'),
    path('reports/cash-trend/', cash_trend_api, name='cash_trend'),
    path('reports/kontragent/<int:kontragent_id>/profit/', kontragent_profit_api, name='kontragent_profit'),

    path('export/transactions.xlsx', export_transactions_excel, name='export_transactions_excel'),
    path('receipt/<int:tr_id>.pdf', receipt_pdf, name='receipt_pdf'),
    path('milk/daily-capture/v2/', milk_daily_capture_v2, name='milk_daily_capture_v2'),
    path('employees/take-product/v2/', employee_take_product_v2, name='employee_take_product_v2'),
    path('employees/give-cash/v2/', employee_give_cash_v2, name='employee_give_cash_v2'),
    path('employees/<int:employee_id>/<int:year>/<int:month>/summary/v2/', employee_month_summary_v2, name='employee_month_summary_v2'),
    path('employees/month-close/v2/', employee_month_close_v2, name='employee_month_close_v2'),
    path('employees/pay-salary/v1/', employee_pay_salary_v1, name='employee_pay_salary_v1'),

    # Router
    path('', include(router.urls)),
]
