/* Pencarian menu lokal; tidak mengubah kontrak sidebar global. */
(function () {
    const input = document.getElementById('jokiMenuSearch');
    const list = document.getElementById('jokiMenuList');
    if (!input || !list) return;

    input.addEventListener('input', function () {
        const keyword = this.value.trim().toLocaleLowerCase('id');
        const items = list.querySelectorAll(':scope > .menu-item');

        items.forEach(function (item) {
            const ownText = (item.innerText + ' ' + (item.dataset.menuSearch || '')).toLocaleLowerCase('id');
            const childItems = item.querySelectorAll('.sub-menu > .menu-item');
            let childMatch = false;

            childItems.forEach(function (child) {
                const match = !keyword || child.innerText.toLocaleLowerCase('id').includes(keyword);
                child.hidden = !match;
                if (match) childMatch = true;
            });

            const match = !keyword || ownText.includes(keyword) || childMatch;
            item.hidden = !match;

            if (keyword && childMatch) {
                const submenu = item.querySelector(':scope > .sub-menu');
                const toggle = item.querySelector(':scope > .menu-dropdown-toggle');
                if (submenu) submenu.classList.add('open');
                if (toggle) toggle.setAttribute('aria-expanded', 'true');
            }
        });
    });
})();
