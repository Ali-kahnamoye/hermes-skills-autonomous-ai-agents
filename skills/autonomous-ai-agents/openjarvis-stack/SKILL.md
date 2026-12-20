---
name: openjarvis-stack
description: Use when installing, running, or fixing OpenJarvis locally.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [openjarvis, local-ai, self-hosted, ollama, windows]
    related_skills: [hermes-agent]
---

# OpenJarvis local stack (Windows)

OpenJarvis (`github.com/open-jarvis/OpenJarvis`, Stanford SAIL / Hazy Research, Apache-2.0) is a local-first assistant framework: `jarvis` CLI, FastAPI server with an OpenAI-compatible API, React GUI, Ollama engine, skills/MCP. "Open Jarvis" reels on social media point here.

What is already installed on this machine:

| Thing | Path / value |
|---|---|
| Repo + venv | `~/OpenJarvis`, `.venv` (uv-managed Python 3.11) |
| State / config | `~/.openjarvis/config.toml` (+ `server.log`, `server.pid`) |
| GUI + API | `http://127.0.0.1:8000` (GUI is built into `src/openjarvis/server/static`) |
| Autostart | Windows scheduled task `OpenJarvis` → `jarvis.exe serve --host 127.0.0.1 --port 8000` |
| Launcher | `Desktop\Jarvis.bat` (health-check → start if down → open browser) |
| Default model | `qwen3.5:9b` via Ollama; TokenRouter cloud models through the `[engine.lmstudio]` slot |

## When to Use

Load this skill when the user asks to install, start, stop, upgrade, reconfigure, or troubleshoot OpenJarvis / "Open Jarvis" — including adding a cloud model provider, connecting Gmail or a messaging channel, setting up voice, or whenever `http://127.0.0.1:8000`, `~/.openjarvis/`, or `jarvis <cmd>` comes up.

Call the CLI as `cd ~/OpenJarvis && ./.venv/Scripts/jarvis.exe <cmd>` — every doc example assumes an activated venv, and a bare `jarvis` is not on PATH.

## Install / rebuild from scratch

1. **Prereqs**: Python 3.11–3.13 (`requires-python >=3.11,<3.14` — 3.14 has no numpy Windows wheels), git, Node 22+, Ollama running. Install uv with the official `astral.sh/uv/install.ps1` (lands in `~/.local/bin`, no admin).
2. `git clone --depth 1 https://github.com/open-jarvis/OpenJarvis.git && cd OpenJarvis`
3. `uv sync --python 3.11 --extra desktop` — deliberately **without** `--group desktop-native`: that group builds the mandatory-at-desktop `openjarvis-rust` extension and needs MSVC. CLI, server, GUI and chat all work without it; only `memory index/search` and deep research need it. Build it later with `references/windows-build-chain.md`.
4. `jarvis init --engine ollama --no-download --no-scan --no-analytics --force`. A bare `jarvis init` prompts for engine/model/analytics and aborts without a TTY; the flags skip every prompt.
5. Edit `~/.openjarvis/config.toml` — see `references/configuration.md` for the worked file (default model, agent, speech, cloud provider slot, security profile).
6. **Build the GUI**: `cd frontend && npm install && npm run build -- --outDir ../src/openjarvis/server/static --emptyOutDir`. The server only serves a UI if that directory exists. The non-Tauri frontend calls relative URLs, so same-origin :8000 is correct — leave `VITE_API_URL` unset.
7. `jarvis start`, then poll `http://127.0.0.1:8000/health`. First start takes ~30–40 s (torch/whisper imports); a `curl` immediately after `start` legitimately fails, so retry rather than reinstalling.
8. **Autostart** (per-user, no admin): register the scheduled task with PowerShell rather than `.\deploy\windows\jarvis-service.ps1` — that script can fail to parse under Windows PowerShell 5.1. Use `New-ScheduledTaskAction -Execute <repo>\.venv\Scripts\jarvis.exe -Argument 'serve --host 127.0.0.1 --port 8000' -WorkingDirectory <repo>` plus an `-AtLogOn` trigger, `-RestartCount 3`, `-ExecutionTimeLimit 0`, and `Register-ScheduledTask -Principal (New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited)`.

## Verify before claiming success (all four)

- `curl http://127.0.0.1:8000/health` → `{"status":"ok"}`
- `curl http://127.0.0.1:8000/v1/models` → aggregated model list (local + every cloud slot)
- `POST /v1/chat/completions` with a local model **and** with a cloud model, expecting a real completion each time
- `jarvis doctor` → ends with `N passed, 0 failures`; check the engine/model/speech lines it prints

Test the GUI by driving it, not by loading it: open `http://127.0.0.1:8000`, dismiss the one-time "Win a Mac mini" analytics/leaderboard modal (it covers the chat and looks like a broken UI), pick a model, send a message, and confirm the reply plus the latency/token footer.

## Pitfalls

- **Stale daemon**: if the server process dies, `~/.openjarvis/server.pid` survives and `jarvis start` reports "already running", then silently does nothing. Delete `server.pid` (and `server.lock`/`frontend.lock`) before starting. A dead old process holding port 8000 blocks the new one the same way.
- **`uzu` self-loop**: the `uzu` engine defaults to `http://localhost:8000`, i.e. OpenJarvis' own API port; discovery then treats the server as a second engine and can route back into itself. Point `[engine.uzu] host` at an unused port (`http://127.0.0.1:9`).
- **uv venvs have no pip**, so anything that shells out to pip — e.g. spaCy auto-downloading `en_core_web_sm` during Kokoro TTS init — dies with "No package installer found". `uv pip install --python .venv/Scripts/python.exe pip` first, then `python -m spacy download en_core_web_sm`.
- **faster-whisper picks CUDA** and then dies with `Library cublas64_12.dll is not found` on machines without cuBLAS. Set `[speech] device = "cpu"`, `compute_type = "int8"`; CPU `small` transcribes ~10 s of audio in a couple of seconds.
- **`jarvis stop` also stops a `jarvis gui` dev server** it spawned, so a stale vite on 5173 is not expected after a stop/start cycle.
- Settings that live in `config.toml` are read by the CLI *and* by the running server only after a restart — edit, then `jarvis stop` → `jarvis start`.

## Depth files

- `references/configuration.md` — the full working `config.toml`, cloud/provider slot recipe, speech stack, scheduled task details.
- `references/windows-build-chain.md` — MSVC Build Tools, Rust, cargo mirrors, maturin: everything needed to build `openjarvis-rust` (or any Python package with a Rust extension) on this machine.
