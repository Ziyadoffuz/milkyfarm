# chorva/services.py (yangi fayl)

from decimal import Decimal
from django.db import transaction
from django.db.models import Sum, Q
from .models import Employee, EmployeeTxn, Payslip

def generate_payslip_for_month(employee: Employee, year: int, month: int, recalculate: bool = False):
    """
    Berilgan xodim uchun oylik hisob-kitob varaqasini yaratadi yoki qayta hisoblaydi.
    """
    with transaction.atomic():
        # Agar mavjud bo'lsa va qayta hisoblash kerak bo'lmasa, chiqib ketamiz
        payslip_qs = Payslip.objects.filter(employee=employee, period_year=year, period_month=month)
        if payslip_qs.exists() and not recalculate:
            return payslip_qs.first(), False # Mavjud, o'zgarish yo'q

        # Agar tasdiqlangan bo'lsa, o'zgartirish mumkin emas (agar qattiq qoida kerak bo'lsa)
        if payslip_qs.filter(status=Payslip.PayslipStatus.CONFIRMED).exists() and not recalculate:
            raise ValueError("Tasdiqlangan hisob-kitobni o'zgartirib bo'lmaydi.")
            
        payslip_qs.delete() # Eskisini o'chiramiz

        # 1. O'tgan oydan qoldiqni olamiz
        prev_payslip = Payslip.objects.filter(employee=employee).order_by('-period_year', '-period_month').first()
        previous_balance = prev_payslip.closing_balance if prev_payslip else Decimal('0')

        # 2. O'sha oydagi barcha ushlanmalarni hisoblaymiz
        txns = EmployeeTxn.objects.filter(
            employee=employee, 
            date__year=year, 
            date__month=month
        )
        total_deductions = txns.aggregate(total=Sum('amount'))['total'] or Decimal('0')

        # 3. Bonusni hisoblaymiz
        # O'tgan davr mobaynida to'lanmagan bonuslarni yig'amiz
        accrued_bonus_total = (Payslip.objects
            .filter(employee=employee)
            .aggregate(total=Sum('accrued_bonus')))['total'] or Decimal('0')
            
        paid_bonus_total = (Payslip.objects
            .filter(employee=employee, status=Payslip.PayslipStatus.CONFIRMED)
            .aggregate(total=Sum('paid_bonus')))['total'] or Decimal('0')
        
        unpaid_bonus_balance = accrued_bonus_total - paid_bonus_total
        accrued_this_month = employee.bonus_per_month or Decimal('0')
        total_accrued_bonus = unpaid_bonus_balance + accrued_this_month
        
        # Bonus to'lash oyi keldimi?
        months_from_start = (year - employee.start_date.year) * 12 + (month - employee.start_date.month)
        is_payout_month = (months_from_start + 1) % (employee.bonus_cycle_months or 6) == 0
        
        paid_bonus = total_accrued_bonus if is_payout_month else Decimal('0')

        # 4. Yakuniy hisob-kitob
        net_pay = (employee.base_salary + previous_balance + paid_bonus) - total_deductions
        closing_balance = net_pay # Keyingi oy uchun qoldiq
        
        # 5. Yangi Payslip yaratamiz
        payslip = Payslip.objects.create(
            employee=employee,
            period_year=year,
            period_month=month,
            base_salary=employee.base_salary,
            accrued_bonus=accrued_this_month,
            paid_bonus=paid_bonus,
            total_deductions=total_deductions,
            previous_balance=previous_balance,
            net_pay=net_pay,
            closing_balance=closing_balance,
            status=Payslip.PayslipStatus.DRAFT
        )
        
        # Barcha tranzaksiyalarni shu payslipga bog'laymiz
        txns.update(payslip=payslip)

        return payslip, True # Yaratildi/Yangilandi

def generate_payroll_for_all(year: int, month: int):
    """ Barcha aktiv xodimlar uchun oylik hisob-kitobini yaratadi. """
    results = []
    for employee in Employee.objects.filter(is_active=True):
        payslip, created = generate_payslip_for_month(employee, year, month)
        results.append({'employee': employee.full_name, 'status': 'created' if created else 'exists'})
    return results