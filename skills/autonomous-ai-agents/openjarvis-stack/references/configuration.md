# Configuration reference — OpenJarvis

All runtime state lives under one root: `~/.openjarvis/` (override with `OPENJARVIS_HOME`). Config: `~/.openjarvis/config.toml`; credentials: `~/.openjarvis/connectors/*.json`.

## Worked config.toml (this machine)

```toml
[engine]
default = "ollama"                      # keep the local engine as default

[engine.ollama]
# host = "http://localhost:11434"

# OpenAI-compatible cloud slot repointed at a gateway (see recipe below).
[engine.lmstudio]
host = "https://api.tokenrouter.com"

# uzu defaults to localhost:8000 = this server's own port -> self-loop.
[engine.uzu]
host = "http://127.0.0.1:9"

[intelligence]
default_model = "qwen3.5:9b"
model_code = "deepseek/deepseek-v4.1-flash-1017-free"   # per-tier model presets: model_chat/model_short/model_long/model_code

[agent]
default_agent = "orchestrator"          # simple = plain chat; orchestrator = tool selection

[security]
profile = "personal"                    # doctor nags until a profile is set

[tools]
enabled = ["code_interpreter", "web_search", "file_read", "shell_exec"]

[speech]
backend = "faster-whisper"
model = "small"
device = "cpu"
compute_type = "int8"
tts_backend = "kokoro"
voice_id = "bm_george"

[analytics]
enabled = false
choice_recorded = true
```

## Adding any OpenAI-compatible cloud provider

Engine config dataclasses carry **only a `host`** — there is no `api_key` field. Keys come from environment variables named `<ENGINE_ID_UPPER>_API_KEY` (hyphens → underscores), and the engine appends `/v1` to the host unless it already ends there.

1. Pick a registered OpenAI-compatible engine slot you are not using (`lmstudio`, `vllm`, `exa`-style slots all exist; `lmstudio` defaults to a port nothing else uses on Windows).
2. Set `[engine.<slot>] host = "https://gateway.example.com"` in `config.toml`.
3. Set the key at user scope so logon-started services see it: `setx LMSTUDIO_API_KEY "<key>"`. The current shell does not get it — export it before `jarvis start`, or restart the shell.
4. Leave `[engine] default` on the local engine; `jarvis ask -e <slot> -m <model-id>` and the GUI model picker (which lists every engine's models) do the switching.

The GUI model picker reads the aggregated `/v1/models` of all healthy engines, so a working cloud slot immediately adds its catalog to the UI.

### Validate a key before wiring it

```bash
curl -s -H "Authorization: Bearer $KEY" https://gateway/v1/models -w '\n%{http_code}\n'
curl -s -X POST https://gateway/v1/chat/completions -H "Authorization: Bearer $KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"<id>","messages":[{"role":"user","content":"Say OK"}],"max_tokens":10}'
```

- A `401` from **every** header form (`Authorization: Bearer`, bare `Authorization`, `x-api-key`, `api-key`) and from unauthenticated `/v1/models` means the key is invalid/expired — say so instead of "repairing" the token.
- Some gateways distinguish a *management* key (`/api/management/...`, returns `management key is invalid`) from an inference key; a key that fails both is simply not usable.
- A `403 insufficient_user_quota` on a `:free` model means the account cannot use that model right now even though it appears in `/v1/models`.
- Model IDs are gateway-specific; check the exact string against `/v1/models` rather than assuming a vendor prefix exists.

## Speech stack (free/local)

- **STT**: `faster-whisper`, `model = "small"`, `device = "cpu"`, `compute_type = "int8"`. CUDA path needs cuBLAS (`cublas64_12.dll`) and fails without it.
- **TTS**: `kokoro` — needs the pip package, which the `desktop` extra does not install:
  `uv pip install --python .venv/Scripts/python.exe "kokoro>=0.9" soundfile`
  then (because uv venvs ship no pip) `uv pip install ... pip` and `python -m spacy download en_core_web_sm`, otherwise the first synthesis dies with "No package installer found".
- Kokoro voice IDs: `bm_george`/`bm_lewis` (British male), `bf_emma` (British female), `af_*`/`am_*` (American). Kokoro has **no Persian voice** — for Persian output configure `tts_backend = "elevenlabs"` (or cartesia/openai_tts) with the matching API key.
- Backend priority when unset: kokoro → openai_tts → cartesia → elevenlabs; a backend whose health check fails is skipped.
- TTS is CLI-side (`jarvis chat --voice`) and in the digest flow; the web GUI has no TTS route.

## Data sources / channels

- `jarvis connect <source>`; `jarvis connect --list` shows state. One Google OAuth covers gdrive/gcalendar/gcontacts/gmail/google_tasks and writes `~/.openjarvis/connectors/google.json`.
- Google connectors need the **user's own** OAuth client: there is no bundled client ID. `jarvis connect gmail` prompts for Client ID/Secret (OAuth 2.0 client, type **Desktop app**, loopback callback) and aborts without them. Alternative that avoids Cloud Console: the `gmail_imap` connector with an App Password.
- Channels exist for Telegram (python-telegram-bot), WhatsApp (Cloud API or Baileys bridge), Slack, Discord, iMessage, email, and others — each needs its own token/credential; nothing is zero-config.
- `jarvis channel list` needs `--channel-type` or `[channels] default_channel`, otherwise it just errors.

## Scheduled task (autostart)

Registered per user, no admin needed:

```powershell
$exe = 'C:\Users\<user>\OpenJarvis\.venv\Scripts\jarvis.exe'
$root = 'C:\Users\<user>\OpenJarvis'
Register-ScheduledTask -TaskName 'OpenJarvis' \
  -Action (New-ScheduledTaskAction -Execute $exe -Argument 'serve --host 127.0.0.1 --port 8000' -WorkingDirectory $root) \
  -Trigger (New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME) \
  -Settings (New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1) -ExecutionTimeLimit (New-TimeSpan -Seconds 0)) \
  -Principal (New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited)
```

Use the absolute `jarvis.exe` rather than `uv run jarvis` so the task does not depend on `uv` being on PATH. Write the PS1 to a file with ASCII only and run it with `powershell -NoProfile -ExecutionPolicy Bypass -File` — the repo's own `deploy/windows/jarvis-service.ps1` tripped a parse error under Windows PowerShell 5.1.
