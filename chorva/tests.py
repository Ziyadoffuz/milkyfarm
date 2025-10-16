# chorva/tests.py
from django.test import TestCase
from decimal import Decimal
from chorva.models import Kassa, Hisob, Tranzaksiya

class KassaModelTest(TestCase):
    
    def setUp(self):
        """
        Har bir test funksiyasi ishga tushishidan oldin bajariladigan sozlamalar.
        Bu yerda test uchun kerakli boshlang'ich ma'lumotlarni yaratamiz.
        """
        self.naqd_kassa = Kassa.objects.create(name="Naqd Pul Kassasi", initial_balance=Decimal("1000000.00"))
        self.bank_kassa = Kassa.objects.create(name="Bank Hisobi", initial_balance=Decimal("5000000.00"))
        
        self.daromad_hisobi = Hisob.objects.create(name="Sut Sotish", hisob_type=Hisob.HisobType.DAROMAD)
        self.xarajat_hisobi = Hisob.objects.create(name="Ozuqa Xaridi", hisob_type=Hisob.HisobType.XARAJAT)

    def test_kassa_creation(self):
        """Kassaning to'g'ri yaratilganligini tekshirish."""
        self.assertEqual(self.naqd_kassa.name, "Naqd Pul Kassasi")
        self.assertEqual(Kassa.objects.count(), 2)
        print("✅ Test `test_kassa_creation` o'tdi: Kassa muvaffaqiyatli yaratildi.")

    def test_kassa_current_balance_property(self):
        """
        Kassaning `current_balance` xususiyati to'g'ri hisoblanayotganini tekshirish.
        Bu test biznes mantiqni tekshiradi.
        """
        # Boshlang'ich holatni tekshiramiz
        self.assertEqual(self.naqd_kassa.current_balance, Decimal("1000000.00"))
        
        # 1. Kassaga 500,000 so'm kirim qilamiz
        Tranzaksiya.objects.create(
            hisob=self.daromad_hisobi,
            summa=Decimal("500000.00"),
            to_kassa=self.naqd_kassa  # Naqd kassaga kirim
        )
        
        # Qayta tekshiramiz: 1,000,000 + 500,000 = 1,500,000
        self.assertEqual(self.naqd_kassa.current_balance, Decimal("1500000.00"))
        
        # 2. Kassadan 200,000 so'm chiqim qilamiz
        Tranzaksiya.objects.create(
            hisob=self.xarajat_hisobi,
            summa=Decimal("200000.00"),
            from_kassa=self.naqd_kassa # Naqd kassadan chiqim
        )

        # Yakuniy tekshiruv: 1,500,000 - 200,000 = 1,300,000
        self.assertEqual(self.naqd_kassa.current_balance, Decimal("1300000.00"))
        
        # Ikkinchi kassa o'zgarishsiz qolganini tekshiramiz
        self.assertEqual(self.bank_kassa.current_balance, Decimal("5000000.00"))
        
        print("✅ Test `test_kassa_current_balance_property` o'tdi: Kassa balansi to'g'ri hisoblanmoqda.")


class HisobModelTest(TestCase):
    
    def test_hisob_hierarchy_creation(self):
        """Hisoblar ierarxiyasining to'g'ri yaratilishini tekshirish."""
        
        # 1. Ota hisobni yaratamiz
        xarajatlar = Hisob.objects.create(
            name="Umumiy Xarajatlar", 
            hisob_type=Hisob.HisobType.XARAJAT
        )
        
        # 2. Ichki (bola) hisobni yaratamiz va otasini bog'laymiz
        transport = Hisob.objects.create(
            name="Transport", 
            hisob_type=Hisob.HisobType.XARAJAT,
            parent=xarajatlar  # Ota hisobni bog'laymiz
        )
        
        # 3. Eng ichki (bola) hisobni yaratamiz
        yoqilgi = Hisob.objects.create(
            name="Yoqilg'i",
            hisob_type=Hisob.HisobType.XARAJAT,
            parent=transport
        )
        
        self.assertEqual(Hisob.objects.count(), 3)
        self.assertEqual(yoqilgi.parent, transport)
        self.assertEqual(transport.parent, xarajatlar)
        self.assertIsNone(xarajatlar.parent) # Ota hisobning otasi yo'q (None)
        
        # Ota hisob o'zining "bolalari"ni to'g'ri topa olayotganini tekshirish
        self.assertEqual(xarajatlar.children.count(), 1)
        self.assertEqual(xarajatlar.children.first(), transport)
        
        print("\n✅ Test `test_hisob_hierarchy_creation` o'tdi: Hisoblar ierarxiyasi to'g'ri ishlamoqda.")

    def test_hisob_str_method_with_hierarchy(self):
        """Hisob modelining __str__ metodi ierarxiyani to'g'ri ko'rsatishini tekshirish."""
        
        xarajatlar = Hisob.objects.create(name="Xarajatlar", hisob_type='xarajat')
        transport = Hisob.objects.create(name="Transport", hisob_type='xarajat', parent=xarajatlar)
        yoqilgi = Hisob.objects.create(name="Yoqilg'i", hisob_type='xarajat', parent=transport)
        
        # __str__ metodining natijasini tekshiramiz
        expected_str = "Xarajatlar → Transport → Yoqilg'i"
        self.assertEqual(str(yoqilgi), expected_str)
        
        self.assertEqual(str(xarajatlar), "Xarajatlar")
        
        print("✅ Test `test_hisob_str_method_with_hierarchy` o'tdi: __str__ metodi ierarxiyani to'g'ri ko'rsatmoqda.")