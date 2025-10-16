# chorva/models/animal_models.py

from django.db import models
from django.utils import timezone
from .financial_models import Kontragent

# ... Animal, AnimalGroup va boshqa modellar o'zgarishsiz qoladi ...
class AnimalGroup(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Guruh Nomi")
    description = models.TextField(blank=True, null=True, verbose_name="Guruh Haqida Izoh")
    def __str__(self): return self.name
    class Meta:
        verbose_name = "Hayvon Guruhi"
        verbose_name_plural = "Hayvon Guruhlari"

class Animal(models.Model):
    class AnimalStatus(models.TextChoices):
        BUZOQ = 'buzoq', 'Buzoq'
        G_UNAJIN = 'gʻunajin', 'Gʻunajin'
        NOVVOS = 'novvos', 'Novvos'
        SOGIN_SIGIR = 'sogin_sigir', 'Sogʻin Sigir'
        BOGOZ_SIGIR = 'bogoz_sigir', 'Boʻgʻoz Sigir'
        QURUQ_SIGIR = 'quruq_sigir', 'Quruqdagi Sigir'
        NASLLI_BUQA = 'naslli_buqa', 'Naslli Buqa'
    class EntryType(models.TextChoices):
        TUGILGAN = 'tugilgan', 'Fermada tugʻilgan'
        SOTIB_OLINGAN = 'sotib_olingan', 'Sotib olingan'
    class ExitReason(models.TextChoices):
        SOTILDI = 'sotildi', 'Sotildi'
        SOYILDI = 'soyildi', 'Soʻyildi'
        NOBUD_BOLDI = 'nobud_boldi', 'Nobud boʻldi'
    class Gender(models.TextChoices):
        MALE = 'erkak', 'Erkak'
        FEMALE = 'urgʻochi', 'Urgʻochi'
    tag_number = models.CharField(max_length=100, unique=True, verbose_name="Birka Raqami")
    name = models.CharField(max_length=100, blank=True, null=True, verbose_name="Laqabi")
    breed = models.CharField(max_length=100, verbose_name="Zoti")
    birth_date = models.DateField(verbose_name="Tug'ilgan Sana")
    gender = models.CharField(max_length=10, choices=Gender.choices, verbose_name="Jinsi")
    status = models.CharField(max_length=20, choices=AnimalStatus.choices, default=AnimalStatus.BUZOQ, verbose_name="Hayvon Statusi")
    mother = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='children_of_mother', limit_choices_to={'gender': 'urgʻochi'}, verbose_name="Onasi")
    father = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='children_of_father', limit_choices_to={'gender': 'erkak'}, verbose_name="Otasi")
    entry_type = models.CharField(max_length=20, choices=EntryType.choices, default=EntryType.TUGILGAN, verbose_name="Kirim Turi")
    entry_date = models.DateField(default=timezone.now, verbose_name="Kirim Sanasi")
    exit_date = models.DateField(null=True, blank=True, verbose_name="Chiqim Sanasi")
    exit_reason = models.CharField(max_length=20, choices=ExitReason.choices, blank=True, null=True, verbose_name="Chiqim Sababi")
    is_active = models.BooleanField(default=True, verbose_name="Hozirda fermadami?")
    notes = models.TextField(blank=True, null=True, verbose_name="Qo'shimcha izohlar")
    groups = models.ManyToManyField(AnimalGroup, blank=True, related_name="animals", verbose_name="Guruhlari")
    def __str__(self):
        return f"{self.name or 'Nomsiz'} ({self.tag_number})"
    def save(self, *args, **kwargs):
        if self.exit_date:
            self.is_active = False
        super().save(*args, **kwargs)
    class Meta:
        verbose_name = "Hayvon"
        verbose_name_plural = "Hayvonlar (Umumiy Baza)"
        ordering = ['-birth_date']
class WeightRecord(models.Model):
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='weight_records', verbose_name="Hayvon")
    date = models.DateField(default=timezone.now, verbose_name="O'lchov Sanasi")
    weight_kg = models.DecimalField(max_digits=7, decimal_places=2, verbose_name="Vazni (kg)")
    class Meta:
        verbose_name = "Vazn Qaydi"
        verbose_name_plural = "Vazn Jurnali"
        ordering = ['-date']
class FeedingRecord(models.Model):
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='feeding_records', verbose_name="Hayvon")
    date = models.DateField(default=timezone.now, verbose_name="Sana")
    ration_type = models.CharField(max_length=100, verbose_name="Ozuqa Turi")
    amount_kg = models.DecimalField(max_digits=6, decimal_places=2, verbose_name="Miqdori (kg)")
    class Meta:
        verbose_name = "Oziqlantirish Qaydi"
        verbose_name_plural = "Oziqlantirish Jurnali"
        ordering = ['-date']
class BreedingRecord(models.Model):
    cow = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='breedings',
                            limit_choices_to={'gender': 'urgʻochi'}, verbose_name="Sigir (Ona)")
    bull = models.ForeignKey(Animal, on_delete=models.SET_NULL, null=True, blank=True, related_name='inseminations',
                             limit_choices_to={'gender': 'erkak'}, verbose_name="Buqa (Ota)")
    insemination_date = models.DateField(verbose_name="Urug'lantirish Sanasi")
    is_successful = models.BooleanField(null=True, blank=True, verbose_name="Muvaffaqiyatli bo'ldimi?")
    expected_due_date = models.DateField(null=True, blank=True, verbose_name="Kutilayotgan tug'ish sanasi")
    class Meta:
        verbose_name = "Naslchilik Qaydi"
        verbose_name_plural = "Naslchilik Jurnali"
        ordering = ['-insemination_date']
class HealthRecord(models.Model):
    class EventType(models.TextChoices):
        ILLNESS = 'kasallik', 'Kasallik'
        TREATMENT = 'davolash', 'Davolash'
        VACCINATION = 'emlash', 'Emlash'
        CHECKUP = 'tekshiruv', "Tibbiy Ko'rik"
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='health_records', verbose_name="Hayvon")
    event_type = models.CharField(max_length=20, choices=EventType.choices, verbose_name="Hodisa Turi")
    event_date = models.DateField(default=timezone.now, verbose_name="Sana")
    description = models.TextField(verbose_name="Tavsifi")
    medication = models.CharField(max_length=255, blank=True, null=True, verbose_name="Dori(lar)")
    veterinarian = models.CharField(max_length=100, blank=True, null=True, verbose_name="Veterinar")
    class Meta:
        verbose_name = "Tibbiy Qayd"
        verbose_name_plural = "Tibbiy Qaydlar"
        ordering = ['-event_date']

# --- MilkYield MODELI YANGILANDI ---
class MilkYield(models.Model):
    cow = models.ForeignKey(
        Animal,
        on_delete=models.CASCADE,
        related_name='milk_yields',
        limit_choices_to={'gender': 'urgʻochi'},
        verbose_name="Sigir",
        null=True,
        blank=True
    )
    yield_date = models.DateField(default=timezone.now, verbose_name="Sog'im Sanasi")
    
    # YANGI MAYDONLAR QO'SHILDI
    amount_liters_morning = models.DecimalField(max_digits=7, decimal_places=2, default=0, verbose_name="Ertalabki Sut (l)")
    amount_liters_evening = models.DecimalField(max_digits=7, decimal_places=2, default=0, verbose_name="Kechki Sut (l)")
    
    # ESKI MAYDON ENDI HISOB-KITOB UCHUN ISHLATILADI
    amount_liters = models.DecimalField(max_digits=7, decimal_places=2, verbose_name="Jami Sut (l)", editable=False, default=0)

    customer = models.ForeignKey(Kontragent, on_delete=models.SET_NULL, null=True, blank=True,
                                 limit_choices_to={'kontragent_type': 'mijoz'}, verbose_name="Mijoz (Xaridor)")
    sale_price_per_liter = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name="1L Sotish Narxi (so'm)")

    def save(self, *args, **kwargs):
        # Har safar saqlashdan oldin jami miqdorni avtomatik hisoblaymiz
        self.amount_liters = (self.amount_liters_morning or 0) + (self.amount_liters_evening or 0)
        super().save(*args, **kwargs)

    @property
    def total_sale_amount(self):
        if self.amount_liters and self.sale_price_per_liter:
            return self.amount_liters * self.sale_price_per_liter
        return 0

    class Meta:
        verbose_name = "Sut Sog'imi"
        verbose_name_plural = "Sut Jurnali"
        ordering = ['-yield_date']
        constraints = [
            models.CheckConstraint(
                check=models.Q(amount_liters__gte=0),
                name="milkyield_amount_liters_nonneg"
            ),
            models.CheckConstraint(
                check=models.Q(sale_price_per_liter__gte=0) | models.Q(sale_price_per_liter__isnull=True),
                name="milkyield_price_nonneg_or_null"
            ),
        ]
class CalvingRecord(models.Model):
    cow = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name='calvings',
                            limit_choices_to={'gender': 'urgʻochi'}, verbose_name="Sigir (Ona)")
    calving_date = models.DateField(default=timezone.now, verbose_name="Tug'ish Sanasi")
    calf = models.OneToOneField(Animal, on_delete=models.SET_NULL, null=True, blank=True, related_name='birth_event', verbose_name="Tug'ilgan Buzoq")
    notes = models.TextField(blank=True, null=True, verbose_name="Tug'ish haqida izohlar")

    class Meta:
        verbose_name = "Tug'ish Qaydi"
        verbose_name_plural = "Tug'ish Jurnali"
        ordering = ['-calving_date']

