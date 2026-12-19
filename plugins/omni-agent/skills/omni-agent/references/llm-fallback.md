# LLM priority list and fallback (any app that calls an LLM)

## The owner's key format
```
LLM_<n>_<Name>_API_KEY=<value>        n = priority (1 is tried first), Name = provider
LLM_1_Groq_API_KEY
LLM_2_OpenAI_API_KEY
LLM_3_Cloudflare_API_KEY
```
Optional companions with the same `<n>_<Name>` prefix:
- `LLM_<n>_<Name>_ACCOUNT_ID`: required for Cloudflare Workers AI (the account ID is part of its URL).
- `LLM_<n>_<Name>_MODELS`: comma list of preferred models in order. Without it the router uses its built-in defaults for that provider, checked against the provider's live model list.
- `LLM_<n>_<Name>_BASE_URL`: OpenAI-compatible base URL, required for providers the router does not know.

Known providers: Groq, OpenAI, Cloudflare (also CF, WorkersAI), Gemini (also Google), OpenRouter, Mistral, Together, Cerebras, DeepSeek. Any other OpenAI-compatible service works with a `_BASE_URL` and `_MODELS`.

The preflight lists this priority list at intake and flags a Cloudflare key without its account ID, an unknown provider without a base URL, and two keys with the same number.

## What every LLM app gets
Copy from `templates/app/`:
- `llm_router.py` to `app/llm_router.py` (standard library only);
- `test_llm_router.py` to `tests/test_llm_router.py` (offline; must pass in CI);
- `llm_status.js` to `app/static/llm_status.js` for a FastAPI or plain HTML front-end.

Call the LLM only through the router: `get_router().chat(messages, max_tokens=...)`. It returns the text plus which provider, priority and model answered, and the fallbacks it went through. Show the answering model in the UI (a small "AI: Groq · model" badge), not in the answer text.

## How the fallback behaves
- **Every request starts at priority 1** and walks down the list: within a provider through its models in order, then to the next provider.
- **Limits are remembered with their reset time:** `retry-after`, `x-ratelimit-reset-requests` and `x-ratelimit-reset-tokens` headers, "try again in ..." in the error text, or 00:00 UTC for daily quotas (Cloudflare's daily neuron allowance, OpenAI credit or spend limits). A limited provider or model is skipped only until then. After that, the first option is used again with no restart and no manual step.
- **Every page load checks the list.** The page calls `GET /api/llm/status` (FastAPI: `mount_status_route(app)`; Gradio: `demo.load(status_text, outputs=badge)` with `status_text` from the router module). That call clears expired cooldowns, refreshes model lists older than `LLM_MODELS_TTL` (6 hours by default), and returns the provider and model that will answer next, plus the earliest reset time if something is cooling.
- **Model lists are live.** Each provider's model list is fetched (`/models`; for Cloudflare `/ai/models/search?task=Text Generation`) and the preferred order is filtered to models that exist now. Non-chat models (speech, embeddings, guard, image) are dropped. A model that comes back decommissioned or not found is skipped for 24 hours and the next model is tried.
- **What moves to the next option:** rate limits, daily quotas, spend or credit limits, 5xx errors, timeouts, models that are gone or not on the plan, and keys that are rejected.
- **Same provider, second key:** used only when the first key itself is rejected (invalid, expired, revoked, no permission). A rate limit or quota cools the provider (or that provider's model) for all of its keys, so the router never cycles keys of one provider to get around a limit; providers' terms forbid that and ban every account involved.
- **All options cooling:** the router raises `AllProvidersFailed` with the earliest reset time. The app shows a friendly message ("AI is at its daily limit, back at 05:30") instead of a stack trace, and non-LLM features keep working (for example an extractive answer in a RAG app).
- **Restarts:** set `LLM_STATE_FILE` (for example `data/llm_state.json`, gitignored) so cooldowns survive a restart and the app does not re-hit an exhausted provider. The file holds provider names, models and times only, never keys.

## Keys in each environment
- **Local:** the router reads `LLM_*` from the process environment. Load them from the shared key file the usual way (only the `LLM_*` names the app uses, never the whole file).
- **Hugging Face Space:** `deploy_space.py --secret-keys "LLM_*"` copies every `LLM_*` name (keys and companions) from the key file into Space secrets.
- **AWS EC2:** `SECRET_KEYS="LLM_*"` with `aws_ec2.sh` stores each one under `/<app>/<NAME>` in SSM; `deploy.sh` loads them into the container.
- **GitHub Actions:** CI runs the offline tests only; it does not need LLM keys.
- Adding a provider later: add `LLM_<n>_<Name>_API_KEY` to the key file and redeploy the secrets. No code change. Then update the documentation (section 9) as `references/documentation.md` requires.

## Costs
Paid providers (OpenAI, a Cloudflare paid plan) can bill when lower-cost options are cooling. Keep `guard.py`'s daily LLM budget on public deployments, and do not add expensive models to `_MODELS` without the owner's approval. The router's OpenAI defaults are small models only, and it never adds unlisted OpenAI models on its own.

## Verifying
- Offline tests pass (`python tests/test_llm_router.py`).
- `python app/llm_router.py` prints the priority list with each provider's state and next model; `--ping` sends one short live request and shows who answered and any fallbacks. Run it once locally and once against the deployment's environment when keys exist.
- Record in the report which provider answered the live check, and any provider that was skipped and why.
- For the Performance Metrics PDF, `router.probe(priority)` times one call to one entry (no fallback, cooldowns untouched); `scripts/measure_performance.py` uses it to measure every provider in the list.
