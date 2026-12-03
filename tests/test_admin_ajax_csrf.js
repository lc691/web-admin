"use strict";

const assert = require("node:assert/strict");
const fetchWithCsrf = require("../static/js/portal_joki_admin_csrf.js");

function setToken(value) {
    global.document = {
        getElementById(id) {
            assert.equal(id, "portalJokiCsrfToken");
            return value === null ? null : { dataset: { token: value } };
        }
    };
}

async function run() {
    let captured;
    global.fetch = (url, options) => {
        captured = { url, options };
        return Promise.resolve({ ok: true });
    };

    setToken("session-csrf-token");
    const jsonPayload = JSON.stringify({ action: "update", value: 17 });
    const jsonHeaders = new Headers({
        "Content-Type": "application/json",
        "X-Requested-With": "XMLHttpRequest"
    });
    await fetchWithCsrf("/admin/api/item", {
        method: "PATCH",
        headers: jsonHeaders,
        body: jsonPayload
    });
    assert.equal(captured.options.body, jsonPayload);
    assert.equal(captured.url, "/admin/api/item");
    assert.equal(captured.options.headers.get("X-CSRF-Token"), "session-csrf-token");
    assert.equal(captured.options.headers.get("Content-Type"), "application/json");
    assert.equal(captured.options.headers.get("X-Requested-With"), "XMLHttpRequest");

    const formData = new FormData();
    formData.append("status", "1");
    await fetchWithCsrf("/admin/api/form", { method: "POST", body: formData });
    assert.strictEqual(captured.options.body, formData);
    assert.equal(captured.options.headers.get("X-CSRF-Token"), "session-csrf-token");
    assert.equal(captured.options.headers.has("Content-Type"), false);

    setToken(null);
    let fetchCalled = false;
    global.fetch = (url, options) => {
        fetchCalled = true;
        captured = { url, options };
        return Promise.resolve({ ok: true });
    };
    await assert.rejects(
        fetchWithCsrf("/admin/api/item", { method: "DELETE" }),
        /CSRF validation failed/
    );
    assert.equal(fetchCalled, false);

    await fetchWithCsrf("/admin/api/read-only");
    assert.equal(fetchCalled, true);
    assert.equal(
        new Headers(captured.options.headers || {}).has("X-CSRF-Token"),
        false
    );
}

run().then(() => {
    console.log("PASS: CSRF header, JSON/FormData preservation, missing token, and GET behavior.");
}).catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
