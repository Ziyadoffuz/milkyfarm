# chorva/views/financial_views.py
import uuid
from decimal import Decimal
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from django.utils import timezone

from chorva.models import (
    Mahsulot, Kassa, Kontragent, Hisob, Qarz, Tranzaksiya, PaymentBatch, AuditLog
)
from chorva.serializers import (
    MahsulotSerializer, KassaSerializer, KontragentSerializer, HisobSerializer,
    QarzSerializer, TranzaksiyaSerializer, AuditLogSerializer
)
from chorva.filters import QarzFilter, TranzaksiyaFilter
from chorva.pagination import StandardResultsSetPagination


class MahsulotViewSet(viewsets.ModelViewSet):
    queryset = Mahsulot.objects.all()
    serializer_class = MahsulotSerializer

class KassaViewSet(viewsets.ModelViewSet):
    queryset = Kassa.objects.all()
    serializer_class = KassaSerializer

class KontragentViewSet(viewsets.ModelViewSet):
    queryset = Kontragent.objects.all()
    serializer_class = KontragentSerializer
    filterset_fields = ['kontragent_type']

class HisobViewSet(viewsets.ModelViewSet):
    queryset = Hisob.objects.all()
    serializer_class = HisobSerializer
    filterset_fields = ['hisob_type']

class QarzViewSet(viewsets.ModelViewSet):
    queryset = Qarz.objects.select_related('kontragent').all()
    serializer_class = QarzSerializer
    filterset_class = QarzFilter

    @action(detail=False, methods=['post'], url_path='apply-payment')
    def apply_payment(self, request):
        idempotency_key = request.headers.get('Idempotency-Key', str(uuid.uuid4()))
        serializer = self.get_serializer(data=request.data) # Dummy for validation if needed

        required_fields = ['kontragent_id', 'qarz_type', 'summa', 'hisob_id', 'kassa_id']
        for field in required_fields:
            if field not in request.data:
                return Response({'detail': f"'{field}' maydoni majburiy."}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            batch, created = PaymentBatch.objects.get_or_create(
                idempotency_key=idempotency_key,
                defaults={
                    'kontragent_id': request.data['kontragent_id'],
                    'qarz_type': request.data['qarz_type'],
                    'summa': request.data['summa'],
                    'hisob_id': request.data['hisob_id'],
                    'kassa_id': request.data['kassa_id'],
                    'sana': request.data.get('sana'),
                    'description': request.data.get('description', ''),
                    'strategy': request.data.get('strategy', 'fifo'),
                    'created_by': request.user,
                }
            )

            if not created:
                return Response(batch.cached_response or {'detail': 'So‘rov allaqachon bajarilgan.'}, status=status.HTTP_200_OK)

            # --- Asosiy mantiq ---
            amount_to_distribute = Decimal(request.data['summa'])
            qarz_type = request.data['qarz_type']
            kontragent_id = request.data['kontragent_id']

            debts_to_pay = Qarz.objects.filter(
                kontragent_id=kontragent_id,
                qarz_type=qarz_type,
                status__in=[Qarz.QarzStatus.OCHIQ, Qarz.QarzStatus.QISMAN]
            ).order_by('berilgan_sana') # FIFO default

            transactions_created = []
            for debt in debts_to_pay:
                if amount_to_distribute <= 0:
                    break
                
                remaining = debt.remaining_balance
                payment_amount = min(amount_to_distribute, remaining)

                is_debtor_payment = qarz_type == Qarz.QarzType.OLINADIGAN # Bizga to'lashyapti

                trx = Tranzaksiya.objects.create(
                    sana=request.data.get('sana') or timezone.now().date(),
                    hisob_id=request.data['hisob_id'],
                    summa=payment_amount,
                    description=request.data.get('description', f"{debt.id} raqamli qarz uchun to'lov"),
                    kontragent_id=kontragent_id,
                    tegishli_qarz=debt,
                    from_kassa_id=None if is_debtor_payment else request.data['kassa_id'],
                    to_kassa_id=request.data['kassa_id'] if is_debtor_payment else None,
                    batch=batch,
                )
                transactions_created.append(TranzaksiyaSerializer(trx).data)
                amount_to_distribute -= payment_amount
            
            response_data = {
                'batch_id': batch.id,
                'transactions': transactions_created,
                'remaining_unallocated': float(amount_to_distribute)
            }
            batch.cached_response = response_data
            batch.save()

            return Response(response_data, status=status.HTTP_201_CREATED)


class TranzaksiyaViewSet(viewsets.ModelViewSet):
    queryset = Tranzaksiya.objects.select_related(
        'hisob', 'kontragent', 'animal', 'from_kassa', 'to_kassa'
    ).all()
    serializer_class = TranzaksiyaSerializer
    filterset_class = TranzaksiyaFilter
    pagination_class = StandardResultsSetPagination

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related('user').all()
    serializer_class = AuditLogSerializer
    pagination_class = StandardResultsSetPagination
    filterset_fields = ['model_name', 'object_id', 'action', 'user']

@api_view(['GET'])
def get_hisob_details(request, hisob_id):
    hisob = get_object_or_404(Hisob, pk=hisob_id)
    serializer = HisobSerializer(hisob)
    return Response(serializer.data)
