#!/usr/bin/env python3
"""Create a ZIP of Portal Joki plus transitive internal Python imports and template dependencies."""
import argparse
import ast
import re
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path("/opt/web-admin").resolve()
APP = ROOT / "app"
TPL = ROOT / "templates"

SKIP_DIRS = {
    "__pycache__", ".git", ".venv", "venv", "node_modules",
    "media", "storage", "logs", "log",
    ".pytest_cache", ".mypy_cache", ".ruff_cache",
}
SKIP_NAMES = {".env", ".env.local", ".env.production", ".DS_Store"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".log", ".sqlite", ".db"}

JINJA = re.compile(r"""{%\s*(?:extends|include|import|from)\s+["']([^"']+)["']""")
HTML = re.compile(r"""["']([^"'\n]+\.html)["']""")
ATTR = re.compile(r"""(?:src|href)\s*=\s*["']([^"']+)["']""", re.I)
CSS_REF = re.compile(r"""(?:@import\s+(?:url\()?|url\()\s*["']?([^"')\s;]+)""", re.I)
JS_REF = re.compile(r"""(?:import\s+(?:[^;]*?\s+from\s+)?|require\()\s*["'](\.?\.?/[^"']+)["']""")

def excluded(p):
    return (any(x in SKIP_DIRS for x in p.parts)
            or p.name in SKIP_NAMES
            or p.suffix.lower() in SKIP_SUFFIXES
            or p.suffix.lower() in {".pem", ".key", ".p12", ".pfx"})

def add(p, files):
    try:
        p = p.resolve()
        p.relative_to(ROOT)
    except (ValueError, OSError):
        return False
    if not p.is_file() or excluded(p) or p in files:
        return False
    files.add(p)
    return True

def module_files(name):
    if not name.startswith("app."):
        return []
    p = ROOT.joinpath(*name.split("."))
    return [x for x in (p.with_suffix(".py"), p / "__init__.py") if x.is_file()]

def imports_of(path):
    out = set()
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeError, OSError):
        return out
    parts = list(path.relative_to(ROOT).with_suffix("").parts)
    package = parts[:-1]
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                out.update(module_files(a.name))
        elif isinstance(n, ast.ImportFrom):
            if n.level:
                base = package[:max(0, len(package) - n.level + 1)]
                if n.module:
                    base += n.module.split(".")
                name = ".".join(base)
            else:
                name = n.module or ""
            out.update(module_files(name))
            if name.startswith("app."):
                for a in n.names:
                    if a.name != "*":
                        out.update(module_files(name + "." + a.name))
    return out

def template_path(name):
    p = (TPL / name.lstrip("/")).resolve()
    try:
        p.relative_to(TPL.resolve())
    except ValueError:
        return None
    return p if p.is_file() else None

def asset_path(ref, source):
    ref = ref.strip()
    if not ref or ref.startswith(("#", "data:", "http:", "https:", "//", "mailto:", "javascript:")):
        return None
    candidates = []
    if ref.startswith("/assets/"):
        candidates.append(TPL / ref.lstrip("/"))
    candidates.extend([TPL / ref.lstrip("/"), source.parent / ref])
    for p in candidates:
        if p.is_file():
            return p.resolve()
    return None

def read_text(p):
    try:
        return p.read_text(encoding="utf-8")
    except (UnicodeError, OSError):
        return ""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", help="Output ZIP path")
    args = ap.parse_args()
    if not APP.is_dir() or not TPL.is_dir():
        raise SystemExit("Folder app/ atau templates/ tidak ditemukan di /opt/web-admin.")

    files, py_queue = set(), []
    # Semua file Python di Portal Joki menjadi titik awal.
    for p in (APP / "portal_joki").rglob("*.py"):
        if add(p, files):
            py_queue.append(p.resolve())

    # Sertakan file registrasi router sebagai konteks, tetapi jangan telusuri
    # semua import-nya karena file ini dapat mendaftarkan aplikasi lain juga.
    route_registry = APP / "core" / "routes.py"
    add(route_registry, files)

    # Tutup dependensi import internal app.* secara transitif.
    seen_py = set()
    while py_queue:
        current = py_queue.pop()
        if current in seen_py:
            continue
        seen_py.add(current)
        for dep in imports_of(current):
            if add(dep, files) and dep.suffix == ".py":
                py_queue.append(dep)

    # Template Portal Joki, layout Portal Joki, dan sidebar khusus Portal Joki.
    template_queue = []
    for folder in (
        TPL / "portal_joki",
        TPL / "base" / "portal_joki",
        TPL / "partials" / "sidebar" / "portal_joki",
    ):
        if folder.is_dir():
            for p in folder.rglob("*.html"):
                if add(p, files):
                    template_queue.append(p.resolve())

    # Template yang disebut dalam source Python terpilih.
    for p in list(files):
        if p.suffix == ".py":
            for name in HTML.findall(read_text(p)):
                dep = template_path(name)
                if dep and add(dep, files):
                    template_queue.append(dep.resolve())

    # Telusuri Jinja extends/include/import dan aset HTML secara rekursif.
    seen_tpl, asset_queue = set(), []
    while template_queue:
        p = template_queue.pop()
        if p in seen_tpl:
            continue
        seen_tpl.add(p)
        text = read_text(p)
        for name in JINJA.findall(text):
            dep = template_path(name)
            if dep and add(dep, files):
                template_queue.append(dep.resolve())
        for ref in ATTR.findall(text):
            dep = asset_path(ref, p)
            if dep and add(dep, files):
                asset_queue.append(dep.resolve())

    # Telusuri referensi relatif CSS/JS (import, url, require).
    seen_assets = set()
    while asset_queue:
        p = asset_queue.pop()
        if p in seen_assets:
            continue
        seen_assets.add(p)
        text = read_text(p)
        refs = []
        if p.suffix.lower() == ".css":
            refs.extend(CSS_REF.findall(text))
        elif p.suffix.lower() in {".js", ".mjs"}:
            refs.extend(JS_REF.findall(text))
        for ref in refs:
            if ref.startswith(("data:", "http:", "https:", "//", "#")):
                continue
            dep = (p.parent / ref).resolve()
            try:
                dep.relative_to(ROOT)
            except ValueError:
                continue
            if add(dep, files):
                asset_queue.append(dep)

    output = Path(args.output).resolve() if args.output else (
        ROOT / f"portal_joki_dependencies_{datetime.now():%Y%m%d_%H%M}.zip"
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    entries = sorted(files, key=lambda p: p.relative_to(ROOT).as_posix())
    manifest = [
        "PORTAL JOKI DEPENDENCY ZIP",
        f"Generated: {datetime.now().isoformat(timespec='seconds')}",
        f"Project root: {ROOT}",
        f"Total files: {len(entries)}",
        "",
        *[p.relative_to(ROOT).as_posix() for p in entries],
        "",
        "Excluded: .env files, private-key files, caches, logs, virtualenv, uploads/media/storage.",
        "Review app/core/config.py and other configuration files for hard-coded credentials before sharing.",
        "Dynamic imports, runtime-generated template names, and dynamically assembled asset URLs may need manual additions.",
    ]
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in entries:
            z.write(p, p.relative_to(ROOT).as_posix())
        z.writestr("PORTAL_JOKI_DEPENDENCY_MANIFEST.txt", "\n".join(manifest))
    print(f"ZIP: {output}")
    print(f"Total file: {len(entries)}")
    print("Periksa manifest dan konfigurasi sensitif sebelum membagikan ZIP.")

if __name__ == "__main__":
    main()
