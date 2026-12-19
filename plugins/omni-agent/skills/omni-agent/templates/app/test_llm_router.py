"""Tests for llm_router (copy next to it as tests/test_llm_router.py). Standard library unittest; pytest also runs it.
No network: a fake transport plays the providers and a fake clock moves time."""
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import llm_router as lr  # noqa: E402

ENV = {
    "LLM_1_Groq_API_KEY": "gsk_test1",
    "LLM_2_OpenAI_API_KEY": "sk-test2",
    "LLM_3_Cloudflare_API_KEY": "cf-test3",
    "LLM_3_Cloudflare_ACCOUNT_ID": "acct123",
    "OTHER_VAR": "x",
}
T0 = datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc).timestamp()


class Clock:
    def __init__(self, t=T0):
        self.t = t

    def __call__(self):
        return self.t


class FakeProviders:
    """Per-host behaviour. `script[host]` is a list of responses consumed in order; the last one repeats."""

    def __init__(self):
        self.calls = []
        self.script = {}
        self.models = {
            "api.groq.com": ["openai/gpt-oss-120b", "llama-3.3-70b-versatile", "whisper-large-v3"],
            "api.openai.com": ["gpt-5-mini", "gpt-4o-mini", "text-embedding-3-small", "o3-pro"],
            "api.cloudflare.com": ["@cf/meta/llama-3.1-8b-instruct"],
        }

    @staticmethod
    def ok(text="hi"):
        return 200, {}, json.dumps({"choices": [{"message": {"content": text}}], "usage": {"total_tokens": 3}}).encode()

    def __call__(self, method, url, headers, body, timeout):
        host = url.split("/")[2]
        assert headers["Authorization"].startswith("Bearer ")
        if method == "GET":
            ids = self.models[host]
            if host == "api.cloudflare.com":
                return 200, {}, json.dumps({"result": [{"name": i} for i in ids]}).encode()
            return 200, {}, json.dumps({"data": [{"id": i} for i in ids]}).encode()
        payload = json.loads(body)
        self.calls.append((host, payload["model"], payload))
        seq = self.script.get(host) or [self.ok(host)]
        resp = seq.pop(0) if len(seq) > 1 else seq[0]
        if isinstance(resp, Exception):
            raise resp
        return resp


def make(env=ENV, **kw):
    fake, clock = FakeProviders(), Clock()
    router = lr.LLMRouter(lr.discover(env), transport=fake, clock=clock, **kw)
    return router, fake, clock


def err(status, body=None, headers=None):
    return status, headers or {}, json.dumps(body or {}).encode()


class Discovery(unittest.TestCase):
    def test_order_and_names(self):
        es = lr.discover(ENV)
        self.assertEqual([(e.priority, e.provider) for e in es], [(1, "groq"), (2, "openai"), (3, "cloudflare")])
        self.assertIn("acct123", es[2].base_url)
        self.assertNotIn("gsk_test1", repr(es[0]))   # key never in repr

    def test_cloudflare_needs_account(self):
        env = {k: v for k, v in ENV.items() if k != "LLM_3_Cloudflare_ACCOUNT_ID"}
        self.assertIn("ACCOUNT_ID", lr.discover(env)[2].problem)

    def test_unknown_provider_needs_base_url(self):
        e = lr.discover({"LLM_4_Acme_API_KEY": "k"})[0]
        self.assertIn("BASE_URL", e.problem)
        e = lr.discover({"LLM_4_Acme_API_KEY": "k", "LLM_4_Acme_BASE_URL": "https://acme/v1", "LLM_4_Acme_MODELS": "a,b"})[0]
        self.assertEqual((e.problem, e.model_order()), ("", ["a", "b"]))

    def test_durations(self):
        self.assertAlmostEqual(lr.parse_duration("2m59.56s"), 179.56)
        self.assertAlmostEqual(lr.parse_duration("120ms"), 0.12)
        self.assertEqual(lr.parse_duration("14h12m"), 51120)
        self.assertEqual(lr.parse_duration("7"), 7)


class Routing(unittest.TestCase):
    def test_first_option_used(self):
        r, fake, _ = make()
        out = r.chat([{"role": "user", "content": "q"}])
        self.assertEqual((out["priority"], out["model"]), (1, "openai/gpt-oss-120b"))
        self.assertEqual(out["fallbacks"], [])

    def test_model_list_filters_non_chat(self):
        r, _, _ = make()
        r.refresh_models(force=True)
        self.assertNotIn("whisper-large-v3", r.entries[0].live_models)
        self.assertEqual(r.entries[1].model_order(), ["gpt-5-mini", "gpt-4o-mini"])    # no o3-pro, no embeddings

    def test_daily_limit_falls_back_then_returns_after_reset(self):
        r, fake, clock = make()
        day = {"error": {"message": "Rate limit reached on requests per day (RPD). Please try again in 3h0m0s."}}
        fake.script["api.groq.com"] = [err(429, day, {"x-ratelimit-remaining-requests": "0",
                                                      "x-ratelimit-reset-requests": "3h0m0s"})] * 2 + [FakeProviders.ok("groq")]
        out = r.chat([{"role": "user", "content": "q"}])
        # both Groq models hit the daily limit, OpenAI answered
        self.assertEqual(out["provider"], "OpenAI")
        self.assertEqual(len(out["fallbacks"]), 2)
        self.assertEqual(r.status()["active"]["provider"], "OpenAI")
        clock.t += 3 * 3600 + 1                               # limit resets
        st = r.status()                                       # page load
        self.assertEqual(st["active"]["provider"], "Groq")
        self.assertEqual(r.chat([{"role": "user", "content": "q"}])["provider"], "Groq")

    def test_cloudflare_quota_cools_until_utc_midnight(self):
        env = dict(ENV, LLM_1_Cloudflare_API_KEY="cf1", LLM_1_Cloudflare_ACCOUNT_ID="a1")
        env.pop("LLM_1_Groq_API_KEY")
        r, fake, clock = make(env)
        fake.script["api.cloudflare.com"] = [err(429, {"success": False, "errors": [{"code": 3036, "message":
                                             "You have used up your daily free allocation of 10,000 neurons."}]})]
        out = r.chat([{"role": "user", "content": "q"}])
        self.assertEqual(out["provider"], "OpenAI")
        # the second Cloudflare key (#3) is NOT used for a quota: the whole provider cools
        self.assertFalse(any(h == "api.cloudflare.com" for h, _, _ in fake.calls[1:]))
        reset = r.status()["next_reset"]
        self.assertEqual(reset, "2026-12-19T00:00:00+00:00")
        clock.t = datetime(2026, 12, 19, 0, 0, 1, tzinfo=timezone.utc).timestamp()
        fake.script["api.cloudflare.com"] = [FakeProviders.ok("cf")]
        self.assertEqual(r.chat([{"role": "user", "content": "q"}])["provider"], "Cloudflare")

    def test_openai_insufficient_quota_is_family_wide(self):
        r, fake, _ = make()
        fake.script["api.groq.com"] = [err(503)]
        fake.script["api.openai.com"] = [err(429, {"error": {"type": "insufficient_quota", "code": "insufficient_quota"}})]
        out = r.chat([{"role": "user", "content": "q"}])
        self.assertEqual(out["provider"], "Cloudflare")
        self.assertEqual([c[0] for c in fake.calls].count("api.openai.com"), 1)   # did not try gpt-4o-mini too

    def test_rate_limit_never_rotates_same_provider_key(self):
        # only Groq keys exist: after key 1 is rate limited, key 2 (a teammate's) must not be used for it
        r, fake, _ = make({"LLM_1_Groq_API_KEY": "gsk_a", "LLM_2_Groq_API_KEY": "gsk_teammate"})
        fake.script["api.groq.com"] = [err(429, {}, {"retry-after": "20"})]
        with self.assertRaises(lr.AllProvidersFailed):
            r.chat([{"role": "user", "content": "q"}])
        self.assertEqual(len(fake.calls), 2)        # the two models on key 1 only
        self.assertEqual(r.status()["active"], None)

    def test_invalid_key_moves_to_next_key_of_same_provider(self):
        env = dict(ENV, LLM_2_Groq_API_KEY="gsk_second")
        env.pop("LLM_2_OpenAI_API_KEY")
        r, fake, _ = make(env)
        fake.script["api.groq.com"] = [err(401, {"error": {"message": "Invalid API Key"}}), FakeProviders.ok("groq2")]
        out = r.chat([{"role": "user", "content": "q"}])
        self.assertEqual((out["priority"], out["provider"]), (2, "Groq"))

    def test_decommissioned_model_tries_next_model(self):
        r, fake, _ = make()
        fake.script["api.groq.com"] = [err(400, {"error": {"code": "model_decommissioned",
                                                           "message": "The model has been decommissioned"}}),
                                       FakeProviders.ok("second model")]
        out = r.chat([{"role": "user", "content": "q"}])
        self.assertEqual((out["provider"], out["model"]), ("Groq", "llama-3.3-70b-versatile"))

    def test_network_error_falls_back(self):
        r, fake, _ = make()
        fake.script["api.groq.com"] = [lr.TransportError("timeout")]
        self.assertEqual(r.chat([{"role": "user", "content": "q"}])["provider"], "OpenAI")

    def test_all_fail_reports_reset(self):
        r, fake, _ = make()
        for h in ("api.groq.com", "api.openai.com", "api.cloudflare.com"):
            fake.script[h] = [err(429, {}, {"retry-after": "60"})]
        with self.assertRaises(lr.AllProvidersFailed) as cm:
            r.chat([{"role": "user", "content": "q"}])
        self.assertIsNotNone(cm.exception.next_reset)
        self.assertNotIn("gsk_test1", str(cm.exception))

    def test_openai_gets_max_completion_tokens(self):
        r, fake, _ = make({"LLM_1_OpenAI_API_KEY": "sk"})
        r.chat([{"role": "user", "content": "q"}], max_tokens=50)
        self.assertEqual(fake.calls[0][2].get("max_completion_tokens"), 50)
        self.assertNotIn("max_tokens", fake.calls[0][2])

    def test_state_file_survives_restart_without_keys(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "llm_state.json")
            r, fake, clock = make(state_file=path)
            fake.script["api.groq.com"] = [err(429, {}, {"retry-after": "600"})]
            r.chat([{"role": "user", "content": "q"}])
            with open(path, encoding="utf-8") as f:
                raw = f.read()
            self.assertNotIn("gsk_", raw)
            r2 = lr.LLMRouter(lr.discover(ENV), transport=fake, clock=clock, state_file=path)
            self.assertEqual(r2.status()["active"]["provider"], "OpenAI")

    def test_status_never_contains_keys(self):
        r, _, _ = make()
        blob = json.dumps(r.status())
        for v in ("gsk_test1", "sk-test2", "cf-test3"):
            self.assertNotIn(v, blob)


class RealHTTP(unittest.TestCase):
    """Runs the real urllib transport against a local OpenAI-compatible server."""

    def test_probe_times_one_entry_without_cooling(self):
        router, fake, _ = make()
        fake.script["api.groq.com"] = [err(429, {"error": {"message": "Rate limit reached. Please try again in 20s"}},
                                           {"retry-after": "20"})]
        r1 = router.probe(1)
        self.assertFalse(r1["ok"])
        self.assertEqual(r1["status"], 429)
        self.assertEqual(router.status()["active"]["priority"], 1)      # benchmark did not cool priority 1
        r2 = router.probe(2, max_tokens=10)
        self.assertTrue(r2["ok"])
        self.assertEqual((r2["provider"], r2["usage"]["total_tokens"]), ("OpenAI", 3))
        self.assertEqual([c[0] for c in fake.calls], ["api.groq.com", "api.openai.com"])   # no fallback calls
        self.assertNotIn("sk-test2", json.dumps(r2))
        with self.assertRaises(KeyError):
            router.probe(9)

    def test_urllib_path_429_then_fallback(self):
        import http.server
        import threading

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code, obj, headers=None):
                body = json.dumps(obj).encode()
                self.send_response(code)
                for k, v in (headers or {}).items():
                    self.send_header(k, v)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                self._send(200, {"data": [{"id": "m1"}]})

            def do_POST(self):
                n = int(self.headers.get("Content-Length", 0))
                self.rfile.read(n)
                if self.path.startswith("/busy"):
                    self._send(429, {"error": {"message": "slow down"}}, {"retry-after": "5"})
                else:
                    self._send(200, {"choices": [{"message": {"content": "ok"}}]})

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        port = srv.server_address[1]
        try:
            env = {"LLM_1_Busy_API_KEY": "k1", "LLM_1_Busy_BASE_URL": f"http://127.0.0.1:{port}/busy", "LLM_1_Busy_MODELS": "m1",
                   "LLM_2_Fine_API_KEY": "k2", "LLM_2_Fine_BASE_URL": f"http://127.0.0.1:{port}/fine", "LLM_2_Fine_MODELS": "m1"}
            r = lr.LLMRouter.from_env(env, timeout=5)
            out = r.chat([{"role": "user", "content": "q"}])
            self.assertEqual((out["provider"], out["text"]), ("Fine", "ok"))
            self.assertEqual(out["fallbacks"][0]["reason"], "rate limited (5s)")
            self.assertEqual(r.status()["active"]["provider"], "Fine")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
