# chorva/signals/__init__.py

# Barcha signal handler'larni o'z modullaridan import qilamiz.
# Django'ning `ready()` metodi shu faylni import qilganda,
# barcha @receiver dekoratorlari ishga tushadi.

from .financial_signals import *
from .audit_signals import *
from .hr_signals import *