document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.toast').forEach(function (toast) {
        setTimeout(function () {
            toast.style.transition = 'opacity .4s ease, transform .4s ease';
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(-6px)';
            setTimeout(function () { toast.remove(); }, 400);
        }, 4200);
    });

    var phone = document.getElementById('phone');
    if (phone) {
        phone.addEventListener('input', function () {
            var digits = phone.value.replace(/\D/g, '');
            if (digits.charAt(0) !== '8') {
                digits = '8' + digits.replace(/^8/, '');
            }
            digits = digits.slice(0, 11);
            var out = '8';
            if (digits.length > 1) out += '(' + digits.slice(1, 4);
            if (digits.length >= 4) out += ')';
            if (digits.length > 4) out += digits.slice(4, 7);
            if (digits.length > 7) out += '-' + digits.slice(7, 9);
            if (digits.length > 9) out += '-' + digits.slice(9, 11);
            phone.value = out;
        });
    }

    var pickup = document.getElementById('pickup');
    var addressField = document.getElementById('address-field');
    if (pickup && addressField) {
        var sync = function () {
            addressField.hidden = pickup.value.indexOf('Доставка') === -1;
        };
        pickup.addEventListener('change', sync);
        sync();
    }

    var startAt = document.querySelector('input[name=start_at]');
    if (startAt) {
        var pad = function (n) { return n < 10 ? '0' + n : '' + n; };
        var d = new Date(Date.now() + 86400000);
        startAt.value = d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + 'T' + pad(d.getHours()) + ':' + pad(d.getMinutes());
        startAt.min = new Date().toISOString().slice(0, 16);
    }
});
