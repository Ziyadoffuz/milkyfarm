// chorva/static/chorva/js/admin_tranzaksiya_ux.js

(function($) {
    $(document).ready(function() {
        var hisobSelect = $('#id_hisob');
        var kontragentRow = $('.form-row.field-kontragent');
        var mahsulotRow = $('.form-row.field-mahsulot');
        var animalRow = $('.form-row.field-animal');

        function toggleSubcategoryFields() {
            var selectedHisobId = hisobSelect.val();

            kontragentRow.hide();
            mahsulotRow.hide();
            animalRow.hide();

            if (!selectedHisobId) {
                return;
            }
            
            // TO'G'RI MANZIL `/api/` BILAN BOSHLANISHI KERAK
            var url = '/api/get-hisob-details/' + selectedHisobId + '/';

            fetch(url)
                .then(response => response.json())
                .then(data => {
                    if (data.subkategoriya_turi === 'kontragent') {
                        kontragentRow.show();
                    } else if (data.subkategoriya_turi === 'mahsulot') {
                        mahsulotRow.show();
                    } else if (data.subkategoriya_turi === 'animal') {
                        animalRow.show();
                    }
                })
                .catch(error => console.error("Dinamik filtrda xatolik:", error));
        }
        
        hisobSelect.on('change', toggleSubcategoryFields);
        toggleSubcategoryFields();
    });
})(django.jQuery);