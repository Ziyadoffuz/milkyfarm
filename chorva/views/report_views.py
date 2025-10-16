# chorva/views/report_views.py
import csv
from datetime import date
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from chorva.models import Tranzaksiya, Kontragent
from chorva.reports import (
    cash_flow_summary, profit_and_loss, cash_balance_trend, kontragent_profitability
)
from chorva.selectors import tranzaksiya_list

def _parse_dates(request):
    today = date.today()
    start_str = request.query_params.get('date_from', f"{today.year}-01-01")
    end_str = request.query_params.get('date_to', today.strftime('%Y-%m-%d'))
    return date.fromisoformat(start_str), date.fromisoformat(end_str)

@api_view(['GET'])
def cash_flow_api(request):
    date_from, date_to = _parse_dates(request)
    data = cash_flow_summary(date_from, date_to)
    return Response(data)

@api_view(['GET'])
def pnl_api(request):
    date_from, date_to = _parse_dates(request)
    data = profit_and_loss(date_from, date_to)
    return Response(data)

@api_view(['GET'])
def cash_trend_api(request):
    date_from, date_to = _parse_dates(request)
    data = cash_balance_trend(date_from, date_to)
    return Response(data)

@api_view(['GET'])
def kontragent_profit_api(request, kontragent_id):
    kontragent = get_object_or_404(Kontragent, pk=kontragent_id)
    date_from, date_to = _parse_dates(request)
    data = kontragent_profitability(kontragent.id, date_from, date_to)
    return Response(data)

@api_view(['GET'])
def export_transactions_excel(request):
    response = HttpResponse(
        content_type='text/csv',
        headers={'Content-Disposition': 'attachment; filename="tranzaksiyalar.csv"'},
    )
    response.write(u'\ufeff'.encode('utf8')) # BOM for Excel to recognize UTF-8

    writer = csv.writer(response)
    # CSV Header
    writer.writerow(['Sana', 'Hisob', 'Summa', 'Kassa (dan)', 'Kassa (ga)', 'Kontragent', 'Izoh'])

    transactions = tranzaksiya_list(filters=request.query_params)
    for tr in transactions:
        writer.writerow([
            tr.sana,
            tr.hisob.name,
            tr.summa,
            tr.from_kassa.name if tr.from_kassa else '',
            tr.to_kassa.name if tr.to_kassa else '',
            tr.kontragent.name if tr.kontragent else '',
            tr.description
        ])
    
    return response

@api_view(['GET'])
def receipt_pdf(request, tr_id):
    # Haqiqiy PDF o'rniga oddiy HTML qaytaramiz, uni brauzerda "Print to PDF" qilish mumkin
    transaction = get_object_or_404(Tranzaksiya, pk=tr_id)
    html = f"""
    <html>
        <head><title>Kvitansiya #{transaction.id}</title></head>
        <body>
            <h1>Kvitansiya #{transaction.id}</h1>
            <p><strong>Sana:</strong> {transaction.sana}</p>
            <p><strong>Hisob:</strong> {transaction.hisob.name}</p>
            <p><strong>Summa:</strong> {transaction.summa} so'm</p>
            <p><strong>Izoh:</strong> {transaction.description}</p>
        </body>
    </html>
    """
    return HttpResponse(html)
