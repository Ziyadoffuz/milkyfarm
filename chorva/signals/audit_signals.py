# chorva/signals/audit_signals.py

import json
from django.core.serializers.json import DjangoJSONEncoder
from django.db import transaction
from django.db.models.signals import pre_save, post_save, pre_delete
from django.dispatch import receiver
from django.forms.models import model_to_dict
from chorva.models import AuditLog

# Bu qism loyihangizda core/middleware.py borligiga bog'liq.
# Agar u mavjud bo'lmasa, bu xavfsiz fallback.
try:
    from core.middleware import get_current_user, get_request_id
except (ImportError, ModuleNotFoundError):
    def get_current_user(): return None
    def get_request_id(): return None

# =============================================================================
# AuditLog: create/update/delete signallari
# =============================================================================
AUDITED_MODELS = {
    "Animal", "AnimalGroup", "Kassa", "Tranzaksiya", "Hisob", "Qarz",
    "Mahsulot", "MilkYield", "Employee", "InventoryItem", "StockMovement"
}
IGNORE_MODELS = {"AuditLog", "PaymentBatch"}

def _is_audited(instance) -> bool:
    name = instance.__class__.__name__
    return (name in AUDITED_MODELS) and (name not in IGNORE_MODELS)

def _jsonable(data):
    try:
        return json.loads(json.dumps(data, cls=DjangoJSONEncoder))
    except Exception:
        return json.loads(json.dumps(str(data), cls=DjangoJSONEncoder))

def _diff(old: dict, new: dict) -> dict:
    changes = {}
    keys = set((old or {}).keys()) | set((new or {}).keys())
    for k in keys:
        if (old or {}).get(k) != (new or {}).get(k):
            changes[k] = {"old": (old or {}).get(k), "new": (new or {}).get(k)}
    return changes

@receiver(pre_save)
def before_update(sender, instance, **kwargs):
    if not _is_audited(instance) or not getattr(instance, "pk", None):
        return
    try:
        old = sender.objects.get(pk=instance.pk)
        instance.___old_values = model_to_dict(old)
    except sender.DoesNotExist:
        instance.___old_values = None

@receiver(post_save)
def after_save(sender, instance, created, **kwargs):
    if not _is_audited(instance):
        return

    new_values = model_to_dict(instance)
    old_values = {} if created else (getattr(instance, "___old_values", {}) or {})

    if not created and not _diff(old_values, new_values):
        return

    batch_id = str(instance.batch_id) if hasattr(instance, "batch_id") and getattr(instance, "batch_id", None) else None
    user = get_current_user()

    def _write_audit():
        AuditLog.objects.create(
            model_name=sender.__name__,
            object_id=str(getattr(instance, "pk", "")),
            action=("create" if created else "update"),
            user=(user if user and getattr(user, "is_authenticated", False) else None),
            old_values=_jsonable(old_values),
            new_values=_jsonable(new_values),
            batch_id=batch_id,
            request_id=get_request_id(),
        )
    transaction.on_commit(_write_audit)

@receiver(pre_delete)
def before_delete(sender, instance, **kwargs):
    if not _is_audited(instance):
        return

    old_values = model_to_dict(instance)
    batch_id = str(instance.batch_id) if hasattr(instance, "batch_id") and getattr(instance, "batch_id", None) else None
    user = get_current_user()

    def _write_audit():
        AuditLog.objects.create(
            model_name=sender.__name__,
            object_id=str(getattr(instance, "pk", "")),
            action="delete",
            user=(user if user and getattr(user, "is_authenticated", False) else None),
            old_values=_jsonable(old_values),
            new_values=_jsonable({}),
            batch_id=batch_id,
            request_id=get_request_id(),
        )
    transaction.on_commit(_write_audit)
