"""Deploy a project to a Hugging Face Space (default: Gradio SDK on free ZeroGPU hardware).

Copy to <project>/scripts/deploy_space.py. Examples:
  python scripts/deploy_space.py --space OWNER/NAME --secrets-from "D:/keys/.env" --secret-keys "LLM_*,HF_TOKEN"
  python scripts/deploy_space.py --space OWNER/NAME            # CI: HF_TOKEN env, secrets already set

Auth: HF_TOKEN env var (CI) or the cached `hf auth login` token (local). The token's account must own
the Space namespace (check `HfApi(token=...).whoami()`), or the upload fails.
Only an explicit allow-list (--include) is uploaded, so .env/.venv/.git never leave the machine.
Secret values are read from the dotenv file and sent straight to the Space; they are never printed.
Facts (2026-12): free accounts get 402 for Docker/Gradio on cpu-basic; Gradio on zero-a10g is free
(up to 2 ZeroGPU Spaces; account >30 days, verified email). Static Spaces are free.
"""
from __future__ import annotations

import argparse
import os
import time
from pathlib import Path

from huggingface_hub import HfApi

DEFAULT_INCLUDE = ["app/*.py", "static/*", "samples/*", "gradio_app.py", "requirements.txt", "README.md"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--space", default=os.getenv("HF_SPACE"), required=os.getenv("HF_SPACE") is None)
    ap.add_argument("--folder", default=str(Path(__file__).resolve().parent.parent), help="project root")
    ap.add_argument("--sdk", default="gradio", choices=["gradio", "docker", "static"])
    ap.add_argument("--hardware", default="zero-a10g", help="zero-a10g (free, Gradio only), cpu-basic (PRO)...")
    ap.add_argument("--private", action="store_true", help="private Space (default public)")
    ap.add_argument("--secrets-from", help="dotenv file to read secret values from")
    ap.add_argument("--secret-keys", default="", help="comma-separated names or patterns (e.g. LLM_*) to copy into Space secrets")
    ap.add_argument("--include", action="append", help="glob to upload (repeatable); default: common app files")
    ap.add_argument("--wait", action="store_true", help="poll until the Space is RUNNING (or errors)")
    args = ap.parse_args()

    api = HfApi(token=os.getenv("HF_TOKEN") or None)
    api.create_repo(
        args.space, repo_type="space", space_sdk=args.sdk,
        space_hardware=args.hardware if args.sdk != "static" else None,
        private=args.private, exist_ok=True,
    )
    print(f"Space ready: {args.space}")

    if args.secrets_from and args.secret_keys:
        from dotenv import dotenv_values

        import fnmatch

        values = dotenv_values(args.secrets_from.strip().strip('"'))
        wanted = []
        for pat in [k.strip() for k in args.secret_keys.split(",") if k.strip()]:
            hits = [n for n in values if fnmatch.fnmatchcase(n, pat)] if any(c in pat for c in "*?[") else [pat]
            if not hits:
                print(f"WARNING: no key matches {pat}")
            wanted += [h for h in hits if h not in wanted]
        for key in wanted:
            if values.get(key):
                api.add_space_secret(args.space, key, values[key])
                print(f"Secret set: {key}")
            else:
                print(f"WARNING: {key} not found in {args.secrets_from}")

    commit = api.upload_folder(
        repo_id=args.space, repo_type="space", folder_path=args.folder,
        allow_patterns=args.include or DEFAULT_INCLUDE,
        commit_message=os.getenv("DEPLOY_MESSAGE", "Deploy"),
    )
    print(f"Uploaded: {getattr(commit, 'commit_url', commit)}")
    print(f"Space page: https://huggingface.co/spaces/{args.space}")

    if args.wait:
        last = None
        for _ in range(60):
            rt = api.get_space_runtime(args.space)
            if rt.stage != last:
                print(f"stage={rt.stage} hardware={rt.hardware}", flush=True)
                last = rt.stage
            if rt.stage in ("RUNNING", "RUNTIME_ERROR", "BUILD_ERROR", "CONFIG_ERROR", "NO_APP_FILE"):
                if rt.raw.get("errorMessage"):
                    print("error:", rt.raw["errorMessage"][:2000])
                raise SystemExit(0 if rt.stage == "RUNNING" else 1)
            time.sleep(10)
        raise SystemExit("Timed out waiting for the Space")


if __name__ == "__main__":
    main()
