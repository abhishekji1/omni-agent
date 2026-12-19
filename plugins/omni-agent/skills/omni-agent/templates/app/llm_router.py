"""LLM router: ordered fallback across LLM providers and their models.

Copy to <project>/app/llm_router.py. Python 3.9+ standard library only.

Keys (any number, tried in number order, 1 first):
    LLM_<n>_<Name>_API_KEY      e.g. LLM_1_Groq_API_KEY, LLM_2_OpenAI_API_KEY, LLM_3_Cloudflare_API_KEY
Optional companions for the same <n>_<Name>:
    LLM_<n>_<Name>_MODELS       comma list: preferred models in order (else built-in defaults, checked live)
    LLM_<n>_<Name>_BASE_URL     OpenAI-compatible base URL (required for providers not in KNOWN)
    LLM_<n>_<Name>_ACCOUNT_ID   required for Cloudflare Workers AI
Global settings:
    LLM_STATE_FILE   JSON file that keeps cooldowns across restarts (default: none, memory only)
    LLM_MODELS_TTL   seconds between live model-list refreshes (default 21600)
    LLM_TIMEOUT      seconds per HTTP call (default 60)
    LLM_MAX_ATTEMPTS calls tried per request before giving up (default 6)

Behaviour:
    * Every request starts at priority 1 and walks down. A provider or model that hit a limit is skipped only
      until its reset time (from retry-after / x-ratelimit-reset-* headers or the error text; daily quotas
      reset at 00:00 UTC). After that the first option is used again automatically.
    * status() is cheap and meant to be called on every page load: it refreshes stale model lists, clears
      expired cooldowns and reports which provider and model will answer next.
    * Limits cool down the provider (or provider + model), never a single key, so a second key of the
      same provider is not used to get around a rate limit or quota. A second key of the same provider is
      used only when a key itself is rejected (invalid, expired, revoked, no permission).
    * Key values never appear in status(), errors, logs or the state file.
"""
from __future__ import annotations

import email.utils
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Callable, Optional

KEY_RE = re.compile(r"^LLM_(\d+)_([A-Za-z0-9]+)_API_KEY$", re.I)

# Built-in provider registry. Defaults are hints: they are intersected with the live model list.
# (volatile) Re-check model IDs on each provider's models/deprecations page when building a project.
KNOWN = {
    "groq": {"base": "https://api.groq.com/openai/v1", "auto_extend": True,
             "models": ["openai/gpt-oss-120b", "llama-3.3-70b-versatile", "openai/gpt-oss-20b", "llama-3.1-8b-instant"]},
    "openai": {"base": "https://api.openai.com/v1", "auto_extend": False, "max_tokens_param": "max_completion_tokens",
               "models": ["gpt-5-mini", "gpt-4.1-mini", "gpt-4o-mini", "gpt-5-nano"]},
    "cloudflare": {"base": "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1", "auto_extend": True,
                   "models_url": "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/models/search?task=Text%20Generation&per_page=100",
                   "needs_account_id": True,
                   "models": ["@cf/openai/gpt-oss-120b", "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
                              "@cf/openai/gpt-oss-20b", "@cf/meta/llama-3.1-8b-instruct"]},
    "gemini": {"base": "https://generativelanguage.googleapis.com/v1beta/openai", "auto_extend": False,
               "models": ["gemini-2.5-flash", "gemini-2.5-flash-lite"]},
    "openrouter": {"base": "https://openrouter.ai/api/v1", "auto_extend": False, "models": []},
    "mistral": {"base": "https://api.mistral.ai/v1", "auto_extend": False, "models": ["mistral-small-latest"]},
    "together": {"base": "https://api.together.xyz/v1", "auto_extend": False, "models": []},
    "cerebras": {"base": "https://api.cerebras.ai/v1", "auto_extend": True, "models": []},
    "deepseek": {"base": "https://api.deepseek.com/v1", "auto_extend": False, "models": ["deepseek-chat"]},
}
ALIASES = {"cf": "cloudflare", "workersai": "cloudflare", "google": "gemini", "gemini_ai": "gemini"}
NON_CHAT = ("whisper", "tts", "guard", "embed", "transcribe", "audio", "realtime", "image", "dall-e", "moderation",
            "search", "orpheus", "vision-preview", "babbage", "davinci", "computer-use", "codex", "-pro")
QUOTA_CODES = {"insufficient_quota", "credit_balance_exhausted", "organization_spend_limit_exceeded",
               "project_spend_limit_exceeded", "organization_usage_limit_exceeded", "billing_hard_limit_reached"}
MODEL_GONE_HINTS = ("decommissioned", "does not exist", "not found", "no such model", "model_not_found",
                    "unknown model", "invalid model", "not supported", "deprecated")

Transport = Callable[[str, str, dict, Optional[bytes], float], "tuple[int, dict, bytes]"]


class TransportError(Exception):
    """Network failure, timeout or DNS error: no HTTP status was received."""


class AllProvidersFailed(Exception):
    def __init__(self, attempts: list, next_reset: Optional[float]):
        self.attempts, self.next_reset = attempts, next_reset
        when = _iso(next_reset) if next_reset else "unknown"
        tried = "; ".join(f"#{a['priority']} {a['provider']} {a['model'] or ''}: {a['reason']}" for a in attempts) or "no provider configured"
        super().__init__(f"No LLM provider could answer ({tried}). Earliest reset: {when}")


def _iso(ts: Optional[float]) -> Optional[str]:
    return datetime.fromtimestamp(ts, timezone.utc).isoformat(timespec="seconds") if ts else None


def next_utc_midnight(now: float) -> float:
    d = datetime.fromtimestamp(now, timezone.utc)
    return (d.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)).timestamp()


_DUR_RE = re.compile(r"(\d+(?:\.\d+)?)(ms|h|m|s)")


def parse_duration(text: Optional[str]) -> Optional[float]:
    """'2m59.56s' -> 179.56, '120ms' -> 0.12, '14h12m' -> 51120. Plain numbers are seconds."""
    if not text:
        return None
    text = str(text).strip()
    try:
        return float(text)
    except ValueError:
        pass
    parts = _DUR_RE.findall(text)
    if not parts:
        return None
    mult = {"ms": 0.001, "s": 1, "m": 60, "h": 3600}
    return sum(float(v) * mult[u] for v, u in parts)


def parse_retry_after(value: Optional[str], now: float) -> Optional[float]:
    if not value:
        return None
    secs = parse_duration(value)
    if secs is not None:
        return secs
    try:
        return max(0.0, email.utils.parsedate_to_datetime(value).timestamp() - now)
    except (TypeError, ValueError):
        return None


def urllib_transport(method: str, url: str, headers: dict, body: Optional[bytes], timeout: float):
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, e.read() or b""
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise TransportError(type(e).__name__) from None


@dataclass
class Entry:
    priority: int
    name: str                 # as written in the variable, e.g. "Groq"
    provider: str             # normalised, e.g. "groq"
    key: str = field(repr=False)
    base_url: str = ""
    models_url: str = ""
    configured_models: list = field(default_factory=list)   # from LLM_<n>_<Name>_MODELS
    default_models: list = field(default_factory=list)
    auto_extend: bool = False
    max_tokens_param: str = "max_tokens"
    problem: str = ""         # configuration problem; entry is skipped while set
    live_models: Optional[list] = None
    models_checked_at: float = 0.0
    models_error: str = ""

    @property
    def label(self) -> str:
        return f"LLM_{self.priority}_{self.name}"

    def model_order(self) -> list:
        live = self.live_models
        if self.configured_models:
            return [m for m in self.configured_models if live is None or m in live]
        order = [m for m in self.default_models if live is None or m in live]
        if not order and self.auto_extend and live:
            order = live[:5]
        return order


def discover(env: Optional[dict] = None) -> list:
    """Build entries from LLM_<n>_<Name>_API_KEY variables. Values are only kept in Entry.key."""
    env = dict(os.environ if env is None else env)
    entries = []
    for var, value in env.items():
        m = KEY_RE.match(var)
        if not m or not str(value).strip():
            continue
        n, name = int(m.group(1)), m.group(2)
        prefix = var[: -len("_API_KEY")]
        provider = ALIASES.get(name.lower(), name.lower())
        spec = KNOWN.get(provider, {})
        e = Entry(priority=n, name=name, provider=provider, key=str(value).strip().strip('"').strip("'"))
        base = env.get(f"{prefix}_BASE_URL", "").strip() or spec.get("base", "")
        models_url = spec.get("models_url", "")
        if spec.get("needs_account_id"):
            acct = env.get(f"{prefix}_ACCOUNT_ID", "").strip()
            if not acct:
                e.problem = f"set {prefix}_ACCOUNT_ID"
            base, models_url = base.replace("{account_id}", acct), models_url.replace("{account_id}", acct)
        if not base:
            e.problem = f"unknown provider '{name}': set {prefix}_BASE_URL (OpenAI-compatible)"
        e.base_url = base.rstrip("/")
        e.models_url = models_url or (e.base_url + "/models" if e.base_url else "")
        e.configured_models = [x.strip() for x in env.get(f"{prefix}_MODELS", "").split(",") if x.strip()]
        e.default_models = list(spec.get("models", []))
        e.auto_extend = bool(spec.get("auto_extend", False))
        e.max_tokens_param = spec.get("max_tokens_param", "max_tokens")
        if not e.problem and not e.configured_models and not e.default_models and not e.auto_extend:
            e.problem = f"no default models for '{name}': set {prefix}_MODELS"
        entries.append(e)
    entries.sort(key=lambda x: (x.priority, x.provider))
    return entries


class LLMRouter:
    def __init__(self, entries: list, *, transport: Transport = urllib_transport, clock: Callable[[], float] = time.time,
                 state_file: Optional[str] = None, models_ttl: float = 21600, timeout: float = 60, max_attempts: int = 6):
        self.entries, self.transport, self.clock = entries, transport, clock
        self.state_file, self.models_ttl, self.timeout, self.max_attempts = state_file, models_ttl, timeout, max_attempts
        self._cool: dict = {}          # key -> {"until": ts, "reason": str}
        self._strikes: dict = {}       # model key -> consecutive unexplained 429s (for backoff)
        self._lock = threading.RLock()
        self.last_used: Optional[dict] = None
        self._load_state()

    # ---- construction ---------------------------------------------------------------------------
    @classmethod
    def from_env(cls, env: Optional[dict] = None, **kw):
        env_ = os.environ if env is None else env
        kw.setdefault("state_file", env_.get("LLM_STATE_FILE") or None)
        kw.setdefault("models_ttl", float(env_.get("LLM_MODELS_TTL", 21600)))
        kw.setdefault("timeout", float(env_.get("LLM_TIMEOUT", 60)))
        kw.setdefault("max_attempts", int(env_.get("LLM_MAX_ATTEMPTS", 6)))
        return cls(discover(env_), **kw)

    # ---- cooldown state ---------------------------------------------------------------------------
    def _k_family(self, e):        return f"family:{e.provider}"
    def _k_entry(self, e):         return f"entry:{e.priority}:{e.provider}"
    def _k_model(self, e, m):      return f"model:{e.provider}:{m}"
    def _k_drop(self, e, m):       return f"drop:{e.priority}:{e.provider}:{m}"

    def _cooling(self, key: str) -> Optional[dict]:
        c = self._cool.get(key)
        if c and c["until"] > self.clock():
            return c
        if c:
            self._cool.pop(key, None)
        return None

    def _set_cool(self, key: str, until: float, reason: str):
        with self._lock:
            old = self._cool.get(key)
            if not old or old["until"] < until:
                self._cool[key] = {"until": until, "reason": reason}
            self._save_state()

    def _load_state(self):
        if not self.state_file:
            return
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            now = self.clock()
            self._cool = {k: v for k, v in data.get("cooldowns", {}).items() if v.get("until", 0) > now}
        except (OSError, ValueError):
            self._cool = {}

    def _save_state(self):
        if not self.state_file:
            return
        try:
            tmp = self.state_file + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"cooldowns": self._cool}, f)
            os.replace(tmp, self.state_file)
        except OSError:
            pass

    # ---- model lists --------------------------------------------------------------------------------
    def _headers(self, e: Entry) -> dict:
        return {"Authorization": f"Bearer {e.key}", "Content-Type": "application/json", "User-Agent": "omni-llm-router/1"}

    def refresh_models(self, force: bool = False):
        for e in self.entries:
            if e.problem or not e.models_url:
                continue
            now = self.clock()
            age_limit = self.models_ttl if not e.models_error else 600
            if not force and e.models_checked_at and now - e.models_checked_at < age_limit:
                continue
            e.models_checked_at = now
            try:
                status, _, body = self.transport("GET", e.models_url, self._headers(e), None, min(self.timeout, 20))
            except TransportError as ex:
                e.models_error = f"model list unreachable ({ex})"
                continue
            if status in (401, 403):
                e.models_error = f"model list refused ({status})"
                self._set_cool(self._k_entry(e), now + 3600, f"key rejected ({status})")
                continue
            if status != 200:
                e.models_error = f"model list HTTP {status}"
                continue
            try:
                data = json.loads(body.decode("utf-8"))
                items = data.get("data") if isinstance(data, dict) and "data" in data else data.get("result", [])
                ids = []
                for it in items or []:
                    mid = it.get("id") or it.get("name")
                    if not mid or it.get("active") is False:
                        continue
                    if any(h in mid.lower() for h in NON_CHAT) and mid not in e.configured_models:
                        continue
                    ids.append(mid)
                e.live_models, e.models_error = ids, ""
            except (ValueError, AttributeError) as ex:
                e.models_error = f"model list unreadable ({type(ex).__name__})"

    # ---- error classification ------------------------------------------------------------------
    def _classify(self, e: Entry, model: str, status: int, headers: dict, body: bytes):
        """Return (reason, [(cool_key, until)]) for a failed call."""
        now = self.clock()
        text = body.decode("utf-8", "replace")[:2000]
        low = text.lower()
        code, cf_codes = "", set()
        try:
            j = json.loads(text)
            err = j.get("error") if isinstance(j, dict) else None
            if isinstance(err, dict):
                code = str(err.get("code") or err.get("type") or "")
                if err.get("type") == "insufficient_quota":
                    code = code or "insufficient_quota"
            for x in (j.get("errors") or []) if isinstance(j, dict) else []:
                cf_codes.add(int(x.get("code", 0)))
        except (ValueError, AttributeError, TypeError):
            pass
        midnight = next_utc_midnight(now)

        if status == 402 or code in QUOTA_CODES or 3036 in cf_codes or "daily free allocation" in low:
            return "quota used up (until 00:00 UTC)", [(self._k_family(e), midnight)]
        if status == 429:
            wait = parse_retry_after(headers.get("retry-after"), now)
            if headers.get("x-ratelimit-remaining-requests") == "0":
                wait = max(wait or 0, parse_duration(headers.get("x-ratelimit-reset-requests")) or 0)
            if headers.get("x-ratelimit-remaining-tokens") == "0":
                wait = max(wait or 0, parse_duration(headers.get("x-ratelimit-reset-tokens")) or 0)
            m = re.search(r"try again in ([0-9hms.]+)", low)
            if m:
                wait = max(wait or 0, parse_duration(m.group(1)) or 0)
            mk = self._k_model(e, model)
            if not wait:
                n = self._strikes.get(mk, 0)
                self._strikes[mk] = n + 1
                wait = min(60 * (5 ** n), midnight - now)       # 1 min, 5 min, 25 min, ... up to midnight
            if "per day" in low or "(rpd)" in low or "(tpd)" in low:
                reason = f"daily limit (resets in {int(wait)}s)"
            else:
                reason = f"rate limited ({int(wait)}s)"
            return reason, [(mk, now + max(wait, 1.0))]
        if status == 401:
            return "key rejected (401)", [(self._k_entry(e), now + 3600)]
        if status == 403:
            if 5035 in cf_codes or "upgrade" in low or ("model" in low and ("access" in low or "permission" in low)):
                return "model not available on this plan (403)", [(self._k_drop(e, model), now + 86400)]
            return "key not permitted (403)", [(self._k_entry(e), now + 3600)]
        if status == 404 or 5007 in cf_codes or (status == 400 and any(h in low for h in MODEL_GONE_HINTS)
                                                    and "model" in low):
            return f"model unavailable ({status})", [(self._k_drop(e, model), now + 86400)]
        if status in (408, 409, 425) or status >= 500:
            return f"provider error ({status})", [(self._k_model(e, model), now + 30)]
        return f"request rejected ({status})", []

    # ---- calls --------------------------------------------------------------------------------------
    def _post_chat(self, e: Entry, model: str, messages: list, params: dict):
        payload = {"model": model, "messages": messages}
        for k, v in params.items():
            if v is None:
                continue
            payload[e.max_tokens_param if k == "max_tokens" else k] = v
        return self.transport("POST", e.base_url + "/chat/completions", self._headers(e),
                              json.dumps(payload).encode("utf-8"), self.timeout)

    def candidates(self):
        """(entry, model) pairs in priority order that are not cooling down right now."""
        with self._lock:
            for e in self.entries:
                if e.problem or self._cooling(self._k_entry(e)) or self._cooling(self._k_family(e)):
                    continue
                for m in e.model_order():
                    if self._cooling(self._k_model(e, m)) or self._cooling(self._k_drop(e, m)):
                        continue
                    yield e, m

    def chat(self, messages: list, *, max_tokens: Optional[int] = None, temperature: Optional[float] = None, **extra) -> dict:
        """Send a chat request down the priority list. Returns
        {"text", "provider", "priority", "model", "fallbacks": [...]}. Raises AllProvidersFailed."""
        self.refresh_models()
        params = {"max_tokens": max_tokens, "temperature": temperature, **extra}
        attempts = []
        for e, model in list(self.candidates()):
            if len(attempts) >= self.max_attempts:
                break
            # skip remaining models of an entry that was cooled during this request
            if self._cooling(self._k_entry(e)) or self._cooling(self._k_family(e)) \
                    or self._cooling(self._k_model(e, model)) or self._cooling(self._k_drop(e, model)):
                continue
            try:
                status, headers, body = self._post_chat(e, model, messages, params)
                if status == 400 and any(v is not None for k, v in params.items() if k != "max_tokens") \
                        and re.search(r"temperature|unsupported (value|parameter)", body.decode("utf-8", "replace"), re.I):
                    status, headers, body = self._post_chat(e, model, messages, {"max_tokens": max_tokens})
            except TransportError as ex:
                self._set_cool(self._k_model(e, model), self.clock() + 30, f"unreachable ({ex})")
                attempts.append({"priority": e.priority, "provider": e.name, "model": model, "reason": f"unreachable ({ex})"})
                continue
            if status == 200:
                try:
                    data = json.loads(body.decode("utf-8"))
                    text = data["choices"][0]["message"].get("content") or ""
                except (ValueError, KeyError, IndexError, TypeError):
                    attempts.append({"priority": e.priority, "provider": e.name, "model": model, "reason": "unreadable reply"})
                    continue
                self._strikes.pop(self._k_model(e, model), None)
                self.last_used = {"priority": e.priority, "provider": e.name, "model": model, "at": _iso(self.clock())}
                return {"text": text, "provider": e.name, "priority": e.priority, "model": model,
                        "fallbacks": attempts, "usage": data.get("usage")}
            reason, cools = self._classify(e, model, status, headers, body)
            for key, until in cools:
                self._set_cool(key, until, reason)
            attempts.append({"priority": e.priority, "provider": e.name, "model": model, "reason": reason})
        raise AllProvidersFailed(attempts, self.next_reset())

    def next_reset(self) -> Optional[float]:
        with self._lock:
            now = self.clock()
            times = [c["until"] for c in self._cool.values() if c["until"] > now]
            return min(times) if times else None

    # ---- benchmarking: one call to one provider and model, no fallback, cooldowns untouched ----------------
    def probe(self, priority: int, model: Optional[str] = None, messages: Optional[list] = None,
              max_tokens: int = 32) -> dict:
        """Time one request to the entry with this priority (for performance reports, not for serving users).
        Returns {"priority", "provider", "model", "ok", "status", "seconds", "usage", "error"}; never raises on
        provider errors and never changes cooldowns, so a benchmark cannot push the live app onto a fallback."""
        self.refresh_models()
        e = next((x for x in self.entries if x.priority == priority), None)
        if e is None:
            raise KeyError(f"no LLM_{priority}_* entry")
        model = model or next(iter(e.model_order()), None)
        out = {"priority": priority, "provider": e.name, "model": model, "ok": False, "status": None,
               "seconds": 0.0, "usage": None, "error": None}
        if e.problem or not model:
            out["error"] = e.problem or "no model available"
            return out
        msgs = messages or [{"role": "user", "content": "Reply with the single word: ok"}]
        t0 = time.perf_counter()
        try:
            status, _headers, body = self._post_chat(e, model, msgs, {"max_tokens": max_tokens})
        except TransportError as ex:
            out.update(seconds=round(time.perf_counter() - t0, 3), error=f"unreachable ({ex})")
            return out
        out.update(status=status, seconds=round(time.perf_counter() - t0, 3))
        if status != 200:
            out["error"] = f"HTTP {status}"
            return out
        try:
            out["usage"] = json.loads(body.decode("utf-8")).get("usage")
            out["ok"] = True
        except ValueError:
            out["error"] = "unreadable reply"
        return out

    # ---- status (call on every page load) -----------------------------------------------------------
    def status(self) -> dict:
        self.refresh_models()
        with self._lock:
            rows, active = [], None
            for e in self.entries:
                block = (e.problem and {"reason": e.problem, "until": None}) or self._cooling(self._k_entry(e)) \
                    or self._cooling(self._k_family(e))
                models = []
                for m in e.model_order():
                    c = self._cooling(self._k_model(e, m)) or self._cooling(self._k_drop(e, m))
                    models.append({"model": m, "state": "cooling" if c else "ready",
                                   "until": _iso(c["until"]) if c else None, "reason": c["reason"] if c else None})
                ready = [x["model"] for x in models if x["state"] == "ready"]
                state = "unavailable" if block else ("ready" if ready else "cooling")
                if state == "ready" and active is None:
                    active = {"priority": e.priority, "provider": e.name, "model": ready[0]}
                rows.append({"priority": e.priority, "provider": e.name, "state": state,
                             "reason": block["reason"] if block else None,
                             "until": _iso(block["until"]) if block and block.get("until") else None,
                             "models": models, "model_list": e.models_error or ("live" if e.live_models is not None else "defaults")})
            return {"now": _iso(self.clock()), "active": active, "providers": rows,
                    "next_reset": _iso(self.next_reset()), "last_used": self.last_used}


def status_text(router: Optional["LLMRouter"] = None) -> str:
    """One line for a UI badge, e.g. Gradio: demo.load(status_text, outputs=badge)."""
    st = (router or get_router()).status()
    a = st["active"]
    if a:
        return f"AI: {a['provider']} \u00b7 {a['model']}" + (" (fallback)" if a["priority"] > 1 else "")
    if st["next_reset"]:
        return f"AI providers are at their limits until {st['next_reset']} (UTC)"
    return "No AI provider is configured"


_router: Optional[LLMRouter] = None
_router_lock = threading.Lock()


def get_router() -> LLMRouter:
    global _router
    with _router_lock:
        if _router is None:
            _router = LLMRouter.from_env()
        return _router


def mount_status_route(app, path: str = "/api/llm/status", router: Optional[LLMRouter] = None):
    """FastAPI: app.get(path) returns router.status(). Call it from the page on every load."""
    r = router or get_router()

    @app.get(path)
    def llm_status():  # noqa: D401
        return r.status()

    return llm_status


if __name__ == "__main__":
    import sys
    router = LLMRouter.from_env()
    if not router.entries:
        sys.exit("No LLM_<n>_<Name>_API_KEY variables found.")
    st = router.status()
    for p in st["providers"]:
        first = next((m["model"] for m in p["models"] if m["state"] == "ready"), "-")
        print(f"#{p['priority']} {p['provider']:<12} {p['state']:<11} next model: {first:<40} {p['reason'] or ''} [{p['model_list']}]")
    print("Active:", st["active"])
    if "--ping" in sys.argv:
        out = router.chat([{"role": "user", "content": "Reply with the single word: ok"}], max_tokens=20)
        print(f"Answered by #{out['priority']} {out['provider']} {out['model']}: {out['text'][:60]!r}; fallbacks: {out['fallbacks']}")
