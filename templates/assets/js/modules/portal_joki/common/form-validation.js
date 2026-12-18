(() => {
    "use strict";

    const controlSelector = "input:not([type=hidden]), select, textarea";

    function isControl(target) {
        return target instanceof HTMLElement && target.matches(controlSelector);
    }

    function setInvalid(control) {
        control.classList.add("is-invalid");
        control.setAttribute("aria-invalid", "true");
    }

    function clearInvalid(control) {
        if (!isControl(control) || !control.classList.contains("is-invalid") || !control.checkValidity()) return;

        control.classList.remove("is-invalid");
        if (control.getAttribute("aria-invalid") === "true") {
            control.removeAttribute("aria-invalid");
        }
    }

    document.addEventListener("invalid", (event) => {
        if (isControl(event.target)) setInvalid(event.target);
    }, true);

    ["input", "change"].forEach((eventName) => {
        document.addEventListener(eventName, (event) => clearInvalid(event.target));
    });

    document.addEventListener("reset", (event) => {
        if (!(event.target instanceof HTMLFormElement)) return;

        window.requestAnimationFrame(() => {
            event.target.querySelectorAll(".is-invalid").forEach((control) => {
                if (!isControl(control)) return;
                control.classList.remove("is-invalid");
                if (control.getAttribute("aria-invalid") === "true") {
                    control.removeAttribute("aria-invalid");
                }
            });
        });
    }, true);
})();
