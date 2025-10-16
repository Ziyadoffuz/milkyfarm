# core/audit.py
from django.forms.models import model_to_dict

EXCLUDE_FIELDS = {'password', 'last_login'}

def instance_to_dict(instance):
    """
    Model obyektini soddalashtirilgan dictga aylantiradi.
    FK lar uchun faqat id (pk) ni yozamiz.
    """
    data = {}
    for f in instance._meta.get_fields():
        if getattr(f, 'many_to_many', False):
            continue
        if getattr(f, 'one_to_many', False):
            continue
        if f.concrete and not f.many_to_many:
            name = f.name
            if name in EXCLUDE_FIELDS:
                continue
            try:
                val = getattr(instance, name, None)
                if hasattr(f, 'related_model') and hasattr(val, 'pk'):
                    data[name] = val.pk
                else:
                    # JSON serializable bo'lmagan qiymatlar uchun str
                    try:
                        import json
                        json.dumps(val)
                        data[name] = val
                    except Exception:
                        data[name] = str(val) if val is not None else None
            except Exception:
                data[name] = None
    return data

def diff_dicts(old, new):
    """
    Farqlarni "old/new" ko'rinishida qaytaradi.
    """
    changes = {}
    keys = set(old.keys()) | set(new.keys())
    for k in keys:
        if old.get(k) != new.get(k):
            changes[k] = {'old': old.get(k), 'new': new.get(k)}
    return changes
