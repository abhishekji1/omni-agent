"""Run the user-manual sample cases against the running app and record real inputs and outputs.

Copy to <project>/scripts/capture_samples.py. Python 3 standard library only.

    python scripts/capture_samples.py                                   # local run, base_url from samples.json
    python scripts/capture_samples.py --base-url https://<live-url> --environment live

Reads docs/pdf-source/samples.json and writes, next to it:
  samples_<environment>.md    fragment that USER_MANUAL.md pulls in with  <!-- include: samples_local.md -->
  samples_<environment>.json  raw results (status, latency, output) for the record

samples.json:

    {
      "base_url": "http://127.0.0.1:7860",
      "cases": [
        {"id": "S1", "feature": "Ask a question", "description": "Question answered from an uploaded file",
         "method": "POST", "path": "/api/ask", "json": {"question": "What is the refund period?"},
         "expect_status": 200, "expect_contains": ["30 days"], "show": ["answer", "sources"]},
        {"id": "S2", "feature": "Upload", "method": "POST", "path": "/api/upload",
         "file": {"field": "file", "path": "samples/policy.txt"}, "form": {"session": "demo"}},
        {"id": "S3", "feature": "Gradio UI", "gradio": "/predict", "data": ["What is the refund period?"]},
        {"id": "S4", "feature": "CLI", "command": ["python", "-m", "app.cli", "--text", "hello"]},
        {"id": "S5", "feature": "Error handling", "method": "POST", "path": "/api/ask", "json": {},
         "expect_status": 422, "kind": "error case"}
      ]
    }

Header values may name an environment variable as  $env:NAME  (for example "Authorization": "Bearer $env:HF_TOKEN"
for a private Space). The value is read from the environment at run time and never written to any output; the
outputs show the placeholder. Outputs are also scrubbed of anything that looks like a key or token.

Exit code: 0 when every case met its expectations, 1 otherwise (use --allow-fail to always exit 0).
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path

SECRET_RE = re.compile(r"(gsk_[A-Za-z0-9]{20,}|\bsk-[A-Za-z0-9_\-]{20,}|\bhf_[A-Za-z0-9]{20,}|\bAKIA[0-9A-Z]{16}\b|"
                       r"\bgh[pousr]_[A-Za-z0-9]{30,}|\bAIza[0-9A-Za-z_\-]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
ENV_RE = re.compile(r"\$env:([A-Za-z_][A-Za-z0-9_]*)")


def scrub(text: str) -> str:
    return SECRET_RE.sub("[redacted]", text)


def resolve_headers(headers: dict) -> dict:
    out = {}
    for k, v in (headers or {}).items():
        out[k] = ENV_RE.sub(lambda m: os.environ.get(m.group(1), ""), str(v))
    return out


def multipart(fields: dict, file_spec: dict, base: Path):
    boundary = uuid.uuid4().hex
    parts = []
    for k, v in (fields or {}).items():
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    if file_spec:
        p = (base / file_spec["path"]).resolve()
        ctype = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        head = (f'--{boundary}\r\nContent-Disposition: form-data; name="{file_spec.get("field", "file")}"; '
                f'filename="{p.name}"\r\nContent-Type: {ctype}\r\n\r\n').encode()
        parts.append(head + p.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def http(method, url, body=None, ctype=None, headers=None, timeout=120):
    req = urllib.request.Request(url, data=body, method=method)
    if ctype:
        req.add_header("Content-Type", ctype)
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace"), r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), e.headers.get("Content-Type", "")


def run_gradio(base_url, case, headers, timeout):
    """Gradio 5 (/gradio_api/call/...) and Gradio 4 (/call/...) two-step API."""
    api = case["gradio"].lstrip("/")
    payload = json.dumps({"data": case.get("data", [])}).encode()
    h = dict(headers, Accept="application/json")
    for prefix in ("/gradio_api/call/", "/call/"):
        status, text, _ = http("POST", base_url + prefix + api, payload, "application/json", h, timeout)
        if status == 404:
            continue
        if status != 200:
            return status, text
        event_id = json.loads(text).get("event_id")
        status, stream, _ = http("GET", f"{base_url}{prefix}{api}/{event_id}", None, None, headers, timeout)
        event, result = None, stream
        for line in stream.splitlines():
            if line.startswith("event:"):
                event = line.split(":", 1)[1].strip()
            elif line.startswith("data:") and event in ("complete", "error"):
                result = line.split(":", 1)[1].strip()
        return (200 if event == "complete" else 500), result
    return 404, "no Gradio API route found (/gradio_api/call or /call)"


def pick(output: str, keys):
    if not keys:
        return output
    try:
        data = json.loads(output)
    except ValueError:
        return output
    if isinstance(data, dict):
        return json.dumps({k: data.get(k) for k in keys}, indent=2, ensure_ascii=False)
    return output


def pretty(text: str) -> str:
    try:
        return json.dumps(json.loads(text), indent=2, ensure_ascii=False)
    except ValueError:
        return text


def run_case(case, base_url, root, timeout):
    headers = resolve_headers(case.get("headers"))
    t0 = time.perf_counter()
    if "command" in case:
        p = subprocess.run(case["command"], cwd=root, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout, input=case.get("stdin"))
        status, output = p.returncode, (p.stdout + (("\n" + p.stderr) if p.stderr.strip() else "")).strip()
        shown_input = " ".join(case["command"]) + (f"\n(stdin) {case['stdin']}" if case.get("stdin") else "")
        default_status = 0
    elif "gradio" in case:
        status, output = run_gradio(base_url, case, headers, timeout)
        shown_input = f"Gradio API {case['gradio']}\n" + json.dumps(case.get("data", []), indent=2, ensure_ascii=False)
        default_status = 200
    else:
        method = case.get("method", "GET").upper()
        url = base_url + case.get("path", "/")
        body, ctype = None, None
        if "file" in case or "form" in case:
            body, ctype = multipart(case.get("form"), case.get("file"), root)
        elif "json" in case:
            body, ctype = json.dumps(case["json"]).encode(), "application/json"
        status, output, _ = http(method, url, body, ctype, headers, timeout)
        shown_input = f"{method} {case.get('path', '/')}"
        if "json" in case:
            shown_input += "\n" + json.dumps(case["json"], indent=2, ensure_ascii=False)
        if "form" in case:
            shown_input += "\nform: " + json.dumps(case["form"], ensure_ascii=False)
        if "file" in case:
            shown_input += f"\nfile: {case['file']['path']}"
        default_status = 200
    ms = int((time.perf_counter() - t0) * 1000)
    expect_status = case.get("expect_status", default_status)
    contains = case.get("expect_contains", [])
    contains = [contains] if isinstance(contains, str) else contains
    missing = [c for c in contains if c.lower() not in output.lower()]
    ok = status == expect_status and not missing
    why = [] if ok else ([f"status {status}, expected {expect_status}"] if status != expect_status else []) + \
        [f"missing text: {c!r}" for c in missing]
    return {"id": case.get("id", "?"), "feature": case.get("feature", ""), "description": case.get("description", ""),
            "kind": case.get("kind", "normal"), "input": scrub(shown_input), "status": status, "ms": ms, "ok": ok,
            "why": why, "output": scrub(pretty(pick(output, case.get("show"))))}


def to_markdown(results, env, base_url, when, max_chars):
    passed = sum(r["ok"] for r in results)
    lines = [f"Captured {when} against the **{env}** app at `{base_url}`: **{passed} of {len(results)}** cases "
             "met their expected result. Inputs and outputs below are real responses, not written by hand.", "",
             "| ID | Feature | Case | Expected | Result | Time |", "|---|---|---|---|---|---|"]
    for r in results:
        exp = "error response" if r["kind"] == "error case" else "success"
        res = "Pass" if r["ok"] else "Fail: " + "; ".join(r["why"])
        lines.append(f"| {r['id']} | {r['feature']} | {r['description'] or r['kind']} | {exp} | {res} | {r['ms']} ms |")
    lines.append("")
    for r in results:
        out = r["output"] if len(r["output"]) <= max_chars else r["output"][:max_chars] + "\n... (truncated)"
        lines += [f"### {r['id']}: {r['feature']}", ""]
        if r["description"]:
            lines += [r["description"], ""]
        lines += ["**Input**", "", "```", r["input"], "```", "", f"**Output** (status {r['status']}, {r['ms']} ms)", "",
                  "```", out, "```", ""]
        if not r["ok"]:
            lines += [f"> [!WARNING]\n> Did not meet the expected result: {'; '.join(r['why'])}.", ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Capture real sample inputs and outputs for the user manual")
    ap.add_argument("--cases", default="docs/pdf-source/samples.json")
    ap.add_argument("--base-url", help="override base_url from the cases file (for example the live URL)")
    ap.add_argument("--environment", default=None, help="label for the run: local (default) or live")
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--max-chars", type=int, default=1500, help="longest output shown per case")
    ap.add_argument("--allow-fail", action="store_true")
    a = ap.parse_args()
    cases_path = Path(a.cases)
    spec = json.loads(cases_path.read_text(encoding="utf-8"))
    base_url = (a.base_url or spec.get("base_url", "http://127.0.0.1:7860")).rstrip("/")
    env = a.environment or ("local" if re.search(r"//(127\.0\.0\.1|localhost)", base_url) else "live")
    root = Path.cwd()
    when = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    results = []
    for case in spec.get("cases", []):
        try:
            r = run_case(case, base_url, root, a.timeout)
        except Exception as e:  # network down, file missing, timeout: record it, keep going
            r = {"id": case.get("id", "?"), "feature": case.get("feature", ""), "description": case.get("description", ""),
                 "kind": case.get("kind", "normal"), "input": scrub(json.dumps(case, ensure_ascii=False)), "status": "error",
                 "ms": 0, "ok": False, "why": [f"{type(e).__name__}: {scrub(str(e))}"], "output": ""}
        results.append(r)
        print(f"{r['id']:<5} {'PASS' if r['ok'] else 'FAIL'}  {r['feature']}  ({r['ms']} ms){'  ' + '; '.join(r['why']) if r['why'] else ''}")
    out_md = cases_path.parent / f"samples_{env}.md"
    out_json = cases_path.parent / f"samples_{env}.json"
    out_md.write_text(to_markdown(results, env, base_url, when, a.max_chars), encoding="utf-8")
    out_json.write_text(json.dumps({"environment": env, "base_url": base_url, "captured": when, "results": results},
                                   indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {out_md} and {out_json}")
    if not a.allow_fail and not all(r["ok"] for r in results):
        sys.exit(1)


if __name__ == "__main__":
    main()
