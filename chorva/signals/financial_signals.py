# chorva/signals/financial_signals.py

from decimal import Decimal
from django.db import transaction
from django.db.models.signals import post_save, post_delete, pre_delete
from django.dispatch import receiver
from chorva.models import Tranzaksiya, Qarz, MilkYield, Hisob

# =============================================================================
# 1) Tranzaksiya ↔ Qarz statusini xavfsiz yangilash
# =============================================================================
def _update_debt_status_by_id_safe(qarz_id: int):
    """
    Qarz statusini to'lovlardan kelib chiqib qayta hisoblaydi.
    select_for_update() bilan lock qilib, izchillikni ta'minlaydi.
    """
    try:
        with transaction.atomic():
            debt = (
                Qarz.objects
                .select_for_update()
                .select_related('kontragent')
                .get(pk=qarz_id)
            )
            debt.update_status_from_payments()
    except Qarz.DoesNotExist:
        return

@receiver([post_save, post_delete], sender=Tranzaksiya)
def tranzaksiya_changed(sender, instance: Tranzaksiya, **kwargs):
    """
    Tranzaksiya yaratilsa/yangilansa/o'chirilsa va u qarzga bog'langan bo'lsa,
    qarzning statusini (ochiq/qisman/to'langan) avtomatik yangilaymiz.
    """
    qarz_id = getattr(instance, "tegishli_qarz_id", None)
    if not qarz_id:
        return
    transaction.on_commit(lambda: _update_debt_status_by_id_safe(qarz_id))


# =============================================================================
# 2) MilkYield → Qarz (qat’iy idempotent, OneToOne)
# =============================================================================
def _qarz_defaults_from_milkyield(instance: MilkYield) -> dict:
    """
    MilkYield dan Qarz uchun default maydonlar.
    """
    total = (instance.total_sale_amount or Decimal("0"))
    desc = f"{instance.yield_date} sanadagi {instance.amount_liters} l sut uchun"
    return {
        'kontragent': instance.customer,
        'qarz_type': Qarz.QarzType.OLINADIGAN,
        'boshlangich_summa': total,
        'berilgan_sana': instance.yield_date,
        'description': desc,
        'status': Qarz.QarzStatus.OCHIQ,
    }

@receiver(post_save, sender=MilkYield)
def upsert_debt_from_milk_yield(sender, instance: MilkYield, created, **kwargs):
    """
    MilkYield saqlanganda unga BIRTA Qarz (OneToOne) ni idempotent saqlaydi.
    """
    Hisob.objects.get_or_create(name="Sut sotuvi", defaults={'hisob_type': 'daromad'})

    total = instance.total_sale_amount or Decimal("0")

    def _cancel_qarz(q: Qarz):
        q.description = (q.description or '') + ' | CANCELLED: MilkYield no longer billable'
        q.status = Qarz.QarzStatus.TOLANGAN
        q.save(update_fields=['description', 'status'])

    with transaction.atomic():
        qarz = None
        try:
            qarz = instance.qarz_record
        except Qarz.DoesNotExist:
            qarz = None

        if not instance.customer or total <= 0:
            if qarz:
                _cancel_qarz(qarz)
            return

        defaults = _qarz_defaults_from_milkyield(instance)

        if not qarz:
            qarz, made = Qarz.objects.select_for_update().get_or_create(
                milk_yield=instance,
                defaults=defaults
            )
            if not made:
                for f, v in defaults.items():
                    setattr(qarz, f, v)
                qarz.save(update_fields=list(defaults.keys()))
        else:
            for f, v in defaults.items():
                setattr(qarz, f, v)
            qarz.save(update_fields=list(defaults.keys()))


@receiver(pre_delete, sender=MilkYield)
def handle_milkyield_delete(sender, instance: MilkYield, **kwargs):
    """
    MilkYield o'chirilsa, bog'liq Qarzni bekor qilamiz (o'chirmaymiz).
    """
    try:
        qarz = instance.qarz_record
    except Qarz.DoesNotExist:
        return

    qarz.description = (qarz.description or '') + ' | CANCELLED: MilkYield deleted'
    qarz.status = Qarz.QarzStatus.TOLANGAN
    qarz.save(update_fields=['description', 'status'])
