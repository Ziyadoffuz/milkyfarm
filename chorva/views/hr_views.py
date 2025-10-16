# chorva/views/hr_views.py
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from decimal import Decimal

from chorva.models import (
    Employee, BonusAccrual, EmployeeTxn, EmployeeBalance, Payslip,
    Tranzaksiya, StockMovement, Hisob, Kassa
)
# --- XATO TUZATILDI: `get_price_on` to'g'ridan-to'g'ri o'z faylidan import qilindi ---
from chorva.models.inventory_models import get_price_on
from chorva.serializers.hr_serializers import PaySalarySerializer
from chorva.serializers import (
    EmployeeSerializer, BonusAccrualSerializer, EmployeeTxnSerializer, EmployeeBalanceSerializer,
)
from chorva.services import generate_payslip_for_month


class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.filter(is_active=True)
    serializer_class = EmployeeSerializer

class BonusAccrualViewSet(viewsets.ModelViewSet):
    queryset = BonusAccrual.objects.all()
    serializer_class = BonusAccrualSerializer
    filterset_fields = ['employee', 'year', 'month', 'paid']

class EmployeeTxnViewSet(viewsets.ModelViewSet):
    queryset = EmployeeTxn.objects.select_related('employee', 'price_item').all()
    serializer_class = EmployeeTxnSerializer
    filterset_fields = ['employee', 'type', 'date']

class EmployeeBalanceViewSet(viewsets.ModelViewSet):
    queryset = EmployeeBalance.objects.select_related('employee').all()
    serializer_class = EmployeeBalanceSerializer
    filterset_fields = ['employee', 'year', 'month']


@api_view(['POST'])
@transaction.atomic
def employee_take_product_v2(request):
    # Omborxona -> Xodim (mahsulot berish)
    sana = request.data.get('sana')
    employee_id = request.data.get('employee_id')
    item_id = request.data.get('item_id')
    quantity = Decimal(request.data.get('quantity', 0))

    # Validation...
    
    # 1. Omborxona harakatini yaratamiz (chiqim)
    move = StockMovement.objects.create(
        item_id=item_id, date=sana, type=StockMovement.MoveType.OUT,
        quantity=-quantity, note=f"Xodimga berildi (ID: {employee_id})"
    )
    
    # 2. Narxni aniqlaymiz
    price = get_price_on(move.item.price_ref, sana) if move.item.price_ref else 0
    total_amount = quantity * (price or 0)

    # 3. Xodim operatsiyasini yaratamiz
    EmployeeTxn.objects.create(
        employee_id=employee_id, date=sana, type=EmployeeTxn.TxnType.PRODUCT,
        amount=total_amount, notes=f"{move.item.name} x {quantity}",
        quantity=quantity, unit=move.item.unit,
        price_item=move.item.price_ref, price_applied=price
    )
    return Response({"detail": "Mahsulot berildi va xodim hisobiga yozildi."}, status=status.HTTP_201_CREATED)

@api_view(['POST'])
@transaction.atomic
def employee_give_cash_v2(request):
    # Kassa -> Xodim (avans/pul berish)
    sana = request.data.get('sana')
    employee_id = request.data.get('employee_id')
    amount = Decimal(request.data.get('amount', 0))
    notes = request.data.get('notes', 'Avans')
    
    hisob, _ = Hisob.objects.get_or_create(name="Xodimlarga to'lovlar", defaults={'hisob_type': 'xarajat'})
    kassa = Kassa.objects.first() # Yaxshiroq tanlash logikasi kerak bo'lishi mumkin
    if not kassa:
        return Response({"detail": "Kassa topilmadi"}, status=status.HTTP_400_BAD_REQUEST)

    # 1. Kassa operatsiyasini (xarajat) yaratamiz
    Tranzaksiya.objects.create(
        sana=sana, hisob=hisob, summa=amount,
        description=notes, from_kassa=kassa
    )
    
    # 2. Xodim operatsiyasini yaratamiz
    EmployeeTxn.objects.create(
        employee_id=employee_id, date=sana,
        type=EmployeeTxn.TxnType.CASH, amount=amount, notes=notes
    )
    return Response({"detail": "Naqd pul berildi va xodim hisobiga yozildi."}, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def employee_month_summary_v2(request, employee_id, year, month):
    employee = get_object_or_404(Employee, pk=employee_id)
    # Bu yerda `generate_payslip_for_month` chaqiriladi, lekin read-only rejimda
    # Hozircha bu murakkab, shuning uchun sodda summary qaytaramiz
    # Kelajakda service'ni o'zgartirib, 'dry_run' parametri qo'shish mumkin
    payslip, _ = generate_payslip_for_month(employee, year, month, recalculate=True)
    
    summary_data = {
        "employee": payslip.employee.full_name,
        "period": f"{year}-{month}",
        "position": payslip.employee.position,
        "base_salary": payslip.base_salary,
        "bonus_paid_this_month": payslip.paid_bonus,
        "previous_balance": payslip.previous_balance,
        "cash_received": payslip.total_deductions, # Bu soddalashtirilgan, EmployeeTxn'dan ajratish kerak
        "milk_taken_amt": 0, # EmployeeTxn'dan hisoblash kerak
        "product_taken_amt": 0, # EmployeeTxn'dan hisoblash kerak
        "closing_balance": payslip.closing_balance,
    }
    
    # Yaratilgan vaqtinchalik payslipni o'chirish
    if payslip.status == Payslip.PayslipStatus.DRAFT:
        payslip.delete()

    return Response(summary_data)

@api_view(['POST'])
def employee_month_close_v2(request):
    employee_id = request.data.get('employee_id')
    year = request.data.get('year')
    month = request.data.get('month')
    
    employee = get_object_or_404(Employee, pk=employee_id)
    payslip, _ = generate_payslip_for_month(employee, year, month, recalculate=True)
    
    payslip.status = Payslip.PayslipStatus.CONFIRMED
    payslip.confirmed_at = timezone.now()
    payslip.save()
    
    return Response({
        "detail": "Oy muvaffaqiyatli yakunlandi.",
        "closing_balance": payslip.closing_balance
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
@transaction.atomic
def employee_pay_salary_v1(request):
    """
    Yakka oylik to'lash (kassadan xarajat + xodim balansidan yechish).
    """
    ser = PaySalarySerializer(data=request.data)
    ser.is_valid(raise_exception=True)
    result = ser.save()
    return Response({"status": "ok", **result}, status=status.HTTP_201_CREATED)