# chorva/serializers/financial_serializers.py

from rest_framework import serializers
from django.utils import timezone
from django.db.models import Sum
from decimal import Decimal

from chorva.models import (
    Kassa, Kontragent, Hisob, Qarz, Tranzaksiya, AuditLog, Animal
)
# Ichki bog'liqliklar uchun boshqa serializer'larni import qilamiz
from .animal_serializers import AnimalSerializer

class KassaSerializer(serializers.ModelSerializer):
    current_balance = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)
    class Meta:
        model = Kassa
        fields = '__all__'

class KontragentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Kontragent
        fields = '__all__'

class HisobSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hisob
        fields = '__all__'

class QarzSerializer(serializers.ModelSerializer):
    kontragent_id = serializers.PrimaryKeyRelatedField(queryset=Kontragent.objects.all(),
                                                     source='kontragent', write_only=True, required=True)
    kontragent = KontragentSerializer(read_only=True)
    paid_amount = serializers.SerializerMethodField()
    remaining_balance = serializers.SerializerMethodField()
    berilgan_sana = serializers.DateField(required=False)

    class Meta:
        model = Qarz
        fields = [
            'id', 'kontragent', 'kontragent_id', 'qarz_type',
            'boshlangich_summa', 'berilgan_sana', 'description', 'status',
            'paid_amount', 'remaining_balance',
        ]

    def create(self, validated_data):
        if not validated_data.get('berilgan_sana'):
            validated_data['berilgan_sana'] = timezone.now().date()
        validated_data.setdefault('status', 'ochiq')
        return super().create(validated_data)

    def get_paid_amount(self, obj):
        s = obj.tranzaksiyalar.aggregate(s=Sum('summa'))['s'] or Decimal('0')
        return s

    def get_remaining_balance(self, obj):
        return (obj.boshlangich_summa or Decimal('0')) - (self.get_paid_amount(obj) or Decimal('0'))

class TranzaksiyaSerializer(serializers.ModelSerializer):
    hisob_id = serializers.PrimaryKeyRelatedField(queryset=Hisob.objects.all(), source='hisob', write_only=True)
    from_kassa_id = serializers.PrimaryKeyRelatedField(queryset=Kassa.objects.all(), source='from_kassa',
                                                     write_only=True, required=False, allow_null=True)
    to_kassa_id = serializers.PrimaryKeyRelatedField(queryset=Kassa.objects.all(), source='to_kassa',
                                                   write_only=True, required=False, allow_null=True)
    kontragent_id = serializers.PrimaryKeyRelatedField(queryset=Kontragent.objects.all(), source='kontragent',
                                                     write_only=True, required=False, allow_null=True)
    animal_id = serializers.PrimaryKeyRelatedField(queryset=Animal.objects.all(), source='animal',
                                                 write_only=True, required=False, allow_null=True)
    tegishli_qarz_id = serializers.PrimaryKeyRelatedField(queryset=Qarz.objects.all(), source='tegishli_qarz',
                                                        write_only=True, required=False, allow_null=True)

    hisob = HisobSerializer(read_only=True)
    from_kassa = KassaSerializer(read_only=True)
    to_kassa = KassaSerializer(read_only=True)
    kontragent = KontragentSerializer(read_only=True)
    animal = AnimalSerializer(read_only=True)

    batch_id = serializers.IntegerField(source='batch.id', read_only=True)

    class Meta:
        model = Tranzaksiya
        fields = [
            'id', 'sana', 'summa', 'description',
            'hisob_id', 'from_kassa_id', 'to_kassa_id',
            'kontragent_id', 'animal_id', 'tegishli_qarz_id',
            'hisob', 'from_kassa', 'to_kassa', 'kontragent', 'animal',
            'batch_id',
        ]
        read_only_fields = ['batch_id']

    def validate(self, attrs):
        if attrs.get('summa') is not None and attrs['summa'] <= 0:
            raise serializers.ValidationError("Summa musbat bo‘lishi kerak.")
        hisob = attrs.get('hisob') or (self.instance and self.instance.hisob)
        from_kassa = attrs.get('from_kassa') if 'from_kassa' in attrs else (self.instance and self.instance.from_kassa)
        to_kassa = attrs.get('to_kassa') if 'to_kassa' in attrs else (self.instance and self.instance.to_kassa)
        if not hisob:
            raise serializers.ValidationError("hisob_id talab qilinadi.")
        t = hisob.hisob_type
        if t == 'daromad':
            if not to_kassa:
                raise serializers.ValidationError("Daromad uchun to_kassa_id majburiy.")
            if from_kassa:
                raise serializers.ValidationError("Daromad uchun from_kassa_id yubormang.")
        elif t == 'xarajat':
            if not from_kassa:
                raise serializers.ValidationError("Xarajat uchun from_kassa_id majburiy.")
            if to_kassa:
                raise serializers.ValidationError("Xarajat uchun to_kassa_id yubormang.")
        elif t == 'transfer':
            if not from_kassa or not to_kassa:
                raise serializers.ValidationError("Transfer uchun from_kassa_id va to_kassa_id majburiy.")
            if from_kassa == to_kassa:
                raise serializers.ValidationError("Transferda from_kassa va to_kassa bir xil bo‘lishi mumkin emas.")
        return attrs


class AuditLogSerializer(serializers.ModelSerializer):
    user_display = serializers.SerializerMethodField()
    class Meta:
        model = AuditLog
        fields = [
            "id", "timestamp", "user", "user_display",
            "model_name", "object_id", "action",
            "batch_id", "old_values", "new_values", "request_id"
        ]
        read_only_fields = fields
    def get_user_display(self, obj):
        if obj.user:
            return getattr(obj.user, "get_full_name", lambda: "")() or obj.user.username
        return None
