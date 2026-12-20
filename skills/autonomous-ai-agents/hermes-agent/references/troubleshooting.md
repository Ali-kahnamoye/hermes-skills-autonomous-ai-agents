# Troubleshooting

### Voice not working
1. Check `stt.enabled: true` in config.yaml
2. Verify provider: `python -c "import pm; pm.sync_venv(['stt-whisper'], explicit=True)"` or set API key
3. In gateway: `/restart`. In CLI: exit and relaunch.

### Tool not available
1. `hermes tools` — check if toolset is enabled for your platform
2. Some tools need env vars (check `.env`)
3. `/reset` after enabling tools

### Model/provider issues
1. `hermes doctor` — check config and dependencies
2. `hermes auth` — re-authenticate OAuth providers (or `hermes auth add <provider>`)
3. Check `.env` has the right API key
4. **GitHub Copilot** (`copilot` / `copilot-acp`) lives in the `github-copilot` labs plugin (`hermes plugins install github-copilot`); sign in with `hermes auth add copilot` — `gh` CLI logins are not read.

### Changes not taking effect
- **Tools/skills:** `/reset` starts a new session with updated toolset
- **Config changes:** In gateway: `/restart`. In CLI: exit and relaunch.
- **Code changes:** Restart the CLI or gateway process

### web_extract shows a stale page (result caching)
`web_search`/`web_extract` cache results for 20 minutes (PR #94618) — a
repeat fetch of the same URL within the TTL is served from cache, which
can look like "my website changes aren't showing up."

Automatic carveouts (always fetched live, never cached):
- localhost / 127.0.0.1 / `*.local` / `*.localhost` / single-label LAN
  hostnames / private + link-local IP ranges (dev servers, hot-reload
  builds, chat-GUI artifact previews)
- URLs matched by `security.website_blocklist`
- failed responses and keyless-rescue-served responses

Developing a site tested over the PUBLIC internet (Vercel/Netlify
preview, ngrok/cloudflared tunnel, staging domain)? Public DNS isn't
auto-carved-out — list the host in config.yaml:

```yaml
web:
  cache_exempt_hosts:      # always fetched live; effective immediately
    - mysite.vercel.app
    - "*.ngrok-free.app"
    - mysite.dev           # suffix match: also covers preview.mysite.dev
```

Blunt instruments: `web.cache_ttl_minutes: 1` (min) or
`web.cache_enabled: false` disables both caches entirely.

### Skills not showing
1. `hermes skills list` — verify installed
2. `hermes skills config` — check platform enablement
3. Load explicitly: `hermes -s name` (or the skill's own `/<name>` slash command)

### Gateway issues
Check logs first:
```bash
grep -i "failed to send\|error" ~/.hermes/logs/gateway.log | tail -20
```

Common gateway problems:
- **Gateway dies on SSH logout**: Enable linger: `sudo loginctl enable-linger $USER`
- **Gateway dies on WSL2 close**: WSL2 requires `systemd=true` in `/etc/wsl.conf` for systemd services to work. Without it, gateway falls back to `nohup` (dies when session closes).
- **Gateway crash loop**: Reset the failed state: `systemctl --user reset-failed hermes-gateway`

### Desktop "Resume failed: request timed out after 30s: session.resume" (gateway loop stalled)

Symptom cluster — treat all three lines as one bug, not three:
`Resume failed: request timed out after 30s: session.resume` (desktop toast),
`tui_gateway.ws: ws write slow (loop stalled >10.0s)`, and
`tools.registry: check_fn … did not answer within 10s`.

Cause: a `check_fn` availability probe blocks the gateway's event loop for its full 10 s budget
(the probe runs on a thread but `_call_check_fn` waits synchronously on the loop thread). The usual
blocker is a stale Nous Portal **guest** credential (`providers.nous.auth_method: anonymous`) trying
to refresh its anon JWT at `portal.nousresearch.com` on a network where that host's TLS handshake
never completes — every turn then stalls ~10 s per probe and the desktop's 30 s RPC deadline loses.

Diagnose (times each probe; anything over ~1 s is the culprit):
```bash
# run in the gateway's venv with HERMES_HOME set
python - <<'PY'
import faulthandler, threading, sys, tools.web_tools as wt
faulthandler.dump_traceback_later(8)   # shows the blocked httpx/TLS frame
t = threading.Thread(target=wt.check_web_api_key); t.start(); t.join(25)
PY
```
`curl --max-time 20 https://portal.nousresearch.com/` reporting `tls=0.000000 total=20s` (TCP connects,
TLS never completes) confirms the unreachable portal.

Fix — drop the unusable guest identity so nothing probes the portal (back up `auth.json` first, and
keep the profile's real provider keys untouched; `hermes logout --provider nous` refuses to clear a
guest, so call the module directly):
```python
from hermes_cli.anon_auth import clear_dead_guest
from hermes_cli.auth_nous import _clear_shared_nous_state
clear_dead_guest("guest token expired; portal unreachable")
_clear_shared_nous_state("guest token unreachable")   # stops boot re-adoption
```
Verify the four probes (`check_web_api_key`, `check_image_generation_requirements`,
`check_video_generation_requirements`, `check_x_search_requirements`) each answer in <0.5 s, then
check `errors.log` for zero `loop stalled` / `did not answer within` lines, and time a real
`session.resume` over the WS with `hermes_cli.gateway_client.connect_gateway()` (should be <3 s).
No gateway restart is needed: `auth.json` is re-read per call and the account cache TTL is 60 s.
Prevention: don't claim the Nous free tier on a network that cannot reach the portal.

### Chat-platform turns fail with "Your request was not processed"
The channel is connected (inbound logged, slash commands answered) but every real turn comes
back with that one-liner. Check `logs/errors.log` for the provider error: a 403
`insufficient_user_quota` means the configured `model.default` is out of credit on that key.
Fix by pointing the default at a model the key can still serve:
```bash
hermes config set model.default <model-the-key-can-serve>
```
No gateway restart is needed: `load_config()` re-reads the file by mtime/size and the agent
cache is keyed on the model, so the next message rebuilds the agent with the new model.

Confirm the diagnosis with `hermes -z "Reply with exactly: PONG"`: if that also returns a
billing/credit error, the whole install is blocked, not just one chat or cron job, so do not
try to fix individual jobs or prompts until credit is restored or the model is switched.
When the model has no working provider, a local Ollama model (`ollama list`, then run through
the ollama provider) is the offline fallback.

### Never `hermes gateway restart` from a desktop chat turn
On Windows the desktop chat's own tool calls run **inside** the `hermes-gateway run` process
(walk the PID chain from a `terminal` bash: it reaches the PID in `gateway_state.json`).
A restart therefore kills the live turn mid-flight. Change config and let it hot-reload, or
schedule the restart for after the turn.

### Platform-specific issues
- **Discord bot silent**: Must enable **Message Content Intent** in Bot → Privileged Gateway Intents.
- **Slack bot only works in DMs**: Must subscribe to `message.channels` event. Without it, the bot ignores public channels.
- **Windows-specific issues** (`Alt+Enter` newline, WinError 10106, UTF-8 BOM config, line endings): see `references/windows-quirks.md`.

### Auxiliary models not working
If `auxiliary` tasks (vision, compression, session_search) fail silently, the `auto` provider can't find a backend. Either set `OPENROUTER_API_KEY` or `GOOGLE_API_KEY`, or explicitly configure each auxiliary task's provider:
```bash
hermes config set auxiliary.vision.provider <your_provider>
hermes config set auxiliary.vision.model <model_name>
```

### "Reset permissions" / auto-approving everything
See `references/security-privacy.md` — wipe the "Always allow" stores, don't touch yolo mode.

