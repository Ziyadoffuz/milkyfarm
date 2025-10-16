# chorva/reports.py
from datetime import date
from django.db.models import Sum, Q
from django.db.models.functions import TruncMonth
from .models import Tranzaksiya, Qarz

def cash_flow_summary(date_from: date, date_to: date):
    qs = Tranzaksiya.objects.filter(sana__gte=date_from, sana__lte=date_to)

    def _sum(q):
        return qs.filter(q).aggregate(total=Sum('summa'))['total'] or 0

    # Hozircha nom orqali kategoriya: keyin Hisob'ga 'category' maydoni qo‘shamiz.
    op_income = _sum(Q(hisob__hisob_type='daromad') & Q(hisob__name__icontains='operatsion'))
    op_exp    = _sum(Q(hisob__hisob_type='xarajat') & Q(hisob__name__icontains='operatsion'))
    inv_income= _sum(Q(hisob__hisob_type='daromad') & Q(hisob__name__icontains='invest'))
    inv_exp   = _sum(Q(hisob__hisob_type='xarajat') & Q(hisob__name__icontains='invest'))
    fin_income= _sum(Q(hisob__hisob_type='daromad') & Q(hisob__name__icontains='moliya'))
    fin_exp   = _sum(Q(hisob__hisob_type='xarajat') & Q(hisob__name__icontains='moliya'))

    return {
        "operatsion": {"kirim": float(op_income), "chiqim": float(op_exp)},
        "investitsion": {"kirim": float(inv_income), "chiqim": float(inv_exp)},
        "moliya": {"kirim": float(fin_income), "chiqim": float(fin_exp)},
        "jami": float(op_income - op_exp + inv_income - inv_exp + fin_income - fin_exp),
    }

def profit_and_loss(date_from: date, date_to: date):
    qs = Tranzaksiya.objects.filter(sana__gte=date_from, sana__lte=date_to)
    daromad = qs.filter(hisob__hisob_type='daromad').aggregate(total=Sum('summa'))['total'] or 0
    xarajat = qs.filter(hisob__hisob_type='xarajat').aggregate(total=Sum('summa'))['total'] or 0
    return {"daromad": float(daromad), "xarajat": float(xarajat), "foyda": float(daromad - xarajat)}

def cash_balance_trend(date_from: date, date_to: date):
    qs = Tranzaksiya.objects.filter(sana__gte=date_from, sana__lte=date_to)
    monthly = (
        qs.annotate(m=TruncMonth('sana'))
          .values('m')
          .annotate(
              kirim=Sum('summa', filter=Q(to_kassa__isnull=False)),
              chiqim=Sum('summa', filter=Q(from_kassa__isnull=False))
          ).order_by('m')
    )
    out = []
    running = 0
    for r in monthly:
        delta = (r['kirim'] or 0) - (r['chiqim'] or 0)
        running += delta
        out.append({"month": r['m'].strftime("%Y-%m"), "delta": float(delta), "running": float(running)})
    return out

def kontragent_profitability(kontragent_id: int, date_from: date, date_to: date):
    qs = Tranzaksiya.objects.filter(sana__range=(date_from, date_to), kontragent_id=kontragent_id)
    daromad = qs.filter(hisob__hisob_type='daromad').aggregate(total=Sum('summa'))['total'] or 0
    xarajat = qs.filter(hisob__hisob_type='xarajat').aggregate(total=Sum('summa'))['total'] or 0
    qarzlar = Qarz.objects.filter(kontragent_id=kontragent_id)
    debitor = sum([float(q.remaining_balance) for q in qarzlar if q.qarz_type=='olinadigan'])
    kreditor= sum([float(q.remaining_balance) for q in qarzlar if q.qarz_type=='tolanadigan'])
    return {
        "daromad": float(daromad),
        "xarajat": float(xarajat),
        "foyda": float(daromad - xarajat),
        "debitor_qoldiq": float(debitor),
        "kreditor_qoldiq": float(kreditor),
    }
