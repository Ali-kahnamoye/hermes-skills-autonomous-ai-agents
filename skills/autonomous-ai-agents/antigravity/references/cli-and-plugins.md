# Antigravity CLI (`agy`) and plugin/MCP reference

Verified against <https://antigravity.google/docs/cli/reference>,
`/docs/cli/headless`, `/docs/plugins`, `/docs/mcp`, and `/docs/install`.
Run `/antigravity-guide <question>` inside any Antigravity agent for the
current answer when a flag or path looks different.

## Install, update, verify

| OS | Command | Binary |
|---|---|---|
| macOS / Linux | `curl -fsSL https://antigravity.google/cli/install.sh \| bash` | `~/.local/bin/agy` |
| Windows PowerShell | `irm https://antigravity.google/cli/install.ps1 \| iex` | `%LOCALAPPDATA%\agy\bin\agy.exe` |
| Windows CMD | `curl -fsSL https://antigravity.google/cli/install.cmd -o install.cmd && install.cmd && del install.cmd` | same |

- `agy --version` verifies. `agy install` configures PATH/shell aliases.
- `agy update` upgrades. Installer flags include `--skip-aliases`.
- First launch asks for color scheme, rendering mode (Alt-Screen/Inline), and
  workspace trust.

## Authentication

Unified across App, CLI, and IDE for the same OS user.

- **Personal Google account:** first `agy` run opens browser OAuth; later runs
  use the OS keyring silently (Windows Credential Manager).
- **Business / Gemini Enterprise / pay-as-you-go:** choose “Use a Google Cloud
  project”, pick billing model, project, and region. Require
  `aiplatform.googleapis.com`.
- **Remote SSH:** CLI prints a URL + code; complete in a local browser.
- **Gemini API key:**
  ```json
  // ~/.gemini/antigravity-cli/settings.json
  { "modelProvider": "gemini" }
  ```
  ```bash
  export GEMINI_API_KEY="..."   # .env is NOT read
  ```
  Settings only, no env var → startup error. Env var only → ignored.
- **ADC (headless):** `gcloud auth application-default login --project P`,
  then `export AGY_ADC_AUTH=true` (optional `GOOGLE_CLOUD_QUOTA_PROJECT`,
  `GOOGLE_CLOUD_LOCATION`).
- **Custom endpoint:** `GOOGLE_GEMINI_BASE_URL`.
- `/logout` purges the stored profile.

## Command-line flags

| Flag | Meaning |
|---|---|
| `-p`, `--print`, `--prompt` | one-shot headless run, prints response |
| `--output-format text\|json\|stream-json` | print-mode shape (default `text`) |
| `--input-format text\|stream-json` | print-mode input shape |
| `--json-schema <schema\|file\|type>` | structured output in `structured_output` |
| `--print-timeout 0s` | turn limit; 0 = wait for completion |
| `--model <id>` | session model (unknown model exits non-zero in print mode) |
| `--effort low\|medium\|high\|xhigh` | reasoning depth where supported |
| `--agent <name>` | custom agent for the session |
| `--mode default\|accept-edits\|auto\|plan` | execution mode |
| `--sandbox` | OS-contained terminal sandbox where available |
| `--dangerously-skip-permissions` | auto-approve every tool (avoid for spend) |
| `--add-dir <path>` | add workspace directory (repeatable) |
| `-c`, `--continue` | continue most recent conversation |
| `--conversation <id>` | resume a specific conversation |
| `-i`, `--prompt-interactive` | run an initial prompt and stay interactive |
| `--remote-control` | create a Remote Control connection at start |
| `--remote-agent` | run conversations on Remote Agents |
| `--project`, `--new-project` | target/create project |
| `--disable-slash-commands` | no slash/skill expansion in print mode |
| `--log-file <path>` | override log path |

## Subcommands

`agy acp` (ACP stdio server) · `agy agents` · `agy changelog` ·
`agy conversations list|clean|compact` · `agy help` · `agy install` ·
`agy mcp add|remove|list|enable|disable` · `agy mic-serve` · `agy models` ·
`agy plugin install|uninstall|list|enable|disable` ·
`agy remote-control start|status|stop` · `agy update` ·
`agy usage [--json]`.

## Slash commands worth memorizing

`/plan` implementation plan · `/goal` run until verified · `/grill-me`
interview first · `/boost` deep reasoning · `/swarm` workers + verifier ·
`/teamwork` long-horizon teams (paid) · `/browser` browser subagent ·
`/skills` list/reload · `/plugin` plugin manager · `/mcp` MCP manager ·
`/model`, `/effort`, `/usage`, `/credits`, `/config` · `/resume`, `/fork`,
`/rewind`, `/compact` · `/artifact` review panel · `/diff` · `/schedule`
cron/timer · `/learn` turn a correction into a rule/skill · `/voice`
(`/voice live`, `/voice dictate`).

Keybindings: `Shift+Tab` cycles modes; `Ctrl+R` artifact review; `Alt+J`
jump to waiting subagent; `Ctrl+K` approve subagent action; `Alt+S` swarm
board; `Esc Esc` transcript/rewind.

## Headless mode

```bash
# text
agy -p "In one sentence, what is a git rebase?"

# JSON envelope
agy -p "Summarize this repo" --output-format json | jq '.response'

# structured output
agy -p "Parse v2.14.3" --output-format json \
  --json-schema '{"type":"object","properties":{"major":{"type":"integer"},"minor":{"type":"integer"},"patch":{"type":"integer"}},"required":["major","minor","patch"]}'

# NDJSON progress
agy -p "Run the tests and report failures" --output-format stream-json

# continue / resume
agy -c -p "now fix the first failure"
agy -p "..." --conversation <conversation_id>
```

JSON fields: `conversation_id`, `status` (`SUCCESS`/`ERROR`), `response`,
`error`, `duration_seconds`, `num_turns`, `structured_output`,
`json_schema`, `usage.{input,output,thinking,cache_read,total}_tokens`.

Rules that bite:

- stdout = answer, stderr = diagnostics. Capture them separately.
- Unauthenticated headless runs exit with “authentication required” instead of
  hanging; authenticate interactively once first.
- A tool that needs approval it cannot get is soft-denied: **exit 0** plus a
  stderr notice naming the tool. Check stderr.
- Unknown `--model` exits 1 by design.
- Default mode asks for shell commands; auto mode (where available) runs safe,
  reversible actions and still stops at risky/outside-workspace writes.

Pre-grant tools with rules instead of skipping permissions:

```json
// ~/.gemini/antigravity-cli/settings.json
{ "permissions": { "allow": [
  "command(git)",
  "command(regex:npm run (build|lint|test))",
  "write_file(/tmp/build-output)"
] } }
```

## Plugins

```bash
agy plugin install kling-ai                     # marketplace id
agy plugin install https://github.com/invideoio/skills   # repo URL
agy plugin install .                            # local checkout
agy plugin list
agy plugin enable|disable|uninstall <name>
agy plugin validate --strict .                 # authoring check
```

- Marketplaces: `antigravity-plugins-official` (Google), `antigravity-plugins-partners`.
- Locations: workspace `.agents/plugins/<name>/`; global
  `~/.gemini/config/plugins/<name>/`. `plugin.json` must sit at the folder root.
- A plugin can ship skills, rules, custom agents, sidecars, and MCP config
  (`mcp_config.json` with `serverUrl`).
- Cards on antigravity.google/docs/marketplace deep-link as
  `antigravity://customizations/marketplaces/<marketplace>/plugins/<id>`.
- Reload the App after a manual (non-CLI) install.
- Some plugins are CLI-first even though an MCP server exists; prefer the CLI
  path when its skills say so (invideo does).

## MCP

```bash
agy mcp list
agy mcp add <name> <command> [args...]        # stdio
agy mcp add --server-url https://host/mcp <name>   # remote
agy mcp enable|disable|remove <name>
```

Remote auth:

- OAuth 2.0 + PKCE is automatic for servers supporting CIMD or DCR; local
  callback is `https://antigravity.google/oauth-callback`.
- `authProviderType: "google_credentials"` attaches ADC only to trusted Google
  domains, localhost, or unix sockets.
- Custom headers are supported; they are only sent to the configured origin.
- Tools are lazy-loaded by default — read the schema before the first call.

## Remote Agents and Remote Control

- `/remote-control on|off` or `agy remote-control start|status|stop` exposes a
  local CLI session to the browser (antigravity.google.com); useful from a phone.
- `--remote-agent` runs the conversation in a Google-managed cloud workspace;
  local-only skills are not available there (repo skills under `.agents/skills`
  and personal skills uploaded in Customizations are).

## Settings and paths

| Path | Holds |
|---|---|
| `~/.gemini/antigravity-cli/settings.json` | CLI settings: `modelProvider`, `agentMode`, `permissions`, `editor`, statusline, keybindings pointer |
| `~/.gemini/antigravity-cli/keybindings.json` | keymap (delete to reset) |
| `~/.gemini/config/config.json` | global plugins, sidecars, `userSettings` (e.g. `enableAdc`) |
| `~/.gemini/config/plugins/<name>/` | installed global plugins |
| `.agents/skills/`, `.agents/plugins/` | workspace skills/plugins |
| `~/.gemini/antigravity/` | app state: conversations, brain, plugin_data, sidecar_data |

## Troubleshooting quick hits

- `agy` not found → PATH; run `agy install` or add `%LOCALAPPDATA%\agy\bin`.
- Key set but ignored → `modelProvider` missing; `.env` not read.
- Plugin installed, tools missing → disabled, unauthenticated, or admin
  `pluginsDisabled`.
- `agy plugin install name@marketplace` → “unknown marketplace”: install by
  exact id or URL.
- TLS/revocation errors from curl on this Windows host → `--ssl-no-revoke`.
- App sees a plugin the CLI doesn’t (or vice versa) → different plugin roots
  (workspace vs global); check both.
