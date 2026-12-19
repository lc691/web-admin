(function () {
    'use strict';

    function initializeDashboard() {
        document.querySelectorAll('.progress-circle').forEach(function (wrapper) {
            var circle = wrapper.querySelector('.progress');
            if (!circle) return;

            var radius = Number(circle.getAttribute('r')) || 42;
            var circumference = 2 * Math.PI * radius;
            var text = wrapper.querySelector('.progress-text');
            var raw = parseFloat(text ? text.textContent : '') || 0;
            var percent = Math.max(0, Math.min(100, raw));

            circle.style.strokeDasharray = circumference;
            circle.style.strokeDashoffset = circumference * (1 - percent / 100);
        });

        var dashboard = document.querySelector('.dashboard-page');
        if (dashboard && dashboard.dataset.autoRefresh === 'true') {
            window.setTimeout(function () {
                window.location.reload();
            }, 60000);
        }
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initializeDashboard, { once: true });
    } else {
        initializeDashboard();
    }
})();
