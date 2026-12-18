(() => {
    "use strict";

    const states = new WeakMap();

    function startButtonLoading(button, label) {
        if (!(button instanceof HTMLButtonElement)) return;

        let state = states.get(button);
        if (!state) {
            state = {
                content: button.innerHTML,
                disabled: button.disabled,
                ariaBusy: button.getAttribute("aria-busy"),
                activeCount: 0
            };
            states.set(button, state);
        }

        state.activeCount += 1;
        button.disabled = true;
        button.setAttribute("aria-busy", "true");

        const spinner = document.createElement("span");
        spinner.className = "spinner-border spinner-border-sm me-2";
        spinner.setAttribute("aria-hidden", "true");
        button.replaceChildren(spinner, document.createTextNode(String(label || "Memproses...")));
    }

    function stopButtonLoading(button) {
        const state = button && states.get(button);
        if (!state) return;

        state.activeCount -= 1;
        if (state.activeCount > 0) return;

        button.innerHTML = state.content;
        button.disabled = state.disabled;
        if (state.ariaBusy === null) {
            button.removeAttribute("aria-busy");
        } else {
            button.setAttribute("aria-busy", state.ariaBusy);
        }
        states.delete(button);
    }

    window.PortalJokiLoading = Object.freeze({
        startButtonLoading,
        stopButtonLoading
    });
})();
