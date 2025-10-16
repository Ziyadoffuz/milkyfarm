# chorva/models/hr_models.py

from django.db import models
from django.utils import timezone
from django.conf import settings

# Boshqa modullardan kerakli modellarni import qilamiz
from .inventory_models import PriceList

class Employee(models.Model):
    full_name = models.CharField(max_length=120)
    position = models.CharField(max_length=80, blank=True, default="")
    start_date = models.DateField()
    base_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Oylik maosh")
    bonus_per_month = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Har oylik bonus (yig'iladigan)")
    bonus_cycle_months = models.PositiveIntegerField(default=6, verbose_name="Bonus to'lash davri (oy)")
    is_active = models.BooleanField(default=True)

    def __str__(self): return self.full_name
    class Meta:
        verbose_name = "Xodim"
        verbose_name_plural = "Xodimlar"

class BonusAccrual(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="bonus_accruals")
    year = models.IntegerField()
    month = models.IntegerField()
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (("employee", "year", "month"),)
        ordering = ["-year", "-month", "-id"]

class EmployeeTxn(models.Model):
    class TxnType(models.TextChoices):
        CASH = "cash", "Naqd pul berish"
        MILK = "milk", "Sut oldi"
        PRODUCT = "product", "Mahsulot oldi"
        PENALTY = 'penalty', 'Jarima'
        SALARY = 'salary', 'Oylik'  

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="txns")
    date = models.DateField(default=timezone.now)
    type = models.CharField(max_length=16, choices=TxnType.choices)
    amount = models.DecimalField(max_digits=12, decimal_places=2) # so'm
    notes = models.CharField(max_length=255, blank=True, default="")
    quantity = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True)
    unit = models.CharField(max_length=8, blank=True, default="")
    price_item = models.ForeignKey(PriceList, null=True, blank=True, on_delete=models.SET_NULL)
    price_applied = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    payslip = models.ForeignKey('Payslip', on_delete=models.SET_NULL, null=True, blank=True, related_name="transactions")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date", "-id"]
        verbose_name = "Xodim Operatsiyasi"
        verbose_name_plural = "Xodim Operatsiyalari"

class EmployeeBalance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="balances")
    year = models.IntegerField()
    month = models.IntegerField()
    base_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    bonus_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    previous_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    cash_received = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    milk_taken_amt = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    product_taken_amt = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    closing_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, default="open")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = (("employee", "year", "month"),)
        ordering = ["-year", "-month", "-id"]

    def recompute(self):
        total_minus = (self.cash_received or 0) + (self.milk_taken_amt or 0) + (self.product_taken_amt or 0)
        total_plus = (self.base_salary or 0) + (self.bonus_paid or 0) + (self.previous_balance or 0)
        self.closing_balance = total_plus - total_minus
        return self.closing_balance

class Payslip(models.Model):
    class PayslipStatus(models.TextChoices):
        DRAFT = 'draft', 'Qoralama'
        CONFIRMED = 'confirmed', 'Tasdiqlangan'
        PAID = 'paid', 'Toʻlangan'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="payslips")
    period_year = models.IntegerField(verbose_name="Yil")
    period_month = models.IntegerField(verbose_name="Oy")
    base_salary = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Maosh (hisoblangan)")
    accrued_bonus = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Yig'ilgan bonus")
    paid_bonus = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="To'langan bonus (shu oyda)")
    total_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Jami ushlanmalar")
    previous_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="O'tgan oydan qoldiq")
    net_pay = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Qo'lga tegadigan summa")
    closing_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Oy yakunidagi qoldiq")
    status = models.CharField(max_length=16, choices=PayslipStatus.choices, default=PayslipStatus.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = (("employee", "period_year", "period_month"),)
        ordering = ["-period_year", "-period_month"]
        verbose_name = "Hisob-kitob Varaqasi"
        verbose_name_plural = "Hisob-kitob Varaqalari"

    def __str__(self):
        return f"{self.employee.full_name} - {self.period_year}/{self.period_month}"