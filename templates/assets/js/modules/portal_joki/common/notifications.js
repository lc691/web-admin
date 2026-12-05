(function () {
  "use strict";

  function init(widget) {
    const api = widget.dataset.api;
    const list = widget.querySelector("[data-notification-list]");
    const badge = widget.querySelector("[data-notification-count]");
    const summary = widget.querySelector("[data-notification-summary]");
    if (!api || !list || !badge) return;

    function showMessage(text) {
      list.replaceChildren();
      const empty = document.createElement("div");
      empty.className = "px-3 py-4 text-center text-muted small";
      empty.textContent = text;
      list.appendChild(empty);
    }

    function render(payload) {
      const count = Number(payload.unread_count || 0);
      badge.textContent = count > 99 ? "99+" : String(count);
      badge.classList.toggle("d-none", count < 1);
      if (summary) summary.textContent = count ? `${count} belum dibaca` : "Terbaru";
      list.replaceChildren();
      const entries = Array.isArray(payload.notifications) ? payload.notifications : [];
      if (!entries.length) {
        showMessage("Belum ada notifikasi.");
        return;
      }
      entries.forEach((entry) => {
        const link = document.createElement("a");
        let target;
        try { target = new URL(entry.url || "#", window.location.origin); } catch (_) { target = null; }
        link.href = target && target.origin === window.location.origin ? target.pathname + target.search + target.hash : "#";
        link.className = `notification-item d-block px-3 py-2 border-bottom text-reset text-decoration-none${entry.is_read ? "" : " is-unread"}`;
        link.dataset.notificationId = String(entry.id);
        const title = document.createElement("strong");
        title.className = "d-block small";
        title.textContent = entry.title || "Notifikasi";
        const message = document.createElement("span");
        message.className = "d-block small text-muted mt-1";
        message.textContent = entry.message || "";
        const date = document.createElement("time");
        date.className = "d-block text-muted mt-1 notification-date";
        if (entry.created_at) {
          const parsed = new Date(entry.created_at);
          if (!Number.isNaN(parsed.getTime())) {
            date.dateTime = parsed.toISOString();
            date.textContent = new Intl.DateTimeFormat("id-ID", { dateStyle: "medium", timeStyle: "short" }).format(parsed);
          }
        }
        link.append(title, message, date);
        link.addEventListener("click", async (event) => {
          event.preventDefault();
          if (!entry.is_read) {
            try {
              await fetch(`${api}/${encodeURIComponent(entry.id)}/read`, {
                method: "POST",
                credentials: "same-origin",
                headers: { "X-CSRF-Token": widget.dataset.csrfToken || "" }
              });
            } catch (_) { /* Keep navigation available if read tracking is offline. */ }
          }
          if (link.href && link.getAttribute("href") !== "#") window.location.assign(link.href);
          else refresh();
        });
        list.appendChild(link);
      });
    }

    async function refresh() {
      try {
        const response = await fetch(api, { credentials: "same-origin", headers: { Accept: "application/json" } });
        if (!response.ok) throw new Error("request failed");
        const payload = await response.json();
        if (payload.success) render(payload);
        else showMessage("Notifikasi belum dapat dimuat.");
      } catch (_) {
        showMessage("Notifikasi belum dapat dimuat.");
      }
    }

    widget.addEventListener("show.bs.dropdown", refresh);
    refresh();
    window.setInterval(() => { if (!document.hidden) refresh(); }, 45000);
  }

  document.querySelectorAll("[data-notification-widget]").forEach(init);
})();
