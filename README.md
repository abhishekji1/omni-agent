# OmniAgent v6 for Claude Code

This folder is a local plugin marketplace (`abhi-omni`) holding one plugin, `omni-agent`.

## Install (once)
Run in a terminal, from the folder that contains `omni-agent-marketplace`:
```
claude plugin marketplace add ./omni-agent-marketplace
claude plugin install omni-agent@abhi-omni
```
Or inside a Claude Code session: `/plugin marketplace add ./omni-agent-marketplace`, then `/plugin install omni-agent@abhi-omni`.

Quick test without installing: `claude --plugin-dir ./omni-agent-marketplace/plugins/omni-agent`

## Use
```
/omni-agent:omni-agent Build a RAG webpage that accepts TXT uploads and answers questions using an LLM API
```
Plain-language build requests also trigger it.

## Update
Edit files under `plugins/omni-agent/`, bump `version` in `plugins/omni-agent/.claude-plugin/plugin.json`, then run `/reload-plugins` in a session (a marketplace added from a local path reads the files in place).

## Credentials
Keys stay in the dotenv file named by the `SECRET_PATH_API_KEYS_AGENT` user environment variable (or a project `.env`). Never paste them into chat.
