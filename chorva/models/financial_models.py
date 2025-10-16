# chorva/models/financial_models.py

from django.db import models
from django.db.models import Sum, Q
from django.utils import timezone
from django.conf import settings
from decimal import Decimal

# ... Kassa va Kontragent modellari o'zgarishsiz qoladi ...
class Kassa(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Kassa Nomi")
    initial_balance = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="Boshlang'ich Balans")
    @property
    def current_balance(self):
        income = self.to_transactions.aggregate(total=Sum('summa'))['total'] or 0
        expense = self.from_transactions.aggregate(total=Sum('summa'))['total'] or 0
        return self.initial_balance + income - expense
    def __str__(self): return self.name
    class Meta:
        verbose_name = "Kassa"
        verbose_name_plural = "Kassalar"
class Kontragent(models.Model):
    class KontragentType(models.TextChoices):
        MIJOZ = 'mijoz', 'Mijoz'
        YETKAZIB_BERUVCHI = 'yetkazib_beruvchi', 'Yetkazib Beruvchi'
        XODIM = 'xodim', 'Xodim'
        BOSHQA = 'boshqa', 'Boshqa'
    name = models.CharField(max_length=200, unique=True, verbose_name="Nomi / F.I.O.")
    kontragent_type = models.CharField(max_length=20, choices=KontragentType.choices, verbose_name="Turi")
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name="Telefon raqami")
    allowed_hisoblar = models.ManyToManyField('Hisob', blank=True, verbose_name="Ruxsat Etilgan Hisoblar")
    def __str__(self): return self.name
    class Meta:
        verbose_name = "Kontragent"
        verbose_name_plural = "Kontragentlar"


# --- HISOBLAR MODELI YANGILANDI ---
class Hisob(models.Model):
    class HisobType(models.TextChoices):
        DAROMAD = 'daromad', 'Daromad'
        XARAJAT = 'xarajat', 'Xarajat'
        TRANSFER = 'transfer', "Ichki o'tkazma"

    # --- YANGI MAYDON QO'SHILDI ---
    class HisobSpecialType(models.TextChoices):
        NONE = 'none', 'Oddiy'
        OYLIK = 'oylik', "Xodimlarga To'lov (Oylik/Avans)"

    name = models.CharField(max_length=100, verbose_name="Hisob Nomi")
    hisob_type = models.CharField(max_length=10, choices=HisobType.choices, verbose_name="Hisob Turi")
    
    # --- YANGI MAYDON QO'SHILDI ---
    special_type = models.CharField(
        max_length=10, choices=HisobSpecialType.choices, default=HisobSpecialType.NONE,
        verbose_name="Maxsus Turi",
        help_text="Bu hisob maxsus operatsiyalar uchun ishlatilishini belgilaydi (masalan, oylik berish)."
    )
    
    parent = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='children', verbose_name="Ota Hisob (Guruh)"
    )

    def __str__(self):
        full_path = [self.name]
        k = self.parent
        while k is not None:
            full_path.append(k.name)
            k = k.parent
        return ' → '.join(reversed(full_path))

    class Meta:
        verbose_name = "Hisob"
        verbose_name_plural = "Hisoblar Rejasi"


# ... Qarz, Tranzaksiya va boshqa modellar o'zgarishsiz qoladi ...
class Qarz(models.Model):
    class QarzType(models.TextChoices):
        OLINADIGAN = 'olinadigan', 'Olinadigan (Debitor)'
        TOLANADIGAN = 'tolanadigan', 'Toʻlanadigan (Kreditor)'
    class QarzStatus(models.TextChoices):
        OCHIQ = 'ochiq', 'Ochiq'
        QISMAN = 'qisman', 'Qisman Toʻlangan'
        TOLANGAN = 'tolangan', 'Toʻlangan'
    kontragent = models.ForeignKey(Kontragent, on_delete=models.PROTECT, verbose_name="Kontragent")
    qarz_type = models.CharField(max_length=15, choices=QarzType.choices, verbose_name="Qarz Turi")
    boshlangich_summa = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Boshlang'ich Summa")
    berilgan_sana = models.DateField(default=timezone.now, verbose_name="Berilgan/Olingan Sana")
    description = models.CharField(max_length=255, verbose_name="Tavsifi")
    status = models.CharField(max_length=10, choices=QarzStatus.choices, default=QarzStatus.OCHIQ, verbose_name="Status")
    milk_yield = models.OneToOneField(
        'MilkYield', on_delete=models.SET_NULL, null=True, blank=True,
        related_name='qarz_record',
        help_text="Sut sog'im yozuvidan kelgan qarz bo'lsa, shu yerga ulanadi."
    )
    @property
    def paid_amount(self):
        return self.tranzaksiyalar.aggregate(total=Sum('summa'))['total'] or Decimal('0')
    @property
    def remaining_balance(self):
        return (self.boshlangich_summa or Decimal('0')) - (self.paid_amount or Decimal('0'))
    def update_status_from_payments(self):
        paid = self.paid_amount or Decimal('0')
        remain = (self.boshlangich_summa or Decimal('0')) - paid
        if remain <= 0:
            new_status = self.QarzStatus.TOLANGAN
        elif paid > 0:
            new_status = self.QarzStatus.QISMAN
        else:
            new_status = self.QarzStatus.OCHIQ
        if self.status != new_status:
            self.status = new_status
            self.save(update_fields=['status'])
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.update_status_from_payments()
    def __str__(self): return f"{self.kontragent.name} - {self.boshlangich_summa} so'm"
    class Meta:
        verbose_name = "Qarz"
        verbose_name_plural = "Qarzdorlik Jurnali"
        ordering = ['-berilgan_sana']
        indexes = [
            models.Index(fields=['kontragent', 'qarz_type', 'status']),
            models.Index(fields=['berilgan_sana']),
            models.Index(fields=['milk_yield']),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(boshlangich_summa__gte=0),
                name='ck_qarz_initial_nonneg'
            )
        ]
class Tranzaksiya(models.Model):
    hisob = models.ForeignKey(Hisob, on_delete=models.PROTECT, verbose_name="Hisob (Kategoriya)")
    sana = models.DateField(default=timezone.now, verbose_name="Sana")
    summa = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Summa (so'm)")
    description = models.CharField(max_length=255, blank=True, default='', verbose_name="Tavsifi")
    kontragent = models.ForeignKey(Kontragent, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Kontragent")
    animal = models.ForeignKey('Animal', on_delete=models.SET_NULL, null=True, blank=True, related_name='transactions', verbose_name="Bog'langan Hayvon")
    tegishli_qarz = models.ForeignKey(Qarz, on_delete=models.SET_NULL, null=True, blank=True, related_name='tranzaksiyalar', verbose_name="Bog'liq Qarz (To'lov)")
    from_kassa = models.ForeignKey(Kassa, on_delete=models.PROTECT, related_name="from_transactions", null=True, blank=True, verbose_name="Qaysi Kassadan")
    to_kassa = models.ForeignKey(Kassa, on_delete=models.PROTECT, related_name="to_transactions", null=True, blank=True, verbose_name="Qaysi Kassaga")
    batch = models.ForeignKey('PaymentBatch', on_delete=models.SET_NULL, null=True, blank=True, related_name='transactions')
    def __str__(self): return f"{self.sana}: {self.hisob.name} - {self.summa} so'm"
    class Meta:
        verbose_name = "Tranzaksiya"
        verbose_name_plural = "Barcha Tranzaksiyalar"
        ordering = ['-sana']
        indexes = [
            models.Index(fields=['tegishli_qarz']),
            models.Index(fields=['hisob']),
            models.Index(fields=['sana']),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(summa__gte=0),
                name='ck_trx_sum_nonneg'
            )
        ]
class DaromadTranzaksiya(Tranzaksiya):
    class Meta:
        proxy = True
        verbose_name = "Daromad"
        verbose_name_plural = "Daromadlar"
class XarajatTranzaksiya(Tranzaksiya):
    class Meta:
        proxy = True
        verbose_name = "Xarajat"
        verbose_name_plural = "Xarajatlar"
class OtkazmaTranzaksiya(Tranzaksiya):
    class Meta:
        proxy = True
        verbose_name = "Kassalararo O'tkazma"
        verbose_name_plural = "Kassalararo O'tkazmalar"
class PaymentBatch(models.Model):
    idempotency_key = models.CharField(max_length=100, unique=True)
    kontragent = models.ForeignKey('Kontragent', on_delete=models.PROTECT)
    qarz_type = models.CharField(max_length=15, choices=Qarz.QarzType.choices)
    summa = models.DecimalField(max_digits=12, decimal_places=2)
    hisob = models.ForeignKey('Hisob', on_delete=models.PROTECT)
    kassa = models.ForeignKey('Kassa', on_delete=models.PROTECT)
    sana = models.DateField(null=True, blank=True)
    description = models.CharField(max_length=255, blank=True, default='')
    strategy = models.CharField(max_length=20, default='fifo')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(default=timezone.now)
    cached_response = models.JSONField(null=True, blank=True)
    class Meta:
        verbose_name = "Payment Batch"
        verbose_name_plural = "Payment Batchlar"
    def __str__(self):
        return f"Batch {self.id} [{self.idempotency_key}]"
class AuditLog(models.Model):
    class Action(models.TextChoices):
        CREATE = "create", "Create"
        UPDATE = "update", "Update"
        DELETE = "delete", "Delete"
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="audit_logs"
    )
    model_name = models.CharField(max_length=100, db_index=True)
    object_id = models.CharField(max_length=50, db_index=True)
    action = models.CharField(max_length=10, choices=Action.choices, db_index=True)
    batch_id = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    old_values = models.JSONField(null=True, blank=True)
    new_values = models.JSONField(null=True, blank=True)
    request_id = models.CharField(max_length=64, null=True, blank=True, db_index=True)
    class Meta:
        verbose_name = "Audit log"
        verbose_name_plural = "Audit loglar"
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["model_name", "object_id"]),
            models.Index(fields=["batch_id"]),
        ]
    def __str__(self):
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {self.model_name}#{self.object_id} {self.action}"

