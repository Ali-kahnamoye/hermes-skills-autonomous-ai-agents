# Ruflo concept → Hermes tool map

Ruflo was built for Claude Code (and Codex/Grok/Antigravity adapters exist upstream). In Hermes the
same job is split differently. This file is the translation layer — read it before writing a plan that
mixes ruflo commands with Hermes tools.

## Role split

| Layer | Ruflo's own answer | Hermes answer |
|---|---|---|
| Who writes code | Claude Code / Codex worker | **this session** (`write_file`/`patch`/`terminal`) or a `delegate_task` child |
| Who runs commands | host shell | `terminal` / `execute_code` |
| Who remembers | AgentDB (`memory store/search`) | **keep ruflo memory** — Hermes `memory` is a small always-on budget; ruflo is the unbounded, semantic store |
| Who coordinates parallel work | `swarm_init` + `Task` + `SendMessage` | `delegate_task` (one child per worker, isolated context) |
| Who tracks tasks | `task create/assign/complete` | ruflo task ledger, mirrored into `todo_list` when the user should see progress |
| Who decides the model | `hooks pre-task` tier → host model config | `hooks pre-task` tier → `delegate_task` `delegation.model`, or just do it inline |

## Feature-by-feature

| ruflo surface | Verdict for Hermes | Use instead |
|---|---|---|
| `memory store/search/stats/peek` | **Keep.** Real value: 384-dim ONNX embeddings + HNSW, ~1.3 s search | nothing in Hermes does semantic recall across sessions at this scale |
| `hooks pre-task` / `hooks route` | **Keep.** Cheap (no LLM) and gives agent type + tier + complexity | — |
| `task create/list/status` | **Keep** for multi-step visible work | also `todo_list` for user-facing progress |
| `swarm init` / `swarm status` | Keep as an **org chart record** (topology, agent count, progress %) | `delegate_task` does the actual fan-out |
| `agent spawn -t <type>` | Bookkeeping only — status stays `registered`, nothing runs | `delegate_task` with the persona prompt from `references/agent-personas.md` |
| `swarm start --objective` | Does **not** execute; it only records intent | run the work yourself, record tasks |
| `hooks pretrain` / `build-agents` / `metrics` | Keep — repo-level learning loop, no LLM | — |
| `analyze diff/complexity/circular/symbols/imports/modules/boundaries` | **Keep.** Genuinely useful for review and test-target selection | complements `search_files`/`rg` |
| `analyze ast` | Needs `@claude-flow/ruvector` (tree-sitter); often absent → falls back | `search_files` / `pygount` (see `codebase-inspection` skill) |
| `policy status/verify`, `metaharness score` | Optional governance; usable as a checklist read-out | — |
| MCP server (`ruflo mcp start`, 400 tools) | **Skip.** ~79 k schema tokens; Hermes has no reason to load it | the CLI |
| `.claude/settings.json`, `enabledPlugins`, `ruflo-mods`, marketplace clone, Monitor pane, `/plugin` | **Skip.** Claude Code UI surface, invisible to Hermes | — |
| `npx skills add ruvnet/ruflo --all` | **Skip.** Installs 267 skills into *Claude/Codex* dirs, not into Hermes | this skill + vendored `references/upstream-*` |
| `EnterWorktree` / `SendMessage` / `Task(name:)` | Not available | isolated workdirs per child; parents relay between children |
| `hive-mind`, `byzantine/raft/gossip` coordinators | Consensus theatre for a single-agent host | mention topology, don't simulate voting |
| `phone` / pairing, `chatgpt-plugin`, federation | Out of scope unless the user asks | — |

## Turning a ruflo agent type into a delegate_task goal

1. `ruflo hooks pre-task --description "<task>"` → primary agent type (e.g. `architect`, `coder`, `tester`).
2. Read `references/upstream-agents/agent-<type>.md` (vendored persona text).
3. Build the child goal as: *role line* + *verbatim file paths* + *acceptance criteria* + *what NOT to touch*.
   Children know nothing about this conversation — paste the context, don't allude to it.
4. Give each child its own worktree/dir when two children may write files (upstream invariant: one writer
   per worktree). Then verify the artifacts yourself before reporting success.

## Mapping the model tiers

`hooks pre-task` prints e.g. `Tier 2: HAIKU · Complexity: 26% · Confidence: 72%`.

- Tier 1 → no model: a script, codemod, or regex pass (`execute_code`).
- Tier 2 → inline, or `delegate_task` with a narrow goal; the child summary is cheap.
- Tier 3 → `delegate_task` with rich context (or do it in-session when judgement matters more than speed).

## What Hermes gives ruflo for free (don't rebuild it)

`web_search`/`web_extract`, browser automation, vision, TTS, cron jobs, persistent skills, and the
`delegate_task` fan-out. Ruflo's `browser-*`, `deep-research`, `cron-schedule` and `document-*` skills
overlap with these — use Hermes tooling and only borrow ruflo's *prompt text* when its methodology is better.
