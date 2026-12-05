(() => {
    'use strict';

    const viewer = document.getElementById('pjMediaViewer');
    const viewerImage = document.getElementById('pjMediaViewerImage');
    const feedback = document.getElementById('taskActionFeedback');
    if (!viewer || !viewerImage) return;

    let scale = 1;
    let returnFocus = null;
    let feedbackTimer = null;

    const showFeedback = (message) => {
        if (!feedback) return;
        feedback.textContent = message;
        window.clearTimeout(feedbackTimer);
        feedbackTimer = window.setTimeout(() => {
            feedback.textContent = '';
        }, 3500);
    };

    const copyText = async (text) => {
        if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(text);
            return;
        }

        const helper = document.createElement('textarea');
        helper.value = text;
        helper.setAttribute('readonly', '');
        helper.style.position = 'fixed';
        helper.style.opacity = '0';
        document.body.appendChild(helper);
        helper.select();
        const copied = document.execCommand('copy');
        helper.remove();
        if (!copied) throw new Error('Clipboard tidak tersedia.');
    };

    const assignmentText = () => {
        const card = document.querySelector('[aria-labelledby="assignment-detail-title"]');
        const assignmentId = card?.dataset.assignmentId || '';
        const title = card?.querySelector('#assignment-detail-title')?.innerText?.trim() || 'Penugasan';
        const details = card?.querySelector('.pj-detail-grid')?.innerText?.trim() || '';
        const instruction = card?.querySelector('.pj-instruction')?.innerText?.trim() || '';
        return [`Penugasan #${assignmentId}: ${title}`, details, instruction, window.location.href]
            .filter(Boolean)
            .join('\n');
    };

    const setZoom = (nextScale) => {
        scale = Math.min(3, Math.max(0.5, nextScale));
        viewerImage.style.transform = `scale(${scale})`;
        viewerImage.setAttribute('aria-label', `Pratinjau gambar, zoom ${Math.round(scale * 100)} persen`);
    };

    const openViewer = (trigger) => {
        const src = trigger.dataset.mediaSrc;
        if (!src) return;
        returnFocus = trigger;
        viewerImage.src = src;
        viewerImage.alt = trigger.dataset.mediaAlt || 'Hasil upload';
        viewer.hidden = false;
        viewer.setAttribute('aria-hidden', 'false');
        document.body.classList.add('pj-media-viewer-open');
        setZoom(1);
        viewer.querySelector('[data-media-action="close"]')?.focus();
    };

    const closeViewer = () => {
        viewer.hidden = true;
        viewer.setAttribute('aria-hidden', 'true');
        viewerImage.removeAttribute('src');
        viewerImage.style.transform = '';
        document.body.classList.remove('pj-media-viewer-open');
        returnFocus?.focus();
    };

    document.addEventListener('click', async (event) => {
        const openButton = event.target.closest('[data-media-open]');
        if (openButton) {
            openViewer(openButton);
            return;
        }

        const taskButton = event.target.closest('[data-task-action]');
        if (taskButton) {
            const action = taskButton.dataset.taskAction;
            try {
                const text = assignmentText();
                if (action === 'copy') {
                    await copyText(text);
                    showFeedback('Ringkasan penugasan disalin.');
                } else if (action === 'share') {
                    if (navigator.share) {
                        await navigator.share({ title: 'Penugasan Joki', text, url: window.location.href });
                    } else {
                        await copyText(window.location.href);
                        showFeedback('Tautan penugasan disalin untuk dibagikan.');
                    }
                }
            } catch (error) {
                if (error.name !== 'AbortError') showFeedback('Aksi tidak dapat dilakukan pada perangkat ini.');
            }
            return;
        }

        const mediaButton = event.target.closest('[data-media-action]');
        if (mediaButton) {
            const action = mediaButton.dataset.mediaAction;
            if (action === 'close') {
                closeViewer();
            } else if (action === 'zoom-in') {
                setZoom(scale + 0.25);
            } else if (action === 'zoom-out') {
                setZoom(scale - 0.25);
            } else if (action === 'copy') {
                try {
                    await copyText(new URL(viewerImage.src, window.location.href).href);
                    showFeedback('Tautan gambar disalin.');
                } catch {
                    showFeedback('Tautan gambar tidak dapat disalin.');
                }
            } else if (action === 'share') {
                const url = new URL(viewerImage.src, window.location.href).href;
                try {
                    if (navigator.share) {
                        await navigator.share({ title: viewerImage.alt || 'Hasil upload', url });
                    } else {
                        await copyText(url);
                        showFeedback('Tautan gambar disalin untuk dibagikan.');
                    }
                } catch (error) {
                    if (error.name !== 'AbortError') showFeedback('Gambar tidak dapat dibagikan.');
                }
            }
        }
    });

    viewer.addEventListener('click', (event) => {
        if (event.target === viewer) closeViewer();
    });

    document.addEventListener('keydown', (event) => {
        if (viewer.hidden) return;
        if (event.key === 'Escape') {
            closeViewer();
            return;
        }
        if (event.key !== 'Tab') return;

        const buttons = [...viewer.querySelectorAll('button:not([disabled])')];
        if (!buttons.length) return;
        const first = buttons[0];
        const last = buttons[buttons.length - 1];
        if (event.shiftKey && document.activeElement === first) {
            event.preventDefault();
            last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
            event.preventDefault();
            first.focus();
        }
    });
})();
