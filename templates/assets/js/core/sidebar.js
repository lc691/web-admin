// =====================================================
// SIDEBAR - SOUNDON ADMIN
// Final Version
// Support: Nested Dropdown, Mobile, Desktop, Theme
// =====================================================

document.addEventListener('DOMContentLoaded', function () {
    'use strict';

    // =====================================================
    // DOM ELEMENTS
    // =====================================================

    const sidebar = document.getElementById('mainSidebar');
    const sidebarToggleBtns = document.querySelectorAll('.sidebar-toggle');
    const searchForm = document.querySelector('.search-form');
    const themeToggleBtn = document.getElementById('themeToggle');

    if (!sidebar) {
        console.warn('Sidebar element #mainSidebar tidak ditemukan.');
        return;
    }

    const dropdownToggles = document.querySelectorAll('.menu-dropdown-toggle');

    // =====================================================
    // THEME MANAGEMENT
    // =====================================================

    function updateThemeIcon() {
        if (!themeToggleBtn) return;

        const themeIcon = themeToggleBtn.querySelector('.theme-icon');
        if (!themeIcon) return;

        const isDark = document.documentElement.dataset.theme === 'dark' ||
            document.body.classList.contains('dark-theme');
        const isCollapsed = sidebar.classList.contains('collapsed');

        themeIcon.textContent = isCollapsed
            ? (isDark ? 'light_mode' : 'dark_mode')
            : 'dark_mode';

        themeToggleBtn.setAttribute('aria-pressed', String(isDark));
        themeToggleBtn.setAttribute('aria-label', isDark ? 'Aktifkan Light Mode' : 'Aktifkan Dark Mode');
    }

    function applyTheme(theme, persist = false) {
        const normalizedTheme = theme === 'dark' ? 'dark' : 'light';
        const isDark = normalizedTheme === 'dark';

        document.documentElement.dataset.theme = normalizedTheme;
        document.documentElement.setAttribute('data-bs-theme', normalizedTheme);
        document.documentElement.classList.toggle('dark-theme', isDark);
        document.body.classList.toggle('dark-theme', isDark);
        document.body.setAttribute('data-bs-theme', normalizedTheme);

        if (persist) {
            try { localStorage.setItem('theme', normalizedTheme); }
            catch (error) { console.warn('Preferensi tema tidak dapat disimpan:', error); }
        }

        updateThemeIcon();
    }

    function initTheme() {
        let savedTheme = null;
        try { savedTheme = localStorage.getItem('theme'); }
        catch (error) { console.warn('Preferensi tema tidak dapat dibaca:', error); }

        const systemPrefersDark = window.matchMedia &&
            window.matchMedia('(prefers-color-scheme: dark)').matches;
        const initialTheme = savedTheme === 'dark' ||
            (!savedTheme && systemPrefersDark) ? 'dark' : 'light';

        applyTheme(initialTheme, false);
    }

    let themeToggleLocked = false;

    function toggleTheme(event) {
        event?.preventDefault();
        if (themeToggleLocked) return;

        themeToggleLocked = true;
        const currentTheme = document.documentElement.dataset.theme ||
            (document.body.classList.contains('dark-theme') ? 'dark' : 'light');
        applyTheme(currentTheme === 'dark' ? 'light' : 'dark', true);

        // Hindari flicker/race condition ketika tombol diklik sangat cepat.
        window.setTimeout(() => {
            themeToggleLocked = false;
        }, 180);
    }

    // Sinkronkan preferensi antar-tab browser; Admin dan Joki memakai key yang sama.
    window.addEventListener('storage', function (event) {
        if (event.key === 'theme') applyTheme(event.newValue, false);
    });

    // =====================================================
    // DROPDOWN HELPERS
    // =====================================================

    function getTargetMenu(toggle) {
        const target = toggle.getAttribute('data-target');

        if (!target) return null;

        try {
            return document.querySelector(target);
        } catch (error) {
            console.warn('Target dropdown tidak valid:', target);
            return null;
        }
    }

    function updateDropdownIcon(toggle, isOpen) {
        const icon = toggle.querySelector('.menu-dropdown-icon');

        toggle.setAttribute('aria-expanded', String(isOpen));

        if (icon) {
            icon.style.transform = isOpen
                ? 'rotate(180deg)'
                : 'rotate(0deg)';
        }
    }

    function syncDropdownState() {
        dropdownToggles.forEach(toggle => {
            const menu = getTargetMenu(toggle);

            if (!menu) return;

            updateDropdownIcon(
                toggle,
                menu.classList.contains('open')
            );
        });
    }

    // Menutup submenu dan seluruh turunannya.
    function closeMenu(menu) {
        if (!menu) return;

        menu.classList.remove('open');

        const togglesInside = menu.querySelectorAll(
            '.menu-dropdown-toggle'
        );

        togglesInside.forEach(toggle => {
            const childMenu = getTargetMenu(toggle);

            if (childMenu) {
                closeMenu(childMenu);
            }

            toggle.classList.remove('active');
            updateDropdownIcon(toggle, false);
        });
    }

    // Menutup dropdown pada level yang sama saja.
    function closeSiblingMenus(currentToggle) {
        const currentItem = currentToggle.closest('.menu-item');

        if (!currentItem || !currentItem.parentElement) return;

        const parentList = currentItem.parentElement;

        const siblingItems = Array.from(parentList.children)
            .filter(item =>
                item.classList.contains('menu-item') &&
                item !== currentItem
            );

        siblingItems.forEach(item => {
            const siblingToggle = item.querySelector(
                ':scope > .menu-dropdown-toggle'
            );

            if (!siblingToggle) return;

            const siblingMenu = getTargetMenu(siblingToggle);

            if (siblingMenu) {
                closeMenu(siblingMenu);
            }

            siblingToggle.classList.remove('active');
            updateDropdownIcon(siblingToggle, false);
        });
    }

    // =====================================================
    // DROPDOWN TOGGLE
    // =====================================================

    dropdownToggles.forEach(toggle => {
        toggle.addEventListener('click', function (event) {
            event.preventDefault();
            event.stopPropagation();

            const menu = getTargetMenu(this);

            if (!menu) {
                console.warn(
                    'Submenu tidak ditemukan:',
                    this.getAttribute('data-target')
                );
                return;
            }

            const isOpen = menu.classList.contains('open');

            if (isOpen) {
                closeMenu(menu);
                this.classList.remove('active');
            } else {
                // Hanya menutup dropdown saudara pada level yang sama.
                closeSiblingMenus(this);

                menu.classList.add('open');
                this.classList.add('active');
            }

            updateDropdownIcon(this, !isOpen);
        });
    });

    // =====================================================
    // CLOSE ALL DROPDOWNS
    // =====================================================

    function closeAllDropdowns() {
        dropdownToggles.forEach(toggle => {
            const menu = getTargetMenu(toggle);

            if (menu) {
                menu.classList.remove('open');
            }

            // Pertahankan class active dari Jinja untuk penanda halaman aktif.
            updateDropdownIcon(toggle, false);
        });
    }

    // =====================================================
    // SIDEBAR TOGGLE
    // =====================================================

    function toggleSidebar() {
        sidebar.classList.toggle('collapsed');

        const isCollapsed = sidebar.classList.contains('collapsed');

        if (window.innerWidth <= 768) {
            document.body.classList.toggle(
                'sidebar-open',
                !isCollapsed
            );
        }

        if (isCollapsed) {
            closeAllDropdowns();
        }

        updateThemeIcon();
    }

    sidebarToggleBtns.forEach(button => {
        button.addEventListener('click', function (event) {
            event.preventDefault();
            event.stopPropagation();

            toggleSidebar();
        });
    });

    // =====================================================
    // SEARCH FORM
    // =====================================================

    if (searchForm) {
        searchForm.addEventListener('click', function () {
            if (sidebar.classList.contains('collapsed')) {
                sidebar.classList.remove('collapsed');
                updateThemeIcon();

                const searchInput = searchForm.querySelector('input');

                if (searchInput) {
                    setTimeout(() => searchInput.focus(), 100);
                }
            }
        });
    }

    // =====================================================
    // THEME BUTTON
    // =====================================================

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', toggleTheme);
    }

    // =====================================================
    // CLICK OUTSIDE SIDEBAR
    // =====================================================

    document.addEventListener('click', function (event) {
        if (!sidebar.contains(event.target)) {
            closeAllDropdowns();
        }

        // Mobile sidebar overlay
        if (window.innerWidth <= 768) {
            const clickedToggle = event.target.closest('.sidebar-toggle');

            if (
                !sidebar.contains(event.target) &&
                !clickedToggle &&
                !sidebar.classList.contains('collapsed')
            ) {
                sidebar.classList.add('collapsed');
                document.body.classList.remove('sidebar-open');

                closeAllDropdowns();
                updateThemeIcon();
            }
        }
    });

    // =====================================================
    // RESIZE HANDLER
    // =====================================================

    let resizeTimer;

    window.addEventListener('resize', function () {
        clearTimeout(resizeTimer);

        resizeTimer = setTimeout(function () {
            if (window.innerWidth > 768) {
                sidebar.classList.remove('collapsed');
                document.body.classList.remove('sidebar-open');
            } else {
                sidebar.classList.add('collapsed');
                document.body.classList.remove('sidebar-open');
            }

            updateThemeIcon();
        }, 250);
    });

    // =====================================================
    // INITIALIZATION
    // =====================================================

    initTheme();

    // Desktop: sidebar expanded.
    // Mobile: sidebar collapsed.
    if (window.innerWidth > 768) {
        sidebar.classList.remove('collapsed');
    } else {
        sidebar.classList.add('collapsed');
    }

    // Sinkronisasi ikon dengan submenu yang dibuka oleh Jinja.
    syncDropdownState();

    // Jangan mengubah active class dari Jinja.
    // Status menu aktif sudah ditentukan berdasarkan request.url.path.

    console.log('✅ Sidebar initialized successfully! [SIDEBAR-FIX-2026-11-15]');
});
