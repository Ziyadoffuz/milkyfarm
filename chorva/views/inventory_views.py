# chorva/views/inventory_views.py
from rest_framework import viewsets, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import transaction
from decimal import Decimal

from chorva.models import (
    InventoryItem, StockMovement, PriceList, PriceEntry,
    MilkYield, EmployeeTxn,
)
from chorva.models.inventory_models import get_price_on
from chorva.serializers import (
    InventoryItemSerializer, StockMovementSerializer, PriceListSerializer, PriceEntrySerializer,
    MilkDailyCaptureSerializer 
)

# ... mavjud ViewSet'lar o'zgarishsiz qoladi ...
class InventoryItemViewSet(viewsets.ModelViewSet):
    queryset = InventoryItem.objects.all()
    serializer_class = InventoryItemSerializer

class StockMovementViewSet(viewsets.ModelViewSet):
    queryset = StockMovement.objects.all()
    serializer_class = StockMovementSerializer
    filterset_fields = ['item', 'type']

class PriceListViewSet(viewsets.ModelViewSet):
    queryset = PriceList.objects.all()
    serializer_class = PriceListSerializer

class PriceEntryViewSet(viewsets.ModelViewSet):
    queryset = PriceEntry.objects.all()
    serializer_class = PriceEntrySerializer


# --- FUNKSIYA YANGI MODELGA MOSLASHTIRILDI ---
@api_view(['POST'])
@transaction.atomic
def milk_daily_capture_v2(request):
    serializer = MilkDailyCaptureSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    sana = data['sana']
    
    # Umumiy sog'imni yangi 'ertalab' va 'kechki' maydonlari bilan saqlash
    total_milk_yield = MilkYield.objects.create(
        cow_id=None,
        yield_date=sana,
        amount_liters_morning=data['ertalab'],
        amount_liters_evening=data['kechki']
        # 'amount_liters' maydoni modelning 'save' metodida avtomatik hisoblanadi
    )

    milk_price_item = PriceList.objects.filter(item_type=PriceList.ItemType.MILK).first()
    milk_price = get_price_on(milk_price_item, sana) or Decimal('0')

    # Xodimlarga berilgan sutni saqlash
    for emp_data in data['employees']:
        liters = emp_data['liters']
        if liters > 0:
            EmployeeTxn.objects.create(
                employee_id=emp_data['employee_id'],
                date=sana, type=EmployeeTxn.TxnType.MILK,
                amount=liters * milk_price, quantity=liters, unit='l',
                price_item=milk_price_item, price_applied=milk_price
            )

    # Mijozlarga sotilgan sutni saqlash
    # Eslatma: Mijozlarga sotilgan sut alohida yozuv bo'lgani uchun, 
    # 'ertalab' va 'kechki' maydonlari 0 bo'lib qoladi, faqat 'amount_liters' to'ldiriladi.
    for cust_data in data['customers']:
        liters = cust_data['liters']
        if liters > 0:
            MilkYield.objects.create(
                cow_id=None, yield_date=sana, amount_liters=liters,
                customer_id=cust_data['kontragent_id'],
                sale_price_per_liter=milk_price
            )

    response_data = {
        'total_l': total_milk_yield.amount_liters,
        'milk_price': milk_price
    }

    return Response(response_data, status=status.HTTP_201_CREATED)