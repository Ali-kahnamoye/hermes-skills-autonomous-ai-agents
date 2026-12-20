---
name: ruflo
description: "Use when a task needs Ruflo swarm/memory coordination."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [orchestration, multi-agent, swarm, memory, routing, ledger, ruflo, claude-flow]
    homepage: https://github.com/ruvnet/ruflo
    source: ruvnet/ruflo @ main (CLI v3.87.0, MIT)
    related_skills: [hermes-agent, claude-code, codex, ecc-engineering]
---

# Ruflo — the coordination ledger Hermes drives

## When to Use

Load this skill when any of these is true:

- the task spans **≥3 files, ≥2 parallel workers, or multiple turns** and needs coordination
- the user asks for **a swarm / multi-agent run**, or names ruflo / claude-flow explicitly
- the work should be **remembered and recalled semantically** across sessions (patterns, past fixes, repo facts)
- you need **AgentDB-style semantic search**, Q-learning/semantic **routing**, or a **task ledger**
- you want ruflo's **analysis** surface (`analyze diff|complexity|circular|symbols|imports|modules`)
- a project needs ruflo **bootstrap or health checks** (`init`, `doctor`, `plugin discovery`)

Skip it for one-shot edits, single-file fixes and quick questions — the ledger costs more than the task.

## What ruflo is (and isn't)

**One line:** Ruflo remembers, routes and records. Hermes executes.

Ruflo (`ruvnet/ruflo`, formerly `claude-flow`) is a multi-agent *orchestration harness*: persistent
memory with semantic search, task ledger, swarm topology records, learned routing, and code analysis.
It ships as three npm packages (`ruflo`, `claude-flow`, `@claude-flow/cli`) and runs as `ruflo <command>`.

Its own agent guide (`AGENTS.md`) states the invariant that matters most here:

> **1. ruflo = LEDGER** (tracks state, stores memory, coordinates) · **2. the agent = EXECUTOR**
> (writes code, runs commands, creates files) · **3. NEVER stop after calling ruflo — keep working.**

So `ruflo swarm start --objective "build the API"` builds nothing and `ruflo agent spawn -t coder`
spawns a *registry row* (status `registered`), not a worker. In Hermes, execution happens in
`terminal`, `execute_code`, and `delegate_task`. Read `references/hermes-role-map.md` before designing
a multi-agent run.

## Environment facts (verified on this box, 2026-12-12)

| Fact | Detail |
|---|---|
| Installed | `npm i -g ruflo@latest` → `ruflo v3.87.0` on PATH, **0.5 s** startup |
| Fallback | `npx -y ruflo@latest` works but costs **~4.7 s** per call — prefer the global binary |
| Node | v26.13.1 / npm 11.20; npm blocks install-scripts by default yet the CLI, memory DB, ONNX embeddings and HNSW all work without a native rebuild |
| Daemon | some commands auto-start it (`[INFO] Started Ruflo background daemon`); it is what keeps HNSW search live. `ruflo daemon status` / `ruflo daemon stop` |
| Files written | `.claude-flow/` (config, data, logs, sessions), `.swarm/memory.db` (the real store), `.claude/` if not skipped |
| “Hermes integration” | The README's claim is that ruflo **borrowed Hermes patterns** (`hermes-tier1.test.ts`: think-scrubber, tool-loop guardrail, prompt caching). There is **no Hermes host adapter** — drive the CLI from the terminal. |
| MCP surface | 400 advertised tools ≈ **79 k schema tokens** (doctor). Do not wire ruflo's MCP server into Hermes; the CLI is the same surface at ~30 tokens per call. |

## Bootstrap a project (headless, Hermes-only)

Upstream's `ruflo init` assumes Claude Code: it writes `.claude/settings.json`, enables marketplace
mods, and asks about signup/telemetry. For a Hermes-driven project use the script (idempotent):

```bash
bash ~/AppData/Local/hermes/skills/autonomous-ai-agents/ruflo/scripts/rf-bootstrap.sh
```

It is a thin wrapper over:

```bash
ruflo init --minimal --skip-claude --no-signup --no-telemetry-prompt \
           --no-skills-sh --no-plugin-install --no-global
ruflo memory init
ruflo doctor | tail -6
```

Add `--skip-claude` only when the project is *not* also used from Claude Code; drop it (and
`--plugin-install`) if the user does want the Claude Code surface.

## The loop — run every non-trivial task through it

```
0 PREFLIGHT  ruflo --version            (missing → npm i -g ruflo@latest)
             ruflo doctor               (baseline here: 24 passed / 12 warnings)
1 RECALL     ruflo memory search -q "<task keywords>"
             score ≥ 0.7 → reuse that pattern; 0.5–0.7 → read it; below → ignore
2 ROUTE      ruflo hooks pre-task --description "<task>"
             returns agent type + model tier + complexity% → decides delegate-or-not
3 RECORD     ruflo swarm init --topology hierarchical --max-agents N --strategy specialized
4 LEDGER     ruflo task create -t implementation -d "<unit of work>"   (per task)
5 EXECUTE    Hermes: terminal / execute_code / delegate_task          ← work happens here
6 STORE      ruflo memory store -k "<slug>" --value "<what worked, what bit>" --namespace patterns
7 CLOSE      ruflo hooks post-task · ruflo session save -n "<label>" · ruflo daemon stop
```

### Model tiers from `hooks pre-task` → what to do in Hermes

| Tier | Meaning | Hermes action |
|---|---|---|
| 1 | Deterministic (codemod/AST) | `execute_code` / `python` — no model call at all |
| 2 | Small model, low complexity (<40 %) | do it inline, or `delegate_task` a tight, single-file goal |
| 3 | Sonnet/Opus class, complex | `delegate_task` with rich context, or do it in-session with care |

### Memory namespaces (convention used here)

`patterns` (what worked), `solutions` (fix + root cause), `errors` (dead ends — search these first when
something breaks again), `project:<name>` (durable repo facts). Keys are short kebab slugs, values are
1–3 sentences with the *why*. Recall is semantic, so keywords in the value matter.

## Command surface (all verified)

| Need | Command |
|---|---|
| Health | `ruflo doctor` (`--fix` prints suggested commands, never auto-applies) |
| Status | `ruflo status`, `ruflo swarm status --format json`, `ruflo memory stats`, `ruflo memory peek` |
| Memory | `ruflo memory init\|store\|search\|retrieve\|list\|delete\|export\|import\|backup\|distill` |
| Routing | `ruflo hooks route -t "<task>"`, `ruflo hooks pre-task --description "<task>"`, `ruflo route task` (Q-learning), `ruflo route stats/feedback` |
| Tasks | `ruflo task create -t <type> -d "<desc>"`, `task list [--all]`, `task status <id>`, `task assign` |
| Swarm | `ruflo swarm init --topology hierarchical\|mesh\|hierarchical-mesh\|ring\|star\|adaptive --max-agents N --strategy specialized`, `swarm status`, `swarm scale`, `swarm stop` |
| Agents | `ruflo agent spawn -t coder` (**registry only**), `ruflo agent list` |
| Sessions | `ruflo session save -n <label>`, `session list/restore/current`, `session export/import` |
| Learning | `ruflo hooks pretrain`, `hooks build-agents`, `hooks metrics`, `hooks intelligence`, `hooks worker` |
| Analysis | `ruflo analyze diff\|code\|complexity\|symbols\|imports\|circular\|boundaries\|modules\|deps\|ast` |
| Workflows | `ruflo workflow run -t <template> --task "<desc>"`, `workflow validate -f <file>`, `workflow list` |
| Policy/security | `ruflo policy status\|verify`, `ruflo security`, `ruflo metaharness score` |

Full flags and real output samples: `references/command-map.md`.

## When NOT to use ruflo

Upstream says it and it holds: one-shot edits, single-file fixes, quick questions, anything a single
turn can do. If `memory search` + ledger bookkeeping costs more than the task, skip the ledger entirely.
Rule of thumb: **≥3 files, ≥2 workers, or a task you will face again → ledger it. Otherwise just do it.**

## Hard rules learned the hard way

- **Never run two writers in one worktree.** Parallel `delegate_task` workers get separate dirs/worktrees;
  ruflo's lease/claim records coordinate ownership, they do not grant it.
- **`--skip-claude` everywhere by default.** A plain `ruflo init` pollutes the repo with Claude Code
  settings and marketplace plugin stubs that Hermes never reads and `doctor` then warns about.
- **Stop the daemon** at the end of a long run (`ruflo daemon stop`) unless the session is still using memory.
- **Windows/MSYS:** `ruflo` is a native program — pass `C:/...` forward-slash paths, never `/c/...`,
  and `cd` with the bash builtin first.
- **Don't trust README claims about hosts.** Check `v3/@claude-flow/cli/src` for what a feature actually does
  (that is how the “Hermes tier-1” modules turned out to be borrowed patterns, not an adapter).
- **Doctor exits 0 even with warnings.** Judge health by the `Summary: N passed, M warnings` line and the
  `✗/⚠` rows, never by the exit code.
- **Memory is per-project.** The store is `<cwd>/.swarm/memory.db`; `ruflo memory search` in a dir that was
  never initialized prints `[ERROR] Database not found` **with exit 0** and creates nothing. Run the
  bootstrap script or `ruflo memory init` first; `ruflo memory peek` shows which store a cwd resolves to.
- **`ruflo cleanup`** removes only artifacts you did not edit (dry run by default) — use it instead of `rm -rf`.

## Reference library (vendored from upstream)

| File | Content |
|---|---|
| `references/hermes-role-map.md` | ruflo concept → Hermes tool mapping, which upstream features to skip and why |
| `references/command-map.md` | every command tested here, with flags and captured output |
| `references/gotchas.md` | captured failure modes (uninitialized store, exit codes) |
| `references/plugin-catalog.md` | 48 plugins / 163 skills with descriptions |
| `references/agent-personas.md` | 89 agent role prompts, grouped by family |
| `references/workflow-skills.md` | 46 capability skills (sparc, swarm-orchestration, hive-mind, …) |
| `references/upstream-skills/<plugin>/<skill>.md` | full text of every plugin skill |
| `references/upstream-agents/<name>.md` | full text of every agent persona |
| `references/upstream-workflows/<name>.md` | full text of every capability skill |
| `scripts/rf-bootstrap.sh` | idempotent headless bootstrap: init → memory init → doctor (tested) |

Upstream text is vendored verbatim: it speaks Claude Code (`Task`, `EnterWorktree`, `mcp__*` tools, `/plugin`).
Translate to Hermes equivalents — do not copy its tool names into a plan.
