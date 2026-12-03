(function (root) {
    "use strict";

    const MUTATING_METHODS = new Set(["POST", "PUT", "PATCH", "DELETE"]);

    function portalJokiAdminFetch(input, init) {
        const options = Object.assign({}, init || {});
        const method = String(options.method || (input && input.method) || "GET").toUpperCase();

        if (!MUTATING_METHODS.has(method)) {
            return root.fetch(input, options);
        }

        const tokenElement = root.document
            ? root.document.getElementById("portalJokiCsrfToken")
            : null;
        const token = tokenElement && tokenElement.dataset
            ? tokenElement.dataset.token
            : "";

        if (typeof token !== "string" || !token) {
            return Promise.reject(new Error("CSRF validation failed."));
        }

        const headers = new root.Headers(options.headers || {});
        headers.set("X-CSRF-Token", token);
        options.headers = headers;

        return root.fetch(input, options);
    }

    root.portalJokiAdminFetch = portalJokiAdminFetch;

    if (typeof module !== "undefined" && module.exports) {
        module.exports = portalJokiAdminFetch;
    }
})(typeof window !== "undefined" ? window : globalThis);
