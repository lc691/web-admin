(() => {
    'use strict';

    document.addEventListener('click', (event) => {
        const toggle = event.target.closest('[data-toggle-password]');
        if (toggle) {
            const input = document.getElementById(toggle.dataset.togglePassword);
            if (input) {
                input.type = input.type === 'password' ? 'text' : 'password';
                toggle.setAttribute('aria-pressed', String(input.type === 'text'));
                const icon = toggle.querySelector('i');
                if (icon) {
                    icon.classList.toggle('ti-eye', input.type === 'password');
                    icon.classList.toggle('ti-eye-off', input.type === 'text');
                }
            }
        }

        const menuButton = event.target.closest('[data-pj-sidebar-toggle]');
        if (menuButton) {
            const sidebar = document.getElementById('portalJokiSidebar');
            if (sidebar) {
                const open = sidebar.classList.toggle('is-open');
                menuButton.setAttribute('aria-expanded', String(open));
                menuButton.setAttribute('aria-label', open ? 'Tutup navigasi' : 'Buka navigasi');
            }
        }
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            const sidebar = document.getElementById('portalJokiSidebar');
            const button = document.querySelector('[data-pj-sidebar-toggle]');
            if (sidebar && sidebar.classList.contains('is-open')) {
                sidebar.classList.remove('is-open');
                if (button) button.setAttribute('aria-expanded', 'false');
            }
        }
    });
})();
