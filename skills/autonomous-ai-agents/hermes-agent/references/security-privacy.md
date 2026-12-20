# Security & Privacy Toggles

Common "why is Hermes doing X to my output / tool calls / commands?" toggles — and the exact commands to change them. Most of these need a fresh session (`/reset` in chat, or start a new `hermes` invocation) because they're read once at startup.

### Secret redaction in tool output

Secret redaction is **on by default** — tool output (terminal stdout, `read_file`, web content, subagent summaries, etc.) is scanned for strings that look like API keys, tokens, and secrets before it enters the conversation context and logs. Leave it enabled for normal use:

```bash
hermes config set security.redact_secrets true       # keep enabled globally
```

**Restart required.** `security.redact_secrets` is snapshotted at import time — toggling it mid-session (e.g. via `export HERMES_REDACT_SECRETS=false` from a tool call) will NOT take effect for the running process. Tell the user to change it in config from a terminal, then start a new session. This is deliberate — it prevents an LLM from flipping the toggle on itself mid-task.

Disable only when you deliberately need raw credential-like strings for debugging or redactor development:
```bash
hermes config set security.redact_secrets false
```

### PII redaction in gateway messages

Separate from secret redaction. When enabled, the gateway hashes user IDs and strips phone numbers from the session context before it reaches the model:

```bash
hermes config set privacy.redact_pii true    # enable
hermes config set privacy.redact_pii false   # disable (default)
```

### Command approval prompts

By default (`approvals.mode: smart`), Hermes asks an auxiliary LLM to assess shell commands flagged as destructive (`rm -rf`, `git reset --hard`, etc.). The modes are:

- `smart` — auto-approve a low-risk command once, deny high-risk commands, and prompt when uncertain (default)
- `manual` — always prompt
- `off` — skip all approval prompts (equivalent to `--yolo`)

```bash
hermes config set approvals.mode smart       # recommended middle ground
hermes config set approvals.mode off         # bypass everything (not recommended)
```

Per-invocation bypass without changing config:
- `hermes --yolo …`
- `export HERMES_YOLO_MODE=1`

Note: YOLO / `approvals.mode: off` does NOT turn off secret redaction. They are independent.

### Mirroring exec approvals to another surface (answer from the phone)

A prompt only reaches the surface that raised it — a Desktop-app approval cannot be tapped from
Telegram. Server-side seam for a bridge: Desktop sessions ARE gateway sessions whose approvals sit in
the same in-memory queue (`approval.gate._gateway_queues`), so `resolve_gateway_approval(session_key,
choice, request_id=...)` answers a desktop prompt exactly like a native tap.

Working implementation on this machine: `$HERMES_HOME/plugins/approval-relay/` — `pre_approval_request`
hook → Telegram message; `/pending`, `/ok [n|id]`, `/no [n|id]` commands resolve it. Settings in
`$HERMES_HOME/plugin-data/approval-relay/settings.json` (`chat`, `include_telegram`, `disabled`).

Pitfalls that cost a rewrite:

- The `pre_approval_request` payload (`approval/gateway_wait.py`) carries `command, description,
  pattern_key, pattern_keys, session_key, surface` and **no `request_id`** — read it from
  `list_gateway_approvals(session_key)` inside the hook (the entry is enqueued before the hook fires).
- `coalesced=True` fires on followers of an identical approval — skip it or the user sees duplicates.
- Only sessions running **in the gateway process** can be answered from chat
  (`plugins.isolation: in_process`). A CLI/TUI in its own process raises the prompt in that process:
  mirror it for information only, and compare `os.getpid()` with `gateway_state.json`'s `pid`.
- New or edited user plugins load **live**: `hermes plugins disable X && hermes plugins enable X`
  reloads the running gateway (no `hermes gateway restart`, which would kill live chats).
- `approvals.timeout` defaults to 300 s; an unanswered prompt fails closed and the command does NOT run.

### "Reset permissions" / "make Hermes ask again"

The user usually means: wipe the accumulated "Always allow" state — NOT yolo
mode, and NOT a per-edit diff prompt (which doesn't exist; file writes never
go through the approval prompt, only shell commands do). Two stores hold it:

1. Shell-command allowlist: `hermes config set command_allowlist '[]'`
2. Shell-hook consent (only if present): `rm -f ~/.hermes/shell-hooks-allowlist.json`

Then sanity-check `hermes config get approvals.mode` (should not be `off`)
and confirm `--yolo` isn't baked into their launch alias or systemd unit.

### Shell hooks allowlist

Some shell-hook integrations require explicit allowlisting before they fire. Managed via `~/.hermes/shell-hooks-allowlist.json` — prompted interactively the first time a hook wants to run.

### Disabling the web/browser/image-gen tools

To keep the model away from network or media tools entirely, open `hermes tools` and toggle per-platform. Takes effect on next session (`/reset`). See `references/configuration.md` for the toolset list.

