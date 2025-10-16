# chorva/serializers/hr_serializers.py
from decimal import Decimal
from rest_framework import serializers
from chorva.models import (
    Employee, BonusAccrual, EmployeeTxn, EmployeeBalance, Tranzaksiya, Hisob, Kassa,
)

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = '__all__'

class BonusAccrualSerializer(serializers.ModelSerializer):
    class Meta:
        model = BonusAccrual
        fields = '__all__'

class EmployeeTxnSerializer(serializers.ModelSerializer):
    employee_name = serializers.CharField(source="employee.full_name", read_only=True)
    class Meta:
        model = EmployeeTxn
        fields = '__all__'

class EmployeeBalanceSerializer(serializers.ModelSerializer):
    employee = EmployeeSerializer(read_only=True)
    class Meta:
        model = EmployeeBalance
        fields = '__all__'

class PaySalarySerializer(serializers.Serializer):
    """
    Yakka oylik to‘lash:
      - Tranzaksiya (xarajat: from_kassa + hisob=xarajat)
      - EmployeeTxn (type=salary, amount = -summa)
    """
    sana = serializers.DateField()
    employee_id = serializers.IntegerField()
    from_kassa_id = serializers.IntegerField()
    hisob_id = serializers.IntegerField()                     # hisob_type='xarajat' bo'lishi shart
    summa = serializers.DecimalField(max_digits=14, decimal_places=2)
    description = serializers.CharField(required=False, allow_blank=True)
    payroll_period_id = serializers.IntegerField(required=False, allow_null=True)

    def validate(self, attrs):
        # summa > 0
        if attrs['summa'] <= 0:
            raise serializers.ValidationError("Summa > 0 bo'lishi shart.")

        # xodim tekshiruvi
        try:
            emp = Employee.objects.get(pk=attrs['employee_id'])
        except Employee.DoesNotExist:
            raise serializers.ValidationError("Xodim topilmadi.")
        attrs['_emp'] = emp

        # kassa tekshiruvi
        try:
            kassa = Kassa.objects.get(pk=attrs['from_kassa_id'])
        except Kassa.DoesNotExist:
            raise serializers.ValidationError("Kassa topilmadi.")
        attrs['_from_kassa'] = kassa

        # hisob tekshiruvi
        try:
            hisob = Hisob.objects.get(pk=attrs['hisob_id'])
        except Hisob.DoesNotExist:
            raise serializers.ValidationError("Hisob topilmadi.")
        if str(getattr(hisob, 'hisob_type', '')).lower() not in ('xarajat', 'expense'):
            raise serializers.ValidationError("Hisob turi 'xarajat' bo'lishi shart.")
        attrs['_hisob'] = hisob

        return attrs

    def create(self, validated_data):
        """
        Atomar bitim: Tranzaksiya + EmployeeTxn
        """
        from django.db import transaction

        emp = validated_data.pop('_emp')
        from_kassa = validated_data.pop('_from_kassa')
        hisob = validated_data.pop('_hisob')

        sana = validated_data['sana']
        summa = validated_data['summa']
        description = validated_data.get('description', '')
        payroll_period_id = validated_data.get('payroll_period_id')

        with transaction.atomic():
            # 1) KASSADAN XARAJAT
            trx = Tranzaksiya.objects.create(
                sana=sana,
                hisob=hisob,
                from_kassa=from_kassa,
                to_kassa=None,
                summa=summa,
                description=description,
                # Agar Tranzaksiya’da quyidagi maydonlar bo‘lsa, oching:
                # type='xarajat' yoki 'expense',
                # tag='salary',
                # employee=emp,
            )

            # 2) XODIM BALANSI: SALARY (chiqim => manfiy)
            # EmployeeTxn’da `type` maydonidan foydalaniladi (adminingiz shuni ko‘rsatadi)
            # Agar modelda choices bo‘lsa va SALARY bor bo‘lsa – shuni qo‘ying;
            # bo‘lmasa, oddiy 'salary' satri ham ishlaydi.
            txn_type = getattr(getattr(EmployeeTxn, 'TxnType', None), 'SALARY', 'salary')

            emp_txn = EmployeeTxn.objects.create(
                employee=emp,
                date=sana,
                type=txn_type,
                amount=Decimal('-1') * Decimal(summa),
                notes=description,
                # price_item / price_applied / quantity / unit – oylikda kerak emas
            )

        return {"tranzaksiya_id": trx.id, "employee_txn_id": emp_txn.id}