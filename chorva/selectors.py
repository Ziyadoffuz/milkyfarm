# chorva/selectors.py
from django.db.models.query import QuerySet
from .models import Tranzaksiya
from .filters import TranzaksiyaFilter

def tranzaksiya_list(*, filters=None) -> QuerySet[Tranzaksiya]:
    """
    Filtrlar asosida tranzaksiyalar ro'yxatini qaytaradigan selektor.
    Barcha optimizatsiya (.select_related) shu yerda bo'ladi.
    """
    filters = filters or {}
    
    qs = Tranzaksiya.objects.select_related(
        'hisob', 'kontragent', 'tegishli_qarz', 'from_kassa', 'to_kassa'
    ).order_by('-sana', '-id')
    
    # Filtrlash uchun TranzaksiyaFilter'dan foydalanamiz
    return TranzaksiyaFilter(filters, qs).qs