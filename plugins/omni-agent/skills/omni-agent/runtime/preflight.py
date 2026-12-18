"""OmniAgent preflight: find the blueprint folder and the shared key file.

Python 3 standard library only. No network calls. Never prints, stores or returns a
secret value: the key file is read line by line and only the part before '=' is kept,
plus a flag saying whether the value is empty.

Usage:
  python preflight.py --project <dir> [--blueprint <path>] [--json]

Exit code is always 0 when the script itself ran; the decision is in the output.
"""
import argparse
import difflib
import json
import os
import re
import sys
from pathlib import Path

CRED_ENV_VAR = "SECRET_PATH_API_KEYS_AGENT"
BLUEPRINT_ENV_VAR = "OMNI_BLUEPRINT_DIR"
BLUEPRINT_DIR_NAMES = ("blueprint", "blueprints", "docs/blueprint", "docs/blueprints", ".omni/blueprint")
MAX_FILES = 500
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".ipynb_checkpoints"}

# Service tokens used to group keys and to spot misspellings (KAGGEL -> KAGGLE).
SERVICES = {
    "huggingface": ("HUGGINGFACE", "HF"),
    "kaggle": ("KAGGLE",),
    "groq": ("GROQ",),
    "openai": ("OPENAI",),
    "anthropic": ("ANTHROPIC", "CLAUDE"),
    "gemini": ("GEMINI", "GOOGLE"),
    "mistral": ("MISTRAL",),
    "cohere": ("COHERE",),
    "together": ("TOGETHER",),
    "openrouter": ("OPENROUTER",),
    "aws": ("AWS",),
    "github": ("GITHUB", "GH"),
    "pinecone": ("PINECONE",),
    "qdrant": ("QDRANT",),
    "tavily": ("TAVILY",),
    "serpapi": ("SERPAPI", "SERP"),
    "wandb": ("WANDB",),
    "roboflow": ("ROBOFLOW",),
}

KINDS = {
    "text": {".md", ".txt", ".rst", ".markdown", ".yaml", ".yml", ".toml", ".json", ".html", ".htm"},
    "pdf": {".pdf"},
    "word": {".docx", ".doc", ".odt", ".rtf"},
    "slides": {".pptx", ".ppt", ".odp"},
    "sheet": {".xlsx", ".xls", ".csv", ".tsv", ".ods"},
    "image": {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".bmp"},
    "notebook": {".ipynb"},
    "code": {".py", ".js", ".ts", ".tsx", ".jsx", ".sql", ".sh", ".ps1", ".r", ".java", ".go", ".cpp", ".c"},
    "diagram": {".drawio", ".mmd", ".puml", ".excalidraw"},
}
SECRET_FILE_RE = re.compile(r"(^\.env(\..*)?$)|(\.(pem|key|p12|pfx)$)|(^id_(rsa|ed25519)$)|(^credentials(\.json)?$)|(^kaggle\.json$)", re.I)
KEY_LINE_RE = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_.\-]*)\s*=\s*(.*)$")


def _strip_quotes(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1].strip()
    return value


def _user_env_windows(name):
    """Read a user-level env var from the registry (set after the session started)."""
    if os.name != "nt":
        return None
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            value, _ = winreg.QueryValueEx(k, name)
            return str(value)
    except OSError:
        return None


def _env(name):
    value = os.environ.get(name)
    source = "process environment"
    if not value:
        value = _user_env_windows(name)
        source = "Windows user environment (registry)"
    if not value:
        return None, None
    return os.path.expandvars(_strip_quotes(value)), source


def _to_local_path(raw):
    """Accept D:\\x\\.env on Windows, and translate it for Git Bash / WSL style hosts."""
    p = Path(raw).expanduser()
    if p.exists() or os.name == "nt":
        return p
    m = re.match(r"^([A-Za-z]):[\\/](.*)$", raw)
    if m:
        drive, rest = m.group(1).lower(), m.group(2).replace("\\", "/")
        for prefix in (f"/{drive}/", f"/mnt/{drive}/", f"/cygdrive/{drive}/"):
            cand = Path(prefix + rest)
            if cand.exists():
                return cand
    return p


def find_credential_file(project):
    raw, source = _env(CRED_ENV_VAR)
    result = {"variable": CRED_ENV_VAR, "variable_found": bool(raw), "variable_source": source}
    if raw:
        p = _to_local_path(raw)
        result["path"] = str(p)
        if p.is_dir():
            p = p / ".env"
            result["path"] = str(p)
            result["note"] = "variable names a folder; using .env inside it"
        if p.is_file():
            result.update(status="found", origin="shared key file")
            return result, p
        result.update(status="missing", note=result.get("note", "") or "variable is set but the file does not exist here")
    fallback = Path(project) / ".env"
    if fallback.is_file():
        result.update(status="found", origin="project .env (fallback)", path=str(fallback))
        return result, fallback
    result.setdefault("status", "missing")
    result["origin"] = None
    return result, None


def _service_for(base):
    tokens = re.split(r"[_\-.]", base.upper())
    for service, names in SERVICES.items():
        if any(t in names for t in tokens) or any(base.upper().startswith(n + "_") for n in names):
            return service, None
    # near-miss check for misspelled service tokens
    vocab = {n: s for s, ns in SERVICES.items() for n in ns if len(n) >= 4}
    for t in tokens:
        if len(t) >= 4:
            close = difflib.get_close_matches(t, vocab.keys(), n=1, cutoff=0.75)
            if close:
                return vocab[close[0]], f"'{t}' looks like a misspelling of '{close[0]}'"
    return "unknown", None


def read_key_names(path):
    """Names only. Values are read into a local variable just to test emptiness, then dropped."""
    names, seen, dupes = [], set(), []
    with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            m = KEY_LINE_RE.match(line)
            if not m:
                continue
            name = m.group(1)
            empty = _strip_quotes(m.group(2).split(" #")[0]) == ""
            if name in seen:
                dupes.append(name)
                next(e for e in names if e["name"] == name)["empty"] = empty  # last one wins
                continue
            seen.add(name)
            names.append({"name": name, "empty": empty})
    return names, dupes


def group_families(names):
    families, warnings = {}, []
    for entry in names:
        name = entry["name"]
        m = re.match(r"^(.*?)_(\d+)$", name)
        base, idx = (m.group(1), int(m.group(2))) if m else (name, 1)
        service, warn = _service_for(base)
        if warn:
            warnings.append(f"{name}: {warn}; confirm before using it")
        fam = families.setdefault(base, {"service": service, "keys": []})
        fam["keys"].append({"index": idx, "name": name, "empty": entry["empty"]})
    for base, fam in families.items():
        fam["keys"].sort(key=lambda k: k["index"])
        idxs = [k["index"] for k in fam["keys"]]
        uniq = sorted(set(idxs))
        if len(uniq) > 1 and uniq != list(range(uniq[0], uniq[-1] + 1)):
            warnings.append(f"{base}: numbering has gaps ({', '.join(map(str, uniq))}); keys are tried in this order")
        if len(set(idxs)) != len(idxs):
            warnings.append(f"{base}: two keys share number {sorted(i for i in idxs if idxs.count(i) > 1)[0]} (an unsuffixed name counts as 1)")
        for k in fam["keys"]:
            if k["empty"]:
                warnings.append(f"{k['name']}: value is empty")
    # same service spread over differently named families, e.g. HF_TOKEN and HUGGINGFACE_API_KEY_1
    by_service = {}
    for base, fam in families.items():
        if fam["service"] != "unknown":
            by_service.setdefault(fam["service"], []).append(base)
    for service, bases in by_service.items():
        if len(bases) > 1:
            warnings.append(f"{service}: several key names ({', '.join(sorted(bases))}); they may be different scopes or the same account, check at intake")
    return families, warnings


def _kind(path):
    ext = path.suffix.lower()
    for kind, exts in KINDS.items():
        if ext in exts:
            return kind
    return "other"


def find_blueprint(project, explicit):
    candidates = []
    if explicit:
        candidates.append(("named in the request", Path(explicit)))
    raw, _ = _env(BLUEPRINT_ENV_VAR)
    if raw:
        candidates.append((f"{BLUEPRINT_ENV_VAR} variable", _to_local_path(raw)))
    proj = Path(project)
    if proj.is_dir():
        lower = {c.name.lower(): c for c in proj.iterdir() if c.is_dir()}
        for rel in BLUEPRINT_DIR_NAMES:
            parts = rel.split("/")
            cur = lower.get(parts[0])
            for part in parts[1:]:
                if cur is None:
                    break
                cur = next((c for c in cur.iterdir() if c.is_dir() and c.name.lower() == part), None)
            if cur is not None:
                candidates.append((f"project folder '{cur.relative_to(proj).as_posix()}'", cur))
    for origin, path in candidates:
        if path.is_file() or (path.is_dir() and any(path.iterdir())):
            return {"status": "found", "origin": origin, "path": str(path)}, path
        if path.exists():
            return {"status": "empty", "origin": origin, "path": str(path)}, None
        if origin == "named in the request":
            return {"status": "missing", "origin": origin, "path": str(path)}, None
    return {"status": "none"}, None


def inventory(root):
    files, skipped_secrets, truncated = [], [], False
    paths = [root] if root.is_file() else sorted(root.rglob("*"))
    base = root.parent if root.is_file() else root
    for p in paths:
        if any(part in SKIP_DIRS for part in p.relative_to(base).parts):
            continue
        if not p.is_file():
            continue
        rel = p.relative_to(base).as_posix()
        if SECRET_FILE_RE.search(p.name):
            skipped_secrets.append(rel)
            continue
        if len(files) >= MAX_FILES:
            truncated = True
            break
        files.append({"path": rel, "kind": _kind(p), "bytes": p.stat().st_size})
    counts = {}
    for f in files:
        counts[f["kind"]] = counts.get(f["kind"], 0) + 1
    return {"files": files, "counts": counts, "skipped_secret_files": skipped_secrets, "truncated": truncated}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--project", default=".", help="project folder (default: current folder)")
    ap.add_argument("--blueprint", help="blueprint folder or file named in the request")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    project = str(Path(args.project).resolve())
    cred_info, cred_path = find_credential_file(project)
    families, warnings = {}, []
    if cred_path:
        names, dupes = read_key_names(cred_path)
        families, warnings = group_families(names)
        warnings += [f"{d}: defined more than once in the key file; the last one wins in most loaders" for d in sorted(set(dupes))]
        cred_info["key_count"] = len(names)
    bp_info, bp_path = find_blueprint(project, args.blueprint)
    if bp_path:
        bp_info.update(inventory(bp_path))

    mode = "blueprint + query" if bp_info["status"] == "found" else "query only"
    keys_mode = "keys available" if families else "no key file: build offline-first, list needed keys at intake"
    out = {"project": project, "mode": mode, "keys_mode": keys_mode,
           "credentials": cred_info, "key_families": families, "key_warnings": warnings, "blueprint": bp_info}

    if args.json:
        json.dump(out, sys.stdout, indent=2)
        print()
        return
    print(f"Project:   {project}")
    print(f"Mode:      {mode}")
    c = cred_info
    if c["status"] == "found":
        print(f"Keys:      {c['origin']} at {c['path']} ({c.get('key_count', 0)} names; values not read out)")
    else:
        where = f" ({c['path']})" if c.get("path") else ""
        print(f"Keys:      none found{where}. {c.get('note', '')}".rstrip())
    for base, fam in sorted(families.items()):
        ks = ", ".join(f"#{k['index']} {k['name']}{' (empty)' if k['empty'] else ''}" for k in fam["keys"])
        print(f"  - {fam['service']:<12} {ks}")
    for w in warnings:
        print(f"  ! {w}")
    b = bp_info
    if b["status"] == "found":
        counts = ", ".join(f"{v} {k}" for k, v in sorted(b["counts"].items()))
        print(f"Blueprint: {b['path']} ({b['origin']}): {len(b['files'])} files [{counts}]{' (truncated)' if b['truncated'] else ''}")
        for f in b["files"][:40]:
            print(f"  - {f['path']} [{f['kind']}, {f['bytes']} B]")
        if len(b["files"]) > 40:
            print(f"  ... {len(b['files']) - 40} more (use --json for all)")
        for s in b["skipped_secret_files"]:
            print(f"  ! skipped secret-looking file: {s} (not read; move it out of the blueprint)")
    elif b["status"] in ("empty", "missing"):
        print(f"Blueprint: {b['status']} at {b['path']} ({b['origin']}); going with the request only")
    else:
        print("Blueprint: none; going with the request only")


if __name__ == "__main__":
    main()
