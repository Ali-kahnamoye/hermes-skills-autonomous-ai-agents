---
name: antigravity
description: "Drive Google Antigravity agents and produce video with it."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Antigravity, Google, Gemini, Agent, Video, Kling, invideo, MCP, CLI]
    related_skills: [claude-code, codex, opencode, remotion, video-editing]
---

# Google Antigravity — surfaces, plugins, and video production

Antigravity is Google's agentic command center: a desktop App, a web app
(Remote Agents / Remote Control), the `agy` terminal agent, IDE extensions,
and a Python SDK. It plans, edits files, runs terminals, drives a browser,
and — through plugins — generates and edits video. This skill is the map:
which surface to use, how plugins and OAuth work, and how to take a video
from brief to verified MP4 without wasting credits.

Ground truth lives at <https://antigravity.google/docs>. Verify version-
specific behavior there or with `/antigravity-guide` inside the agent
instead of trusting memory.

## When to Use

Load this skill when the task mentions Google Antigravity, `agy`, Antigravity
plugins/MCP, or asks to generate, edit, assemble, or QA a video with
Antigravity (Kling, invideo, Gemini API, `/browser` recordings). Don't load it
for unrelated Gemini API coding or for Hermes' own video skills (remotion,
hyperframes, video-editing) unless Antigravity is the surface being driven.

## Surfaces and when to use them

| Surface | Entry | Use for |
|---|---|---|
| Antigravity App | desktop app | interactive work, built-in browser, artifacts, plugin OAuth, watching an edit land |
| Antigravity Web | antigravity.google.com | cloud Remote Agents; Remote Control of a local App/CLI session from any browser |
| Antigravity CLI | `agy` | scripted and headless runs, CI, plugin management, fast TUI sessions |
| IDE extensions / Antigravity IDE | VS Code, VS, JetBrains, Eclipse, Android Studio, Zed, Xcode | in-editor agent, tab completion, diffs |
| Python SDK | `google-antigravity` | custom agents, custom tools (can return Video), policies, eval |

Models (late 2026): Gemini 4 Neon (default on paid plans, 512K context,
Low/Medium/High/Extra), Gemini 4 Carbon, Gemini 4 Hydrogen (default on
Free), Gemini 4 Argon, Orchestrator (planner + executor), Claude Sonnet/
Opus 5.5, Gemini 3.x Flash. Switch with the picker or `--model`; reasoning
depth with `--effort low|medium|high|xhigh`. `agy models` lists what the
account can actually use.

## Setup and auth

- App: installer from antigravity.google/download; sign in with a personal
  Google account (Free/Pro/Ultra), a Gemini Enterprise/Cloud project, or ADC.
- CLI, macOS/Linux: `curl -fsSL https://antigravity.google/cli/install.sh | bash`
  → `~/.local/bin/agy`.
- CLI, Windows PowerShell: `irm https://antigravity.google/cli/install.ps1 | iex`
  → `%LOCALAPPDATA%\agy\bin`. CMD: download and run `install.cmd`.
  If `agy` is not found afterwards, run `agy install` (it fixes PATH) or add
  that folder to PATH yourself.
- Auth is unified across App, CLI, and IDE on one machine; the CLI first
  tries the OS keyring (Windows Credential Manager) and signs in silently.
- CI/headless: either authenticate interactively once, or use ADC
  (`gcloud auth application-default login`, then `AGY_ADC_AUTH=true`), or a
  Gemini API key — which only works when `modelProvider` is `gemini` in
  `~/.gemini/antigravity-cli/settings.json`. A bare `GEMINI_API_KEY` does
  nothing.

Key paths: CLI settings `~/.gemini/antigravity-cli/settings.json`; global
config `~/.gemini/config/config.json`; global plugins
`~/.gemini/config/plugins/<name>/`; workspace plugins `.agents/plugins/`;
workspace skills `.agents/skills/` (legacy `.agent/skills/`).

## Skills, plugins, MCP

- An Antigravity skill is a folder with `SKILL.md` (YAML `name`,
  `description`) plus optional `references/`, `scripts/`, `examples/`.
  Limits: 800 lines or 45 KiB per file read, 24 KB body per skill, and all
  customizations share a 20,000-token budget — keep descriptions short.
- A plugin bundles skills, rules, custom agents, and MCP servers. Install by
  marketplace id or repo URL: `agy plugin install gemini-api`,
  `agy plugin install https://github.com/klingai-dev/antigravity-plugin`,
  `agy plugin install https://github.com/invideoio/skills`.
  Manage: `agy plugin list|enable|disable|uninstall`. In the App:
  Customizations → Marketplace / Installed.
- Remote MCP servers are declared with `serverUrl`; Antigravity runs OAuth 2.0
  + PKCE automatically (CIMD or dynamic client registration, callback
  `https://antigravity.google/oauth-callback`). Sign-in happens in the browser;
  the agent never needs your password or the auth code.
- MCP tools are lazily loaded: an agent must read a tool's schema before
  calling it. If a plugin's tools are invisible, check that it is enabled and
  authenticated (`/mcp`, or Customizations → Installed → MCP Servers).

## Video production — pick the route first

| If the job is… | Route | Why |
|---|---|---|
| One or more generated shots from text/images | **Kling AI plugin** | direct text/image-to-video, 5–10 s clips, HDR, Elements, fast |
| A finished edit: cuts, captions, voice, music, grade, export | **invideo plugin** | real multitrack timeline, generation + editing + export in one project |
| Motion graphics, data-driven or code-driven video | **render in the workspace** | ffmpeg / Remotion / Manim; deterministic, free, versionable |
| A demo of an app or browser flow | **`/browser` recordings** | Chrome-driven session recorded to MP4 as an artifact |
| A custom API pipeline (Veo etc.) | **Gemini API plugin + SDK** | own key and billing; the plugin ships current SDK patterns |

Universal rules for every route:

1. **Brief before generation.** Platform, aspect, duration, audience, existing
   assets, tone, captions/voice/music, and a credit cap. Use
   `templates/video-brief.md`.
2. **Approval before spend.** Generation costs credits (Antigravity plan
   credits are separate from Kling/invideo credits). Ask, show the price and
   settings, wait for a yes. Never run spend in auto mode or with
   `--dangerously-skip-permissions`.
3. **One variable per retry.** Max three attempts per asset, then stop and
   report. Re-attach references every call — models have no memory between
   calls.
4. **Verify the file, not the chat.** Task status + a playable file + technical
   QA (`scripts/video_qa.py`) + eyes on the first/last frame and the cut
   points. Only then say done.

### Route A — Kling AI (plugins/marketplace, remote MCP)

Setup: install the plugin (`agy plugin install https://github.com/klingai-dev/antigravity-plugin`),
confirm its server is `https://kling.ai/mcp/plugin`, then authenticate in the
browser (App: Customizations → Installed → MCP Servers → Authenticate; CLI:
start `agy`, follow the prompt, check `/mcp`). Verify read-only first:
“show my models and credit balance; don't generate anything.”

Prompt skeleton for a shot (keep it one action, one camera move):

```
[subject + one action]. [one camera move]. [lighting]. [style/lens].
Preserve: [identity / product / composition to hold].
No on-screen text, no extra characters, no logos.
```

Settings to state before approving: model (Kling 4.0 or 4.0 Flash), duration
(~5 s per action, ~10 s for dialogue or two beats), ratio, resolution (1080p
default, 4k only if offered and needed), HDR on/off, sound, and reference
roles (first frame, tail frame, element/identity, style, motion). A
multi-shot storyboard is **one** video task, not one task per shot.

### Route B — invideo (timeline + generation, MCP or CLI)

Setup: plugin from the Marketplace (or `agy plugin install https://github.com/invideoio/skills`),
then sign in when prompted and pick the workspaces the agent may use. If the
invideo CLI is present, `invideo auth status` must show a user before any job;
the CLI is the most reliable path and works outside the App too.

Work loop: open or create a project → register the agent name → read the
existing timeline before editing → work on a branch → edit → check → show the
person the link with timecodes → export only on approval.

Cost discipline (non-negotiable): `--dry-run` first, say the price, run with
`--max-credits` equal to what you said, pass `--idempotency-key`, report the
spend. Editor edits are free; generation is not.

Model choice: Seedance 2.5 for video from reference media with sound
(`.frames` for start+end, `.r2v` references, `.edit` one change, `.extend`
continuation); `nanobanana_pro` for photoreal stills and locked characters;
latest GPT Image for text-in-image, UI, infographics; ElevenLabs for voice,
music, SFX; Meshy for 3D. When narration exists, generate the voice first,
measure it, then generate picture to fit.

### Route C — render in the workspace (code-driven)

Use when the video is type, charts, UI, diagrams, slides, or a repeatable
template. ffmpeg for assembly/encode, Remotion or Manim for motion, HTML +
HyperFrames for web-native compositions. Keep sources and a render script in
repo so the video can be regenerated; write the MP4 next to them.

```bash
# stills → 9:16 slideshow, 3 s each, crossfade, loudness-normalised
ffmpeg -framerate 1/3 -i stills/%03d.png -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p" \
  -c:v libx264 -crf 18 -r 30 -c:a aac -b:a 192k -shortest out.mp4
```

### Route D — demo recordings (`/browser`)

`/browser <task + completion check>` drives Chrome, and the session recording
is saved as an MP4 artifact (Chrome's built-in recorder). Use it for product
demos, bug repros, and before/after UI proof. On a CLI host you need Node
(`npx`) and Chrome 144+, with remote debugging allowed for that instance.

### Route E — Gemini API plugin (own key)

`agy plugin install gemini-api` adds current Gemini API skills (Interactions
API, Live API, official GenAI SDKs, image/video generation). Use it when the
workflow must be code and billed to your own key; read the plugin's skill and
<https://ai.google.dev/gemini-api/docs> for model IDs rather than guessing.

## Operating discipline

- **Two budgets.** Antigravity plan quota (`/usage`, `/credits`, `agy usage`)
  is separate from partner credits (Kling, invideo). Report which one you spent.
- **Headless honesty.** `agy -p` prints diagnostics to stderr and the answer to
  stdout. A tool that needs approval it cannot get is soft-denied: exit 0 with
  a stderr notice — check stderr, not just the exit code. An unknown `--model`
  exits non-zero on purpose.
- **Artifacts are the review surface.** Plans, walkthroughs, screenshots, and
  browser recordings are how a human steers without watching every tool call.
- **Never fabricate media results.** No “generated” claim without a task id, a
  playable file, and a probe. If a provider is down or credits are short, say so.
- **Language.** Match the user's language in deliverables and prompts to the
  video model (English prompts usually prompt better; keep on-screen text in
  the target language and proofread it letter by letter).

## Pitfalls

- `GEMINI_API_KEY` alone is ignored; set `modelProvider: "gemini"` too, and
  remember `.env` files are not read.
- `agy` installed but “not found”: PATH. Use `agy install` or the printed bin dir.
- Plugin installed but tools missing: not authenticated, plugin disabled, or
  the org disabled plugins (`pluginsDisabled`).
- `agy plugin install invideo@invideo` fails — invideo is not a marketplace id;
  use the GitHub URL or the Marketplace card.
- Passing a repo path instead of a URL to `agy plugin install` fails with
  “target must be a directory”.
- Kling: one camera move per 5 s shot; a storyboard is one task; don't lower a
  higher default resolution without being asked.
- Seedance/invideo: attachment order is binding (@Image1…); prompts past ~150
  words lose instructions; `generate_audio` off when a separate voice-over
  will sit under the clip.
- Video “done” with a black first frame, clipped audio, wrong aspect, or burned
  in typos is a failure. Run `scripts/video_qa.py` and look at frames.
- **Restricted regions (Iran and similar):** a patched `language_server.exe`
  does not guarantee access. The App can still answer every prompt with
  “You do not have a valid license of this product … (#3501)”, and the plugin
  OAuth callback `antigravity.google/oauth-callback` can return
  **403 Forbidden**. Both are server-side geo/account gates, not local bugs —
  fix the egress (real VPN/TUN) first, then re-login, then retry the plugin.
  A free VPN with 0 bytes left is not a fix. See `antigravity-patch` skill.
- Plugin auth codes from the OAuth callback expire in a couple of minutes.
  Paste the code the moment it appears, or restart sign-in and use the fresh one.
- Windows: this host's bash does not translate paths for native tools; pass
  `C:/...` paths to `agy`/python, and quote the backtick in the username.

## References

- `references/video-production.md` — prompts, settings, platform specs, QA,
  ffmpeg recipes, troubleshooting. Read before any video job.
- `references/cli-and-plugins.md` — every `agy` command/flag, headless JSON,
  permissions, auth, plugin/MCP management.
- `scripts/video_qa.py` — ffprobe/EBU R128/black-frame gate for a delivered file.
- `templates/video-brief.md` — the brief to fill before spending credits.
