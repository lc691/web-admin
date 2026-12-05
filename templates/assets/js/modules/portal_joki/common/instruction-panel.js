/* Shared instruction actions for Admin and Joki detail pages. */
(() => {
  'use strict';
  const panels = document.querySelectorAll('.pj-instruction-panel');
  if (!panels.length) return;

  const copyText = async (value) => {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(value);
      return;
    }
    const field = document.createElement('textarea');
    field.value = value;
    field.setAttribute('readonly', '');
    field.style.position = 'fixed';
    field.style.left = '-9999px';
    document.body.appendChild(field);
    field.select();
    const copied = document.execCommand('copy');
    field.remove();
    if (!copied) throw new Error('Clipboard tidak tersedia.');
  };

  panels.forEach((panel) => {
    const content = panel.querySelector('[data-instruction-content]');
    const feedback = panel.querySelector('[data-instruction-feedback]');
    if (!content) return;
    let feedbackTimer;
    const getText = () => content.textContent ?? '';
    const showFeedback = (message) => {
      if (!feedback) return;
      feedback.textContent = message;
      window.clearTimeout(feedbackTimer);
      feedbackTimer = window.setTimeout(() => { feedback.textContent = ''; }, 3500);
    };

    panel.addEventListener('click', async (event) => {
      const button = event.target.closest('[data-instruction-action]');
      if (!button || !panel.contains(button)) return;
      const action = button.dataset.instructionAction;

      if (action === 'toggle') {
        const expanded = content.classList.toggle('is-expanded');
        content.classList.toggle('is-collapsed', !expanded);
        button.setAttribute('aria-expanded', String(expanded));
        const label = button.querySelector('[data-instruction-toggle-label]');
        const icon = button.querySelector('[data-instruction-icon]');
        if (label) label.textContent = expanded ? 'Kecilkan' : 'Lebarkan';
        if (icon) icon.className = expanded
          ? 'ti ti-arrows-minimize me-1'
          : 'ti ti-arrows-maximize me-1';
        return;
      }

      const instruction = getText();
      if (action === 'copy') {
        try {
          await copyText(instruction);
          showFeedback('Instruksi berhasil disalin.');
        } catch {
          showFeedback('Tidak dapat menyalin instruksi. Silakan salin secara manual.');
        }
      } else if (action === 'share') {
        const shareText = ['Instruksi Penugasan', instruction, '', 'Detail: ' + window.location.href].join('\n');
        window.open('https://wa.me/?text=' + encodeURIComponent(shareText), '_blank', 'noopener,noreferrer');
      }
    });
  });
})();
