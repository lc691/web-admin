const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const templatePath = path.join(
    __dirname,
    '..',
    'templates',
    'portal_joki',
    'admin',
    'calendar',
    '_scripts.html',
);
const template = fs.readFileSync(templatePath, 'utf8');
const scriptBlocks = [...template.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)];
assert.equal(scriptBlocks.length, 2, 'calendar scripts should remain present');

const innerHtmlWrites = [];
const elements = new Map();
const documentListeners = new Map();
const modalInstances = [];
let fetchData = null;
let fetchCalls = [];
let alertCalls = 0;
let modalShowCalls = 0;
let modalHideCalls = 0;

class FakeElement {
    constructor(tagName) {
        this.tagName = tagName.toUpperCase();
        this.children = [];
        this.listeners = new Map();
        this.attributes = new Map();
        this.style = {};
        this.className = '';
        this.href = '';
        this.title = '';
        this._text = '';
    }

    get lastChild() {
        return this.children.at(-1) ?? null;
    }

    set textContent(value) {
        this._text = String(value ?? '');
        this.children = [];
    }

    get textContent() {
        return this._text + this.children.map(child => child.textContent).join('');
    }

    set innerHTML(value) {
        innerHtmlWrites.push(String(value));
        throw new Error('innerHTML must not be used by calendar rendering');
    }

    appendChild(child) {
        this.children.push(child);
        return child;
    }

    append(...children) {
        for (const child of children) this.appendChild(child);
    }

    replaceChildren(...children) {
        this._text = '';
        this.children = [];
        this.append(...children);
    }

    setAttribute(name, value) {
        this.attributes.set(name, String(value));
    }

    getAttribute(name) {
        return this.attributes.get(name) ?? null;
    }

    addEventListener(type, listener) {
        const listeners = this.listeners.get(type) ?? [];
        listeners.push(listener);
        this.listeners.set(type, listeners);
    }

    dispatch(type, event = {}) {
        for (const listener of this.listeners.get(type) ?? []) {
            listener({ type, target: this, ...event });
        }
    }

    click() {
        this.dispatch('click');
    }
}

for (const id of [
    'dayDetailModal',
    'detailLoading',
    'detailContent',
    'detailDate',
    'detailTotalCount',
    'detailViewAllBtn',
]) {
    elements.set(id, new FakeElement('div'));
}

const document = {
    getElementById(id) {
        if (!elements.has(id)) elements.set(id, new FakeElement('div'));
        return elements.get(id);
    },
    createElement(tagName) {
        return new FakeElement(tagName);
    },
    addEventListener(type, listener) {
        const listeners = documentListeners.get(type) ?? [];
        listeners.push(listener);
        documentListeners.set(type, listeners);
    },
    dispatch(type, event = {}) {
        for (const listener of documentListeners.get(type) ?? []) {
            listener({ type, ...event });
        }
    },
};

class FakeModal {
    constructor(element) {
        this.element = element;
        modalInstances.push(this);
    }

    show() {
        modalShowCalls += 1;
    }

    hide() {
        modalHideCalls += 1;
    }

    static getInstance(element) {
        return [...modalInstances].reverse().find(modal => modal.element === element) ?? null;
    }
}

const sandbox = {
    document,
    window: { location: { href: '' } },
    bootstrap: { Modal: FakeModal },
    console: { log() {}, error() {} },
    URLSearchParams,
    Date,
    alert() { alertCalls += 1; },
    async fetch(url) {
        fetchCalls.push(String(url));
        return { json: async () => fetchData };
    },
};
vm.createContext(sandbox);

const firstScript = scriptBlocks[0][1]
    .replaceAll('{{ year }}', '2026')
    .replaceAll('{{ month }}', '4');
vm.runInContext(firstScript, sandbox, { filename: '_scripts.html:calendar' });
vm.runInContext(scriptBlocks[1][1], sandbox, { filename: '_scripts.html:day-detail' });

function allElements(root) {
    return [root, ...root.children.flatMap(child => allElements(child))];
}

function findElement(root, predicate) {
    return allElements(root).find(predicate) ?? null;
}

async function flushFetch() {
    await new Promise(resolve => setImmediate(resolve));
    await new Promise(resolve => setImmediate(resolve));
}

async function main() {
    const xssPayloads = [
        '<script>alert(1)</script>',
        '<img src=x onerror=alert(1)>',
        '"><svg onload=alert(1)>',
    ];
    fetchData = {
        success: true,
        tanggal: '2026-04-15',
        stats: { total: 1, pending: 0, upload: 1, revisi: 0, selesai: 0, progress: 75 },
        data: [{
            id: 123,
            joki_id: 7,
            joki_nama: xssPayloads[0],
            joki_kode: xssPayloads[1],
            kloter_nama: xssPayloads[2],
            status: 1,
        }],
    };

    sandbox.showDayDetail('2026-04-15');
    await flushFetch();

    const content = document.getElementById('detailContent');
    const contentText = content.textContent;
    for (const payload of xssPayloads) {
        assert.ok(contentText.includes(payload), `payload should appear literally: ${payload}`);
    }
    assert.equal(alertCalls, 0, 'payload handlers must not execute');
    assert.deepEqual(innerHtmlWrites, [], 'renderer must not assign HTML strings');
    assert.ok(!allElements(content).some(element => ['SCRIPT', 'IMG', 'SVG'].includes(element.tagName)));
    assert.ok(allElements(content).some(element => element.tagName === 'TABLE'));
    assert.ok(allElements(content).some(element => element.tagName === 'A' && element.href.includes('/penugasan/123')));
    assert.equal(modalShowCalls, 1, 'calendar detail modal should open');
    assert.ok(fetchCalls[0].includes('date_str=2026-04-15'));

    fetchData = {
        success: true,
        tanggal: '2026-04-16',
        stats: { total: 1, pending: 1, upload: 0, revisi: 0, selesai: 0, progress: 0 },
        data: [{
            id: 124,
            joki_id: 8,
            joki_nama: 'Nama Joki Normal',
            joki_kode: 'JOKI-008',
            kloter_nama: 'Kloter Reguler',
            status: 0,
        }],
    };
    sandbox.showDayDetail('2026-04-16');
    await flushFetch();
    const normalText = content.textContent;
    for (const expected of ['Nama Joki Normal', 'JOKI-008', 'Kloter Reguler', 'Pending']) {
        assert.ok(normalText.includes(expected), `normal calendar data should remain visible: ${expected}`);
    }
    assert.ok(allElements(content).some(element => element.tagName === 'A' && element.href.includes('/penugasan/124')));

    sandbox.showError(xssPayloads[2]);
    assert.ok(content.textContent.includes(xssPayloads[2]), 'API error text should render literally');
    assert.equal(alertCalls, 0);
    assert.deepEqual(innerHtmlWrites, []);
    const retryButton = findElement(content, element => element.tagName === 'BUTTON' && element.textContent.includes('Coba Lagi'));
    assert.ok(retryButton, 'retry button should remain present');
    const callsBeforeRetry = fetchCalls.length;
    retryButton.click();
    await flushFetch();
    assert.equal(fetchCalls.length, callsBeforeRetry + 1, 'retry should reload the selected day');
    assert.equal(modalShowCalls, 3, 'retry should continue using the modal flow');

    document.dispatch('DOMContentLoaded');
    document.dispatch('keydown', { key: 'Escape' });
    assert.equal(modalHideCalls, 1, 'Escape should continue to close the modal');

    sandbox.renderDayDetail({ success: true, tanggal: '2026-04-17', stats: {}, data: [] });
    assert.ok(content.textContent.includes('Tidak Ada Tugas'));
    assert.ok(content.textContent.includes('Tidak ada penugasan pada tanggal ini.'));
    assert.deepEqual(innerHtmlWrites, []);

    console.log('PASS: payloads render as text; calendar detail, links, retry, empty state, and modal interactions work.');
}

main().catch(error => {
    console.error(error);
    process.exitCode = 1;
});
