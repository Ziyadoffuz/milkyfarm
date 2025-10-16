# chorva/views_reports.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum
from .models import Tranzaksiya, Qarz

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def moliya_summary(request):
    start = request.GET.get('start')  # '2025-09-01'
    end = request.GET.get('end')      # '2025-09-30'
    qs = Tranzaksiya.objects.all()
    if start: qs = qs.filter(sana__gte=start)
    if end:   qs = qs.filter(sana__lte=end)

    daromad = qs.filter(hisob__hisob_type='daromad').aggregate(Sum('summa'))['summa__sum'] or 0
    xarajat = qs.filter(hisob__hisob_type='xarajat').aggregate(Sum('summa'))['summa__sum'] or 0
    transfer = qs.filter(hisob__hisob_type='transfer').count()

    qarz_qoldiq = Qarz.objects.all().aggregate(q=Sum('boshlangich_summa'))['q'] or 0
    return Response({'daromad': daromad, 'xarajat': xarajat, 'transfer_soni': transfer, 'qarz_qoldiq': qarz_qoldiq})
