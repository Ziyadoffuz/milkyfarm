// Fayl: chorva/static/chorva/js/admin_tranzaksiya_filter.js

(function($) {
    $(document).ready(function() {
        var hisobSelect = $('#id_hisob');
        var kontragentSelect = $('#id_kontragent');

        if (!hisobSelect.length || !kontragentSelect.length) {
            return;
        }

        // Barcha kontragentlarning to'liq ro'yxatini boshida saqlab olamiz
        var allKontragentOptions = kontragentSelect.find('option').clone();

        function filterKontragents() {
            var selectedHisobId = hisobSelect.val();
            
            if (!selectedHisobId) {
                // Agar hisob tanlanmagan bo'lsa, to'liq ro'yxatni qaytaramiz
                kontragentSelect.html(allKontragentOptions);
                return;
            }
            
            var url = '/api/get-kontragents-for-hisob/' + selectedHisobId + '/';

            $.ajax({
                url: url,
                success: function(data) {
                    var currentVal = kontragentSelect.val();
                    kontragentSelect.empty(); // Eski ro'yxatni tozalaymiz
                    
                    var allowedIds = data.map(function(k) { return k.id.toString(); });
                    
                    // Faqat ruxsat etilganlarni qayta chizamiz
                    allKontragentOptions.each(function() {
                        var option = $(this);
                        if (option.val() === '' || allowedIds.indexOf(option.val()) !== -1) {
                            kontragentSelect.append(option.clone());
                        }
                    });

                    // Agar eski tanlangan qiymat yangi ro'yxatda mavjud bo'lsa, uni saqlab qolamiz
                    if (allowedIds.indexOf(currentVal) !== -1) {
                        kontragentSelect.val(currentVal);
                    } else {
                        kontragentSelect.val('');
                    }
                }
            });
        }

        // "Hisob" maydoni o'zgarganda funksiyani chaqiramiz
        hisobSelect.on('change', filterKontragents);
        
        // Sahifa birinchi marta yuklanganda ham ishga tushiramiz (Edit rejimi uchun)
        filterKontragents();
    });
})(django.jQuery);