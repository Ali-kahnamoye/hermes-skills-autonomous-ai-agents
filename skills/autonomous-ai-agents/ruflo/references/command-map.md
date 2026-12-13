# Ruflo command map (tested on Windows / Node 26 / CLI 3.87.0)

Every command below was executed on this machine. Output is trimmed to what matters.

## Invocation

```bash
ruflo --version                 # ruflo v3.87.0   (~0.5s, global install)
npx -y ruflo@latest --version   # same, ~4.7s   → only if the global binary is missing
npm i -g ruflo@latest           # install/update
```

Startup notice you will see repeatedly — it is normal, not an error:

```
[INFO] Started Ruflo background daemon for C:\path\project (stop: ruflo daemon stop)
```

## Init

```
ruflo init [--minimal|--full] [--skip-claude] [--no-signup] [--no-telemetry-prompt]
           [--no-skills-sh] [--no-plugin-install] [--no-global] [--codex|--dual|--grok]
           [--with-embeddings] [--dry-run] [--start-all|--start-daemon] [--force]
ruflo init wizard | check | skills | hooks | upgrade | repin
```

Headless Hermes recipe (exit 0, no prompts):

```bash
ruflo init --minimal --skip-claude --no-signup --no-telemetry-prompt \
           --no-skills-sh --no-plugin-install --no-global
```

Creates `.claude-flow/{config.yaml,data,logs,sessions}` (+ `.gitignore` entry). With `--skip-claude`
no `.claude/` dir is written.

## Memory

```
ruflo memory init          # sql.js WASM SQLite + 384-dim Xenova/all-MiniLM-L6-v2 embeddings + HNSW + temporal decay
ruflo memory store -k "<key>" --value "<text>" --namespace patterns
ruflo memory search -q "<query>"            # semantic; 1.2–1.4 s for a handful of entries
ruflo memory retrieve <key> | list | stats | peek | delete | purge | cleanup | compress
ruflo memory export <file> | import <file> | backup | distill | classify | select-operator
```

`memory stats` confirms the stack:

```
| Provider        | Xenova/all-MiniLM-L6-v2 |
| Dimensions      | 384                     |
| Semantic Search | yes                     |
| HNSW Index      | active (N entries)      |
```

`memory peek` is the read-only "where does data actually live" probe:

```
root: C:\path\project\.swarm (source: default)
| cli | ...\.swarm\memory.db | yes | 2 rows |
| mcp | ...                  | no  | unknown |
```

## Hooks / routing / learning

```
ruflo hooks pre-edit <file>        ruflo hooks post-edit
ruflo hooks pre-command <cmd>      ruflo hooks post-command
ruflo hooks pre-task --description "<task>"      # agent + model tier + complexity
ruflo hooks post-task
ruflo hooks route -t "<task>"                    # semantic router, no LLM
ruflo hooks explain                              # why that route?
ruflo hooks pretrain | build-agents | metrics | intelligence | worker | progress
ruflo hooks session-restore | session-end | notify | statusline
ruflo hooks context-plan                          # bounded bulk-read plan, metadata only
```

`hooks route -t "implement login endpoint with tests"` (captured):

```
Matched Pattern: feature-task
feature-task 63.0% | testing-task 62.0% | devops-task 60.0%
Primary Recommendation: architect 63.0%
Alternatives: coder 53.0% | tester 43.0%
Success Probability 63.0% · Duration 10-30 min · Complexity LOW
```

`hooks pre-task --description "add multiply with tests"` (captured):

```
Recommendations: Use tester as primary agent · Single agent recommended
Tier 2: HAIKU · Complexity 26% · Est. Latency 500ms · Cost $0.0002
[TASK_MODEL_RECOMMENDATION] Use model="haiku" for this task
```

## Swarm / agents / tasks

```
ruflo swarm init --topology hierarchical|mesh|hierarchical-mesh|ring|star|adaptive \
                 --max-agents 6 --strategy specialized [--v3-mode]
ruflo swarm status [--format json] | scale | stop | coordinate --agents 15 | pheromone
ruflo agent spawn -t coder          # REGISTERS a row (status: registered). Nothing executes.
ruflo agent list
ruflo task create -t implementation -d "Add multiply() with unit test" [--priority]
ruflo task list [--all] | status <id> | assign | retry | cancel
```

`swarm status --format json` exposes a real progress record:

```json
{"hasActiveSwarm": true, "tasks": {"total":0,"completed":0,"pending":0},
 "metrics": {"elapsedTime":"7s"}, "coordination": {"consensusRounds":0,"messagesSent":0}}
```

`task list` prints ID / type / description / priority / status / progress% — good mirror of `todo_list`.

## Analysis

```
ruflo analyze diff [--format json]     # risk score, classification, suggested reviewers, testing strategy
ruflo analyze complexity                # cyclo / cognitive / LOC per file, threshold flag
ruflo analyze code | symbols | imports | circular | boundaries | modules | deps | ast
```

`analyze diff` sample: `{"risk":{"overall":"low","score":0},"summary":"0 files changed (+0/-0), low risk"}`.
`analyze complexity` sample: `Files analyzed: 1 · Threshold: 10 · Flagged: 0 · Average complexity: 1`.

## Sessions / workflows / governance

```
ruflo session save -n "checkpoint-1" | list | restore <id> | current | export | import
ruflo workflow run -t <template> --task "<desc>" | validate -f <yaml> | list | status | stop | template
ruflo policy status | verify          ruflo claims ...        ruflo issues ...
ruflo metaharness score               ruflo security ...      ruflo providers ...
```

## Doctor

`ruflo doctor [--fix]` — checks Node/npm/git, config, daemon, memory DB (presence, `PRAGMA quick_check`,
native driver), API keys, MCP schema weight, AIDefence, MetaHarness, disk, TypeScript.
Baseline on a fresh, keyless, Hermes-only project: **24 passed / 12 warnings**, exit 0.
Warnings that are expected and harmless here: no API keys, no MCP config, agent-browser missing,
daemon not running, Claude marketplace not cloned, encryption at rest off.

## Daemon

```
ruflo daemon start|stop|status|logs
```

12 workers (map, audit, optimize, consolidate, testgaps, backup, harness, predict, document…), most idle.
It costs a background Node process — stop it when a run is over.

## Cleanup

```
ruflo cleanup            # dry run: lists artifacts it would remove
ruflo cleanup --force    # keeps files you edited/added
```
