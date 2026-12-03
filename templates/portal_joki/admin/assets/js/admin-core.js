/* Portal Joki Admin shared browser utilities. Feature-specific behavior stays in module scripts. */
(function (window, document) {
  'use strict';
  if (window.PortalJokiAdmin) return;

  const api = {
    qs(selector, scope) { return (scope || document).querySelector(selector); },
    qsa(selector, scope) { return Array.from((scope || document).querySelectorAll(selector)); },
    ready(callback) {
      if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', callback, { once: true });
      else callback();
    },
    debounce(callback, wait) {
      let timer;
      return function (...args) {
        const context = this;
        window.clearTimeout(timer);
        timer = window.setTimeout(() => callback.apply(context, args), wait || 250);
      };
    },
    escapeHTML(value) {
      return String(value == null ? '' : value).replace(/[&<>"']/g, char => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
      }[char]));
    },
    formatNumber(value, locale) {
      const number = Number(value);
      return Number.isFinite(number) ? new Intl.NumberFormat(locale || 'id-ID').format(number) : '0';
    },
    formatCurrency(value, currency, locale) {
      const number = Number(value);
      return new Intl.NumberFormat(locale || 'id-ID', {
        style: 'currency', currency: currency || 'IDR', maximumFractionDigits: 0
      }).format(Number.isFinite(number) ? number : 0);
    },
    on(target, eventName, selector, handler) {
      const root = typeof target === 'string' ? document.querySelector(target) : (target || document);
      if (!root || typeof handler !== 'function') return function () {};
      const listener = function (event) {
        const matched = event.target && event.target.closest(selector);
        if (matched && root.contains(matched)) handler.call(matched, event, matched);
      };
      root.addEventListener(eventName, listener);
      return function () { root.removeEventListener(eventName, listener); };
    },
    setBusy(element, busy, busyLabel) {
      if (!element) return;
      if (busy) {
        if (!element.hasAttribute('data-pj-original-html')) {
          element.setAttribute('data-pj-original-html', element.innerHTML);
        }
        element.disabled = true;
        element.setAttribute('aria-busy', 'true');
        if (busyLabel) element.textContent = busyLabel;
      } else {
        const original = element.getAttribute('data-pj-original-html');
        if (original !== null) { element.innerHTML = original; element.removeAttribute('data-pj-original-html'); }
        element.disabled = false;
        element.removeAttribute('aria-busy');
      }
    },
    async copyText(value) {
      const text = String(value == null ? '' : value);
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(text);
        return true;
      }
      const field = document.createElement('textarea');
      field.value = text;
      field.setAttribute('readonly', '');
      field.style.position = 'fixed';
      field.style.opacity = '0';
      document.body.appendChild(field);
      field.select();
      const copied = document.execCommand('copy');
      field.remove();
      if (!copied) throw new Error('Browser tidak mengizinkan penyalinan teks.');
      return true;
    },
    notify(message, type) {
      document.dispatchEvent(new CustomEvent('pj:notify', {
        detail: { message: String(message || ''), type: type || 'info' }
      }));
    }
  };

  window.PortalJokiAdmin = Object.freeze(api);
})(window, document);
