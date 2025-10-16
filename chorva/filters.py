# chorva/filters.py
from django_filters import rest_framework as filters
import django_filters as df
from .models import Tranzaksiya, Qarz

class QarzFilter(df.FilterSet):
    date_from = df.DateFilter(field_name='berilgan_sana', lookup_expr='gte')
    date_to   = df.DateFilter(field_name='berilgan_sana', lookup_expr='lte')
    class Meta:
        model = Qarz
        fields = ['status','qarz_type','kontragent','date_from','date_to']

class TranzaksiyaFilter(filters.FilterSet):
    date_from = filters.DateFilter(field_name='sana', lookup_expr='gte')
    date_to   = filters.DateFilter(field_name='sana', lookup_expr='lte')
    hisob     = filters.CharFilter(field_name='hisob__name', lookup_expr='icontains')
    kontragent= filters.CharFilter(field_name='kontragent__name', lookup_expr='icontains')
    min_sum   = filters.NumberFilter(field_name='summa', lookup_expr='gte')
    max_sum   = filters.NumberFilter(field_name='summa', lookup_expr='lte')

    class Meta:
        model  = Tranzaksiya
        fields = ['hisob', 'kontragent', 'date_from', 'date_to', 'min_sum', 'max_sum']
