from django.db.models.signals import post_save
from django.dispatch import receiver
from chorva.models import Tranzaksiya, EmployeeTxn, Hisob

@receiver(post_save, sender=Tranzaksiya)
def create_employee_txn_from_tranzaksiya(sender, instance: Tranzaksiya, created, **kwargs):
    """
    Agar Tranzaksiya hisobining maxsus turi 'oylik' bo'lsa
    va kontragent xodim bo'lsa, avtomatik EmployeeTxn yaratadi.
    """
    if not created:
        return # Faqat yangi yaratilganda ishlaydi

    hisob = instance.hisob
    kontragent = instance.kontragent

    if (hisob.special_type == Hisob.HisobSpecialType.OYLIK and 
        kontragent and kontragent.kontragent_type == 'xodim'):
        
        # Kontragentni Employee modeliga bog'lash logikasi kerak.
        # Hozircha, xodimning ismi kontragent nomi bilan bir xil deb faraz qilamiz.
        from chorva.models import Employee
        employee = Employee.objects.filter(full_name=kontragent.name).first()

        if employee:
            EmployeeTxn.objects.get_or_create(
                employee=employee,
                date=instance.sana,
                type=EmployeeTxn.TxnType.CASH,
                amount=instance.summa,
                notes=f"Tranzaksiya #{instance.id} dan avtomatik yaratildi"
            )
