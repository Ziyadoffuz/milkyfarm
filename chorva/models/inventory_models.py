# chorva/models/inventory_models.py

from django.db import models
from django.utils import timezone

class Mahsulot(models.Model):
    name = models.CharField(max_length=150, unique=True, verbose_name="Nomi")
    description = models.TextField(blank=True, null=True, verbose_name="Izoh")
    def __str__(self): return self.name
    class Meta:
        verbose_name = "Mahsulot / Xizmat"
        verbose_name_plural = "Mahsulotlar va Xizmatlar"

class PriceList(models.Model):
    class ItemType(models.TextChoices):
        MILK = "milk", "Sut"
        FEED = "feed", "Oziqa"
        PRODUCT = "product", "Mahsulot" # Xodimlar uchun

    item_type = models.CharField(max_length=16, choices=ItemType.choices)
    name = models.CharField(max_length=80)
    unit = models.CharField(max_length=16, default="l") # milk=l, feed=kg
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = (("item_type", "name"),)
        ordering = ["item_type", "name"]
        
    def __str__(self):
        return f"[{self.get_item_type_display()}] {self.name} ({self.unit})"

class PriceEntry(models.Model):
    item = models.ForeignKey(PriceList, on_delete=models.CASCADE, related_name="prices")
    valid_from = models.DateField()
    price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        unique_together = (("item", "valid_from"),)
        ordering = ["-valid_from", "-id"]

def get_price_on(item: "PriceList", on_date):
    q = PriceEntry.objects.filter(item=item, valid_from__lte=on_date).order_by("-valid_from", "-id")
    p = q.first()
    return p.price if p else None

class InventoryItem(models.Model):
    name = models.CharField(max_length=80, unique=True)
    unit = models.CharField(max_length=16, default="kg")
    stock = models.DecimalField(max_digits=14, decimal_places=3, default=0)
    price_ref = models.ForeignKey(PriceList, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self): return self.name

class StockMovement(models.Model):
    class MoveType(models.TextChoices):
        IN = "in", "Kirim"
        OUT = "out", "Chiqim"
    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name="moves")
    date = models.DateField(default=timezone.now)
    type = models.CharField(max_length=8, choices=MoveType.choices)
    quantity = models.DecimalField(max_digits=14, decimal_places=3)
    unit = models.CharField(max_length=16, default="kg")
    note = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        ordering = ["-date", "-id"]