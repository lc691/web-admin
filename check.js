
    (() => {
    'use strict';

    const body = document.getElementById('assignmentRows');
    const search = document.getElementById('assignmentSearch');
    const statusFilter = document.getElementById('assignmentStatus');
    const alertBox = document.getElementById('assignmentAlert');
    const count = document.getElementById('assignmentCount');
    const refreshButton = document.getElementById('refreshAssignments');
    const statCards = document.querySelectorAll('[data-assignment-status]');

    if (!body || !search || !statusFilter || !alertBox || !count || !refreshButton) {
        return;
    }

    const API_URL = '/portal-joki/penugasan/data';
    const DETAIL_URL = '/portal-joki/penugasan/';

    const STATUS = {
        0: { label: 'Pending', color: 'warning' },
        1: { label: 'Upload', color: 'info' },
        2: { label: 'Revisi', color: 'danger' },
        3: { label: 'Selesai', color: 'success' }
    };

    let rows = [];
    let searchTimer = null;
    let requestController = null;

    const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    })[char]);

    const getStatus = (value) => STATUS[Number(value)] || {
        label: 'Lainnya',
        color: 'secondary'
    };

    // Format tanggal dan nama hari dalam bahasa Indonesia.
    const formatAssignmentDate = (value) => {
        if (!value) {
            return { date: '-', day: '' };
        }

        const match = String(value).match(/^(\d{4})-(\d{2})-(\d{2})/);

        if (!match) {
            return { date: String(value), day: '' };
        }

        const [, year, month, day] = match;
        const date = new Date(Number(year), Number(month) - 1, Number(day));

        if (
            date.getFullYear() !== Number(year) ||
            date.getMonth() !== Number(month) - 1 ||
            date.getDate() !== Number(day)
        ) {
            return { date: String(value), day: '' };
        }

        const weekdays = [
            'Minggu', 'Senin', 'Selasa', 'Rabu',
            'Kamis', 'Jumat', 'Sabtu'
        ];

        return {
            date: `${day}/${month}/${year}`,
            day: weekdays[date.getDay()]
        };
    };

    const showError = (message) => {
        alertBox.textContent = message;
        alertBox.classList.remove('d-none');
    };

    const hideError = () => {
        alertBox.classList.add('d-none');
        alertBox.textContent = '';
    };

    function updateStats(stats) {
        const values = {
            Total: stats.total,
            Pending: stats.pending,
            Upload: stats.upload,
            Revisi: stats.revisi,
            Selesai: stats.selesai
        };
        Object.entries(values).forEach(([key, value]) => {
            const element = document.getElementById(`assignmentStat${key}`);
            if (element) element.textContent = Number(value || 0).toLocaleString('id-ID');
        });
    }

    function setActiveStat(status) {
        statCards.forEach((card) => {
            const active = card.dataset.assignmentStatus === status;
            card.classList.toggle('is-active', active);
            card.setAttribute('aria-pressed', String(active));
        });
    }

    function render() {
        const query = search.value.trim().toLocaleLowerCase();
        const selectedStatus = statusFilter.value;

        const filtered = rows.filter((row) => {
            const matchesStatus =
                !selectedStatus || String(row.status) === selectedStatus;

            const matchesQuery =
                !query || JSON.stringify(row).toLocaleLowerCase().includes(query);

            return matchesStatus && matchesQuery;
        });

        if (!filtered.length) {
            body.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center text-muted py-4">
                        Tidak ada penugasan yang cocok.
                    </td>
                </tr>
            `;
        } else {
            body.innerHTML = filtered.map((row) => {
                const status = getStatus(row.status);
                const tanggal = formatAssignmentDate(row.tanggal);

                return `
                    <tr>
                        <td>
                            <small class="d-block text-muted">
                                ${escapeHtml(tanggal.date)}
                            </small>
                            ${tanggal.day ? `
                                <small class="d-block text-muted">
                                    ${escapeHtml(tanggal.day)}
                                </small>
                            ` : ''}
                        </td>
                        <td>${escapeHtml(row.kloter_nama || '-')}</td>
                        <td>
                            <span class="text-nowrap">
                                ${escapeHtml(row.absen_awal || '-')}–${escapeHtml(row.absen_akhir || '-')}
                            </span>
                        </td>
                        <td>${escapeHtml(row.target_judul ?? 0)}</td>
                        <td>${escapeHtml(row.deadline || '-')}</td>
                        <td>
                            <span class="badge bg-${status.color}">
                                ${status.label}
                            </span>
                        </td>
                        <td class="text-end">
                            <a class="btn btn-sm btn-outline-primary"
                               href="${DETAIL_URL}${encodeURIComponent(row.id)}">
                                <i class="ti ti-eye me-1"></i>Detail
                            </a>
                        </td>
                    </tr>
                `;
            }).join('');
        }

        count.textContent = `${filtered.length} penugasan`;
    }

    function setLoading(loading) {
        if (loading) {
            window.PortalJokiLoading.startButtonLoading(refreshButton, 'Memuat...');
        } else {
            window.PortalJokiLoading.stopButtonLoading(refreshButton);
        }
    }

    async function load() {
        if (requestController) {
            requestController.abort();
        }

        const controller = new AbortController();
        requestController = controller;

        setLoading(true);
        hideError();

        body.innerHTML = `
            <tr>
                <td colspan="7" class="text-center py-4">
                    <span class="spinner-border spinner-border-sm me-2" role="status"></span>
                    Memuat data...
                </td>
            </tr>
        `;

        try {
            const response = await fetch(API_URL, {
                method: 'GET',
                headers: { Accept: 'application/json' },
                credentials: 'same-origin',
                signal: controller.signal
            });

            let payload;
            try {
                payload = await response.json();
            } catch {
                throw new Error('Respons server tidak valid.');
            }

            if (!response.ok || !payload.success) {
                throw new Error(
                    payload.message || `Gagal memuat penugasan (${response.status})`
                );
            }

            rows = Array.isArray(payload.data) ? payload.data : [];
            updateStats(payload.stats || {});
            render();

        } catch (error) {
            if (error.name === 'AbortError') {
                return;
            }

            body.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center text-danger py-4">
                        Data penugasan gagal dimuat.
                    </td>
                </tr>
            `;

            showError(error.message || 'Terjadi kesalahan saat memuat data.');

        } finally {
            if (requestController === controller) {
                requestController = null;
                setLoading(false);
            }
        }
    }

    search.addEventListener('input', () => {
        clearTimeout(searchTimer);
        searchTimer = setTimeout(render, 200);
    });

    statusFilter.addEventListener('change', () => {
        setActiveStat(statusFilter.value);
        render();
    });
    statCards.forEach((card) => {
        card.addEventListener('click', () => {
            statusFilter.value = card.dataset.assignmentStatus;
            setActiveStat(statusFilter.value);
            render();
        });
    });
    refreshButton.addEventListener('click', load);

    load();
})();

