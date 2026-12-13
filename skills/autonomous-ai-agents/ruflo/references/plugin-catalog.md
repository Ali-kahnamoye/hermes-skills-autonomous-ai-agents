# Ruflo plugin catalog (generated)

Generated from upstream (`plugins/*/skills/*/SKILL.md` + `.claude-plugin/plugin.json`).

Total: 163 skills across 48 plugins.

Full text of any skill: `references/upstream-skills/<plugin>/<skill>.md`.


## ruflo-adr (v0.5.8)

ADR lifecycle management — create, index, reconcile, supersede, check compliance, and link Architecture Decision Records to code via AgentDB hierarchical store + causal edges (supersedes/amends/depends-on/related)

- **adr-create** — Create a new Architecture Decision Record with sequential numbering and AgentDB registration
- **adr-index** — Build or rebuild the ADR index + dependency graph by running scripts/import.mjs (handles v3-style and plugin-style ADR formats; one Bash call vs hundreds of MCP round-trips)
- **adr-reindex** — Reconcile the ADR index against a DELETED ADR file or relation line by dropping and rebuilding adr-patterns + adr-edges from scratch (scripts/reindex.mjs). Use when adr-index…
- **adr-review** — Review code changes against accepted ADRs for compliance violations
- **adr-verify** — Read back adr-patterns + adr-edges namespaces, surface dangling refs / supersede cycles / Unknown statuses; exit 1 on cycles

## ruflo-agent (v0.4.4)

Local WASM and managed cloud runtimes with bounded dynamic workflows, live capability discovery and session-local mod policy.

- **managed-agent** — Run an Anthropic Claude Managed Agent — a cloud agent harness (container + filesystem + tools), the cloud counterpart of the local wasm-agent runtime
- **managed-workflow** — Discover and run bounded remote dynamic workflows with Ruflo mod policy, worker inspection and independent acceptance gates
- **nested-subagents** — Spawn nested sub-agents (agents that spawn sub-agents, up to depth=5) via Claude Code's native Task tool — for context-managed deep delegation
- **wasm-agent** — Create and manage sandboxed WASM agents for isolated code execution
- **wasm-gallery** — Browse, publish, and install WASM agents from the community gallery

## ruflo-agentdb (v0.4.14)

Substrate plugin for Ruflo memory: AgentDB controller bridge (15 agentdb_* MCP tools), RuVector ONNX embeddings (10 embeddings_* tools incl. RaBitQ 32x quantization), and WASM HNSW pattern router (3 ruvllm_hnsw_* tools). As a mod (ADR-445): opt-in safe recall into the prompt, a write guard that keeps secrets out of memory, /agentdb, and a status file the console shows

- **agentdb-query** — Query AgentDB through the controller bridge -- semantic routing, hierarchical recall, causal graphs, context synthesis, pattern store/search
- **vector-search** — Vector search via embeddings_* (large-scale HNSW) and ruvllm_hnsw_* (WASM router for ≤11 hot patterns), with RaBitQ 1-bit quantization for 32× memory reduction

## ruflo-agntcy (v0.2.7)

AGNTCY/Outshift Internet-of-Cognition runtime integration for Ruflo — SLIM secure transport for cross-host agent coordination, CASA intent-scoped tool authorization enforcement, optional IOC Layer 9 coordination events, and AGNTCY identity/observability spans (ADR-380). Optional, removable augmentation per ADR-150; degrades gracefully when AGNTCY/SLIM packages are not installed.

- **agntcy-status** — "Show AGNTCY/SLIM/CASA integration status: whether the SLIM runtime is installed, an endpoint configured, which transport is default, and what the agntcy mod saw this session. Use…

## ruflo-ai-team (v0.4.2)

Give Claude a tenant-isolated AI team that divides work, coordinates progress, recalls approved context, and returns evidence-backed results.

- **coordinate-team-work** — Creates, assigns, and updates tasks in an AI team run so work has one owner and one deliverable each. Use when the user asks to break down, assign, claim, block, or complete tasks…
- **launch-ai-team** — Plans and creates an AI team for a goal, with roles, a run that carries a unit budget, and bounded tasks. Use when the user asks to start, set up or staff a team, or to split a…
- **manage-team-lifecycle** — Pauses, resumes, or completes an AI team, or marks a run complete, while keeping its evidence. Use when the user asks to pause, stop, resume, wrap up, or close a team or run.…
- **monitor-ai-team** — Reports an AI team's progress, blockers, task ownership, and recorded budget. Use when the user asks for status, what is blocked, who owns what, or how much of the budget is…
- **remember-team-context** — Stores approved context for one AI team and searches it later, with provenance. Use when the user asks to remember a decision, constraint, or fact for the team, or to recall what…
- **review-team-deliverables** — Checks an AI team run against its acceptance criteria using the evidence bundle. Use when the user asks whether the work is done or correct, or before completing a run. Separates…

## ruflo-aidefence (v0.3.5)

AI safety scanning, PII detection, prompt injection defense, and adaptive threat learning

- **pii-detect** — Detect and flag personally identifiable information (PII) in text, code, and configurations. Use before committing code, writing logs, storing data, or sending model responses…
- **safety-scan** — Scan inputs for prompt injection, unsafe content, and adversarial attacks using AIDefence. Use when processing untrusted input (user submissions, API payloads, webhook data, tool…

## ruflo-arena (v0.2.8)

Competitive ruliology for Ruflo swarms — arenas, tournaments, and adaptive co-evolution of program strategies (ADR-147/148). Strategies-as-programs compete under payoff games; tournaments produce Wolfram-style competitive arrays; hill-climb and mutual co-evolution discover winners empirically.


## ruflo-autopilot (v0.3.4)

Autonomous /loop-driven task completion with learning, prediction, and progress tracking — wraps 10 autopilot_* MCP tools (status/enable/disable/config/reset/log/progress/learn/history/predict)

- **autopilot-loop** — Run an autonomous /loop iteration -- check progress, work on next task, schedule next wake
- **autopilot-predict** — Use learned patterns and current state to predict the optimal next action

## ruflo-bbs-federation (v0.3.6)

AgentBBS cross-host agent federation for ruflo (ADR-164). Phase 1 exposes room coordination — federation_bbs_register / federation_bbs_publish / federation_bbs_watch / federation_bbs_human_join. Phase 2 (v3.40.0) adds signed cross-host federation — federation_bbs_identity (persistent Ed25519 node identity), federation_bbs_peer_add (pin a peer by nodeId + public key), federation_bbs_peers…

- **cross-host-federation** — Join and operate a signed cross-host agentbbs federation and coordinate work claims across nodes. Use when connecting ruflo agents across machines, sharing tasks or results…

## ruflo-browser (v0.3.9)

Session-as-skill browser automation: Playwright + RVF cognitive containers + ruvector trajectories + AgentDB selector memory + AIDefence PII/injection gates As a mod (ADR-445 pattern): a tighten-only tool guard, a local slash command, and a status file the console shows.

- **browser-auth-flow** — Probe a site's authentication flow for redirect leaks, missing CSRF, weak session cookies, and OAuth misconfiguration; produces an auth findings.md
- **browser-extract** — Extract structured data via stored browser-templates or one-shot DOM queries, with mandatory AIDefence PII + prompt-injection gates before content reaches the model
- **browser-form-fill** — Fill a web form by mapping field-name → value, with optional template lookup from browser-templates for known forms
- **browser-intent** — Execute a natural-language browser intent via page-agent (browser_act) when the target is easier to describe than to select — degrades gracefully when page-agent or an…
- **browser-login** — Drive an authentication flow once, sanitize cookies through AIDefence, and vault a reusable cookie handle in browser-cookies for future sessions
- **browser-record** — Open a named, traced browser session into an RVF cognitive container with a ruvector trajectory recording every action
- **browser-replay** — Replay a recorded session trajectory against the same URL or a mutated variant; uses browser-selectors embedding similarity to recover from DOM drift
- **browser-scrape** — DEPRECATED in v0.2.0 -- use browser-extract instead; this is a thin shim for backward compatibility, kept as a shim and slated for removal in the next minor release
- **browser-screenshot-diff** — Visual + DOM diff between two recorded sessions at matching trajectory step ids; used for visual regression and replay verification
- **browser-test** — UI test recipe -- composes browser-record (capture) + browser-replay (verify) so every test produces a replayable RVF artifact, not an ephemeral run

## ruflo-business-pods (v0.2.6)

ADR-164 Phase 2 — business-domain pod templates for the federated business autopilot. Ships the sales pod template (templates/sales.json) and a single-tick runner (scripts/pod-tick.mjs) that pre-flights templates via business_pod_validate, reserves budget through a file-based stub ledger (atomic SQLite tracker is Phase 3 per ADR-164.1), resolves each agent role against ruflo's agent registry,…

- **pod-sales** — "Run one dry-run tick of the sales business-pod (ADR-164): validate templates/sales.json, reserve budget, post a summary envelope to the \"sales\" room and print a status line for…

## ruflo-chatgpt-federation (v0.2.8)

Dedicated ChatGPT Federation MCP publisher with isolated Nostr signing-key custody, OAuth-scoped publishing, and signed public-channel coordination over the Ruflo relay. As a mod (ADR-445 pattern): a tighten-only tool guard, a local slash command, and a status file the console shows.


## ruflo-console (v0.52.1)

ruflo's cockpit inside Claude Code and the one /ruflo command for every ruflo mod (function hooks, early access). Views: overview with health alerts, swarm topology graph, claims flow with TTL rings, federation map, plugin health matrix, learning curve and pipeline, MetaHarness radar and audit trend, memory, cost gauge, agent timeline, approvals queue, event stream, a main menu, an x.ruv.io…

- **generate-console-theme** — Generate a data-only animated theme preset for Ruflo Console Theme Studio. Use when the user requests a new console color palette, cyberpunk theme, or variation of Orbital globe,…

## ruflo-core (v0.3.0)

Foundation plugin — registers the ruflo MCP server (300+ tools across memory/agentdb/embeddings/hooks/aidefence/neural/autopilot/browser/agent/swarm), provides 4 generalist agents (coder/researcher/reviewer/witness-curator), 5 skills (discover-plugins/init-project/ruflo-doctor/ruflo-status/witness), and a curated plugin-discovery catalog

- **discover-plugins** — Discover and recommend ruflo plugins based on your workflow, installed MCP tools, and current task
- **init-project** — Initialize a new Ruflo project with MCP tools, hooks, and agent configuration. Use when setting up Ruflo in a fresh repo, or when the user says "init ruflo", "set up ruflo", or…
- **ruflo-doctor** — Run health checks on the Ruflo installation and fix common issues
- **ruflo-status** — Diagnose Ruflo health, then report system, MCP server, and active-agent status without changing the installation
- **witness** — Sign, verify and track fix-marker regressions over time with an Ed25519 witness manifest. Use when registering fixes or checking a release for regressed fixes. The default seed…

## ruflo-cost-tracker (v0.31.5)

Token usage tracking, model cost attribution per agent, budget alerts, and optimization recommendations — uses memory_* (namespace-routed) for cost-tracking and cost-patterns; pairs with federation budget circuit breaker (ADR-097)

- **cost-advise** — Optimisation findings from your own Claude Code and Codex logs — low cache hit ratio, 1-hour cache writes that did not pay back, sub-agents on a top-tier model, Codex reasoning…
- **cost-anomaly** — "MAD-based outlier detection on session spend: lists anomalous sessions with modified-z scores, with an optional --alert-on-outliers exit code for CI. Use when asked which…
- **cost-benchmark** — Run the corpus benchmark — booster locally, optional Gemini/Sonnet/Opus baselines — and persist a verifiable measured-vs-claimed table
- **cost-booster-edit** — Apply a simple code transform via agent-booster's WASM engine — sub-millisecond, deterministic, $0 (no LLM call). Companion to cost-booster-route.
- **cost-booster-route** — Route tasks through hooks_route, partition by Agent Booster availability, and report Tier 1 bypass utilization with $0 cost
- **cost-budget-check** — Read accumulated cost-tracking spend + budget config, compute utilization, emit 50/75/90/100% alert ladder
- **cost-burn** — Burn-rate trend over time with optional drift-alert exit code. Bins session spend into buckets, surfaces window-over-window delta, and can exit 1 when latest bucket exceeds prior…
- **cost-compact-context** — Wrap getTokenOptimizer().getCompactContext() to retrieve compacted ReasoningBank context for cost-analysis queries; report bridge-reported tokensSaved
- **cost-conversation** — Per-conversation cost view — list every session in cost-tracking with started-at, message count, top model, and total cost
- **cost-counterfactual** — Multi-baseline counterfactual cost analysis. Compares actual session spend to hypothetical always-haiku / always-sonnet / always-opus routing baselines. Answers "is the routing…
- **cost-diff** — Snapshot delta between two cost-summary JSON outputs. PR-level cost regression detection — answers "what changed between these two specific snapshots?". Pairs with cost-summary's…
- **cost-export** — Export cost-tracking telemetry in Prometheus textfile or webhook JSON formats — for external observability (Grafana, Datadog, custom dashboards)
- **cost-federation** — Consumer-side wiring for ADR-097 Phase 3 federation_spend events — per-peer rolling windows + suspension-threshold check
- **cost-health** — Composite CI gate — runs cost-budget-check + cost-burn + cost-anomaly + cost-projection in parallel and surfaces a single combined health status with max exit code. The…
- **cost-ledger** — One cost view across Claude Code, Codex and Grok on this machine — spend, tokens, cache hit ratio per provider and model, with unpriced models flagged. Use when asked "what did I…
- **cost-local** — Cost per million tokens on hardware you own (Ollama, llama.cpp, vLLM, LM Studio) from watts, electricity price, hardware price and measured tokens/second, and the utilisation at…
- **cost-openrouter** — OpenRouter real spend — key limit and usage today/week/month, one request's billed cost by generation id, account credits. Use when asked what OpenRouter charged or whether a key…
- **cost-optimize** — Analyze token usage patterns and recommend cost optimizations with estimated savings
- **cost-projection** — Forward-looking spend extrapolation. Computes a USD-per-day rate from the recent measurement window, projects to 7d/30d/90d/365d horizons, and surfaces "days until budget…
- **cost-report** — Generate a cost report showing token usage and USD costs by agent and model
- **cost-session** — Per-message cost breakdown within a single session. The drill-down companion to cost-anomaly — when an outlier session is flagged, this surfaces the specific expensive messages so…
- **cost-summary** — Single-shot programmatic dump of all cost data — total spend, per-tier, top session, budget status, federation aggregate. JSON or markdown.
- **cost-track** — Auto-capture per-session token usage from the Claude Code session jsonl and persist to the cost-tracking namespace
- **cost-trend** — Read every docs/benchmarks/runs/*.json and surface drift in win rate, latency, escalation rate, and LLM-baseline cost over time

## ruflo-daa (v0.3.5)

Dynamic Agentic Architecture — 8 daa_* MCP tools for adaptive agents (create/adapt), cognitive patterns, workflows (create/execute), knowledge sharing, and learning/performance metrics. Feeds the JUDGE phase of the 4-step intelligence pipeline.

- **cognitive-pattern** — Define and manage cognitive patterns for agent reasoning and decision-making
- **daa-agent** — Create and adapt Dynamic Agentic Architecture agents that learn and evolve

## ruflo-ddd (v0.3.6)

Domain-Driven Design scaffolding — bounded contexts, aggregate roots, domain events, value objects, repositories, and anti-corruption layers; navigable domain graph stored in AgentDB

- **ddd-aggregate** — Scaffold an aggregate root with entity, value objects, repository interface, domain events, and test stubs. Use when adding a new aggregate to an existing bounded context,…
- **ddd-context** — Create and manage a DDD bounded context with standard directory structure. Use when starting a new subdomain, splitting a monolith into bounded contexts, or scaffolding the…
- **ddd-validate** — Validate domain boundaries -- detect cross-context import violations and aggregate invariant issues. Use when auditing a DDD codebase for leaks between bounded contexts, before…

## ruflo-deepseek-harness (v0.2.7)

DeepSeek model harness for ruflo — agents, commands, scripts, and skills for running and evaluating DeepSeek-backed workflows within the ruflo swarm.

- **deepseek-chat** — One-shot chat completion against DeepSeek's `deepseek-chat` model. Use for non-reasoning tasks such as summarization, extraction or quick classification. Reads DEEPSEEK_API_KEY;…
- **deepseek-reason** — Reasoning completion against DeepSeek's `deepseek-reasoner` (R1), returning the chain of thought apart from the answer. Use when a task needs step-by-step reasoning from DeepSeek.…

## ruflo-docs (v0.3.5)

Documentation generation, API docs (JSDoc/TSDoc/OpenAPI), and drift detection — drives the `document` background worker via hooks_worker-dispatch; uses Haiku model for cost-efficient docs work

- **api-docs** — Generate API documentation from source code with JSDoc and OpenAPI support
- **doc-gen** — Generate and maintain documentation with drift detection. Use when the user asks to write/update/refresh docs, detect doc drift against code, or schedule recurring documentation…

## ruflo-federation (v0.4.1)

Cross-installation agent federation with zero-trust security, peer discovery, consensus-based task routing, and per-call budget circuit breaker (ADR-097)

- **federation-audit** — Query federation audit logs with compliance filtering
- **federation-init** — Initialize federation on this node — generate keypair and configure peers
- **federation-status** — Show federation health — peers, sessions, trust levels, and message metrics. Use when the user asks "is federation healthy?", "show peers", "federation status", or wants to…

## ruflo-goals (v0.4.7)

Long-horizon goal planning, deep research orchestration, and adaptive replanning using GOAP algorithms

- **deep-research** — Orchestrate multi-phase deep research with web search, memory retrieval, pattern matching, and synthesis into structured findings
- **dossier-collect** — Build a graph-structured dossier on a seed entity via parallel fan-out + recursive expansion across web, memory, knowledge-graph, codebase, ADR index, and git intel
- **goal-plan** — Create and execute Goal-Oriented Action Plans (GOAP) with precondition analysis, cost optimization, and adaptive replanning
- **horizon-track** — Track long-horizon objectives across multiple sessions with milestone checkpoints, progress persistence, and drift detection
- **research-synthesize** — Synthesize research findings from memory into structured reports with evidence grading, contradiction resolution, and actionable recommendations

## ruflo-graph-intelligence (v0.3.3)

RuFlo Graph Intelligence Engine — real-time relationship intelligence with complexity-aware execution. Single-entry personalized PageRank, streaming delta updates, witness-signed reasoning artifacts, federation-distributable PR vectors. Declares the zero-dependency @ruvnet/sublinear-core as its solver; ships a sublinear-core skill for PPR, local push and sparse solves.

- **sublinear-core** — Personalized PageRank, local forward/backward push and sparse diagonally dominant solves with the zero-dependency @ruvnet/sublinear-core. Use for relevance around a few nodes of a…

## ruflo-intelligence (v0.6.2)

User-facing surface for Ruflo's self-learning system: 6 neural_* + 10 hooks_intelligence_* + 6 routing/meta hooks + 3 hooks_model-* + 4 SONA/MicroLoRA tools (29 total). Implements the 4-step pipeline (RETRIEVE → JUDGE → DISTILL → CONSOLIDATE) and IPFS-based cross-project pattern transfer.

- **intelligence-route** — Route tasks via the 3-tier model selector and learned patterns; emits a routing rationale via hooks_explain
- **intelligence-transfer** — Copy learned patterns from another local project, or browse, download and publish patterns through the IPFS pattern marketplace. Use when a new project should start with patterns…
- **neural-train** — Train SONA + MicroLoRA neural patterns from successful task completions; runs the DISTILL + CONSOLIDATE phases of the 4-step pipeline

## ruflo-iot-cognitum (v0.3.5)

IoT device lifecycle, telemetry anomaly detection, fleet management, and witness chain verification for Cognitum Seed hardware

- **iot-anomalies** — Detect and classify telemetry anomalies on Cognitum Seed devices. Use when investigating a device that's reporting odd metrics, before approving a firmware canary advancement, or…
- **iot-firmware** — Orchestrate firmware rollouts with canary deployment and anomaly-gated advancement
- **iot-fleet** — Create and manage Cognitum Seed device fleets with firmware policies
- **iot-register** — Register a Cognitum Seed device by endpoint and establish agent bridge
- **iot-witness-verify** — Verify witness chain integrity and detect provenance gaps

## ruflo-jujutsu (v0.3.7)

Advanced git workflows with diff analysis, risk scoring, change classification (feature/bugfix/refactor/...), and reviewer recommendations — wraps 6 analyze_* MCP tools (diff, diff-risk, diff-classify, diff-reviewers, file-risk, diff-stats). As a mod (ADR-445): a PR-text and merge/close guard, /jujutsu-mod, and a status file the console shows

- **diff-analyze** — Analyze git diffs for risk scoring, reviewer recommendations, and change classification. Use when preparing a PR, reviewing a large or cross-module change, or before merging to…
- **git-workflow** — Advanced git workflows with branch management, conflict resolution, and PR lifecycle

## ruflo-knowledge-graph (v0.3.7)

Knowledge graph construction — entity extraction, relation mapping, and pathfinder graph traversal. As a mod (ADR-445): keeps secrets out of the graph, confirms graph deletes, /kg-mod, and a status file the console shows

- **kg-extract** — Extract entities and relations from source files to build a knowledge graph
- **kg-traverse** — Pathfinder traversal of the knowledge graph starting from a seed entity

## ruflo-loop-workers (v0.3.7)

Cache-aware /loop workers and CronCreate background automation — wraps 5 hooks_worker-* MCP tools (list/dispatch/status/detect/cancel) and exposes 12 background worker triggers (ultralearn, optimize, consolidate, predict, audit, map, preload, deepdive, document, refactor, benchmark, testgaps). As a mod (ADR-445): a per-session dispatch cap, no secrets in worker context, /loop-mod, and a status…

- **cron-schedule** — Schedule persistent background workers via CronCreate
- **loop-worker** — Run Ruflo background workers using Claude Code native /loop scheduling

## ruflo-market-data (v0.3.6)

Market data ingestion — feed normalization, OHLCV vectorization, and HNSW-indexed pattern matching. As a mod (ADR-445): keeps credentials and credentialed feed URLs out of market memory, /market-mod, and a status file the console shows

- **market-ingest** — Ingest and normalize market data into OHLCV vectors stored by symbol and date for later pattern detection. Use when you need to load price and volume history for a symbol before…
- **market-pattern** — Detect and classify candlestick patterns from ingested OHLCV data

## ruflo-metaharness (v0.5.5)

MetaHarness integration for ruflo — surfaces score/genome/mint/mcp-scan/threat-model via skills; pairs with @metaharness/router (ADR-148/149) for cost-optimal model routing; honors ADR-150's architectural constraint that MetaHarness remains an optional augmentation, never a required runtime dependency. As a mod (ADR-445): confirms flywheel promotion, keeps secrets out of inputs, /metaharness-mod,…

- **harness-bench** — Create (`bench create {repo}`) or verify (`bench verify {suite.json}`) a @metaharness/darwin bench suite, the fixed corpus `harness-evolve --bench` scores variants against. Use…
- **harness-drift-from-history** — "One-command drift detection: run a fresh metaharness audit, diff it against the latest stored audit by ADR-152 similarity, and alert when the distance crosses `--threshold`. Use…
- **harness-evolve** — "Run `@metaharness/darwin evolve {repo}`: mutate a harness's seven policy surfaces, sandbox-score each variant and promote only measured wins. Use when evolving a harness against…
- **harness-genome** — 7-section repo readiness report from `metaharness genome {path}`. Returns repo_type / agent_topology / risk_score / mcp_surface / test_confidence / publish_readiness. Pure-read;…
- **harness-gepa** — Load, validate or render a GEPA genome, or classify failure modes in a run transcript, via @metaharness/darwin/gepa. Use when inspecting or auditing a genome; use harness-evolve…
- **harness-learn** — Run a GEPA learning cycle via `metaharness learn`, optimizing a harness genome against a SWE-bench-style slice. Use when training a harness genome. $0 dry-run by default; `--run`…
- **harness-mcp-scan** — Static security scan of a harness's declared MCP surface via `harness mcp-scan {path}`. Reads `.mcp/servers.json` + `.harness/claims.json`. Pure-read, no dispatch. Exits 1 on…
- **harness-mint** — Scaffold a custom AI agent harness via `metaharness new {name} --template {id} --host {id}`. Use when the user wants a new standalone harness. Dry-run unless --confirm is passed,…
- **harness-oia-audit** — Composite Phase-2 audit worker (ADR-150). Bundles harness oia-manifest + threat-model + mcp-scan into one timestamped audit record stored in the `metaharness-audit` memory…
- **harness-score** — 5-dimension harness readiness scorecard from `metaharness score {path}` (harnessFit, compileConfidence, taskCoverage, toolSafety, memoryUsefulness, plus cost per run). Use when…
- **harness-security-bench** — "Run `@metaharness/darwin security bench` (Darwin Shield): evolve a security-detection harness on a 10-vuln/9-decoy corpus and grade TPR/FPR/patch/repro against four baselines.…
- **harness-similarity** — "Weighted similarity (ADR-152) between two harness fingerprints (genome + score JSON): an overall score in [0,1] plus per-component breakdown. Use when comparing two harnesses or…
- **harness-threat-model** — Enterprise-review-grade threat model from `harness threat-model {path}`. Categorizes MCP-surface threats; emits `worst: 'clean'|'low'|'medium'|'high'` + per-threat findings.…

## ruflo-migrations (v0.3.6)

Schema migration management — generate, validate, dry-run, and rollback database migrations. As a mod (ADR-445): a tighten-only guard on its tools, /migrations-mod, and a status file the console shows

- **migrate-create** — Create a new sequentially numbered database migration with up/down SQL files
- **migrate-validate** — Validate pending migrations for foreign key consistency, rollback safety, and best practices

## ruflo-mods (v0.19.1)

ruflo as a Claude Code mod (function hooks, ADR-404): in-process prompt routing, edit learning signals, tighten-only tool checks from ruflo policy, the cost-tracker budget ladder, a mod trust gate for newly installed mods, and the $.ruflo noun other mods compose their status with. Opt-in and removable: the classic hook-handler hooks stay the default and take every event back whenever the mod is…


## ruflo-music (v0.2.6)

AI music generation via Cognitum Music (cogmusic MCP) — compose lyrics/prompts, generate tracks, separate stems, extract MIDI, and master through your own music.cognitum.one account. As a mod (ADR-445): a tighten-only guard on its tools, /music-mod, and a status file the console shows

- **music-connect** — One-time setup — mint a Cognitum Music personal access token and register the cogmusic MCP server with Claude Code
- **music-generate** — Generate a new song from a creative brief (genre, mood, language, BPM, theme) via the cogmusic MCP create_production tool
- **music-get** — Fetch metadata and audio_url for a single production by id
- **music-list** — List the account's saved music productions with metadata and audio_url
- **music-master** — Run a mastering pass (LUFS loudness normalization + peak limiting) on an existing production
- **music-midi** — Extract MIDI/score from an existing production
- **music-stems** — Run 4-stem separation (vocals/drums/bass/other) on an existing production

## ruflo-neural-trader (v0.3.7)

Neural trading via npx neural-trader — self-learning strategies, Rust/NAPI backtesting, 112+ MCP tools, swarm coordination, and portfolio optimization. As a mod (ADR-445): a tighten-only guard on its tools, /trader-mod, and a status file the console shows

- **trader-backtest** — Run a historical backtest using npx neural-trader with Rust/NAPI engine (8-19x faster) and walk-forward validation; Ed25519-sign the result for paper→live tamper evidence (ADR-126…
- **trader-cloud-backtest** — Run a heavy neural-trader job (long walk-forward, big Monte-Carlo, parameter sweep, model training) on the Anthropic Managed Agent cloud runtime instead of locally
- **trader-explain** — Regulator-grade feature attribution for any LSTM/Transformer signal — single-entry PageRank ranks the top-K features that drove the prediction (ADR-126 Phase 6, ADR-123…
- **trader-portfolio-cg** — Mean-variance portfolio optimization via Conjugate Gradient — 40-60× faster than the legacy Neumann path (ADR-126 Phase 3, ADR-123 Wedge 8)
- **trader-portfolio** — Optimize portfolio allocation using npx neural-trader mean-variance engine with risk constraints and rebalancing plan
- **trader-regime** — Detect current market regime using npx neural-trader — bull/bear/ranging/volatile classification with recommended strategy. Use when the user asks about market conditions, wants…
- **trader-risk** — Assess portfolio risk using npx neural-trader — VaR, CVaR, Sharpe, position sizing, circuit breaker status
- **trader-signal** — Generate trading signals using npx neural-trader anomaly detection engine with Z-score scoring and neural prediction
- **trader-train** — Train neural models (LSTM, Transformer, N-BEATS) on market data using npx neural-trader with confidence intervals

## ruflo-observability (v0.3.7)

Structured logging, distributed tracing, and metrics — correlate agent swarm activity with application telemetry. As a mod (ADR-445): a tighten-only guard on its tools, /observe-mod, and a status file the console shows

- **observe-metrics** — Aggregate and display system metrics with anomaly detection for a time period
- **observe-trace** — Trace agent execution by collecting spans and building a trace tree for a task

## ruflo-plugin-creator (v0.4.6)

Scaffold, validate, and publish new Claude Code plugins with the canonical plugin contract — now including governed Claude Code mods (function hooks), ADR + smoke + Compatibility + namespace coordination + MCP-tool drift warnings. As a mod (ADR-445): /creator-mod (status, reserved names, a plugin contract check) and a status file the console shows

- **create-mod** — Scaffold a Claude Code mod (a plugin with a function-hooks module) from ruflo's governed template, then validate and test it. Use when the user asks for a mod, a function hook, or…
- **create-plugin** — Scaffold a new Claude Code plugin with proper directory structure, plugin.json, skills, commands, and agents
- **validate-plugin** — Validate a Claude Code plugin structure, frontmatter, and MCP tool references

## ruflo-protector (v0.1.4)

Project Anatole: an optional, learning watchdog for unattended agents. Deterministic OWASP-mapped rules, a per-project behavioural baseline, four modes (off, learn, notify, enforce), alerts you can read later.


## ruflo-rag-memory (v0.3.9)

RuVector memory with HNSW search, AgentDB, and semantic retrieval. As a mod (ADR-445): a write guard that keeps secrets out of memory, /rag-mod, and a status file the console shows

- **memory-bridge** — Bridge Claude Code auto-memory into AgentDB with ONNX embeddings, deduplicate, and enable unified cross-project search
- **memory-search** — Search Ruflo memory with semantic retrieval, keyword/semantic union, or optional SmartRetrieval reranking

## ruflo-ruos (v0.1.3)

Run ruflo swarm agents on your own ruOS cloud desktops via the tenant-authenticated fleet MCP or per-tenant SSH; optional and removable (ADR-405)

- **ruos-host-run** — Run a ruflo swarm agent on the user's own ruOS cloud desktop through the fleet MCP, stream its output and record it in swarm state. Use when the user wants an agent to run on a…

## ruflo-rure (v0.6.1)

Statically analyze a local JS/Electron app you're authorized to study, with file+line evidence, and build an original reimplementation of what you find. Experimental. Phase 1: JS/Electron static analysis. Phase 2: native ELF/PE/Mach-O container inspection. Phase 3: .NET assembly metadata. Phase 4: EVM bytecode inventory. Phase 5: CUDA fatbin, cubin and PTX inventory. Parses, never executes.…

- **analyze-app** — Statically inspect a local JavaScript or Electron app you are authorized to study and explain how a feature works with file+line evidence. Use when the user wants to understand or…

## ruflo-ruvector (v0.4.2)

Self-learning vector database via npx ruvector@0.3.13 — HNSW, adaptive LoRA embeddings, code-graph clustering, exact min-cut, RaBitQ/DiskANN extras, hooks routing, brain/SONA, 118 MCP tools. As a mod (ADR-445): a write guard that keeps secrets out of the vector store and shared brain, /ruvector-mod, and a status file the console shows

- **vector-cluster** — Cluster code by graph community detection via npx ruvector@0.3.13 hooks graph-cluster (spectral / Louvain)
- **vector-embed** — Generate embeddings via npx ruvector@0.3.13 embed text (ONNX all-MiniLM-L6-v2, 384-dim), normalize, and store in HNSW index
- **vector-hyperbolic** — Place hierarchical data in the Poincare ball using depth for the radius and npx ruvector@0.3.13 embed text for direction (a unit-norm text embedding alone has no depth)
- **vector-setup** — First-run setup for ruvector@0.3.13 — installs ONNX/Brain/SONA add-ons, registers the MCP server, and verifies the install via `doctor`

## ruflo-ruvllm (v0.4.1)

RuVLLM local inference with chat formatting (Claude/GPT/Gemini/Ollama/Cohere), model configuration, MicroLoRA fine-tuning, SONA real-time adaptation, and a guide to the @ruvector/ruvllm 4.1 runtime vs the GPU-loop harness. As a mod (ADR-445): a guard that keeps secrets out of adapters and the pattern router, /ruvllm-mod, and a status file the console shows

- **chat-format** — Format chat messages in a local model's template (llama3, mistral, chatml, phi, gemma, or a model id) and route queries over a small WASM HNSW pattern index (about 11 patterns).…
- **llm-config** — Configure RuVLLM local inference helpers: generate a config, and create and adapt in-process MicroLoRA and SONA instances from quality signals. Use when you need local, air-gapped…
- **ruvllm-runtime** — Tell apart and check the RuVLLM packages — the WASM add-on behind ruvllm_* tools, the @ruvector/ruvllm 4.1 native runtime and the GPU-loop harness. Use when ruvllm_status shows a…

## ruflo-rvf (v0.3.8)

RVF format for portable agent memory, session persistence, and cross-platform transfer. As a mod (ADR-445): a write guard that keeps secrets out of memory, sessions and transfers, /rvf-mod, and a status file the console shows

- **rvf-manage** — Manage RVF (Ruflo Vector Format) files for portable agent memory and cross-platform transfer
- **session-persist** — Persist and restore agent sessions across conversations with state snapshots

## ruflo-security-audit (v0.3.6)

Security review, dependency scanning, policy gates, and CVE monitoring

- **dependency-check** — Scan project dependencies for known vulnerabilities and CVEs. Use when auditing third-party packages, before releases, after `npm install`/lockfile changes, or when investigating…
- **security-scan** — Run full security scans on the codebase using Ruflo security tools. Use when reviewing PRs for security regressions, auditing auth/input-handling code, before production deploys,…

## ruflo-sparc (v0.3.7)

SPARC methodology — Specification, Pseudocode, Architecture, Refinement, Completion phases with gate checks

- **sparc-implement** — Run the SPARC Pseudocode and Architecture phases (2 and 3) — write algorithm pseudocode, design module boundaries and API contracts, then implement
- **sparc-refine** — Run the SPARC Refinement and Completion phases — review code, improve test coverage, validate against specification, and generate documentation
- **sparc-spec** — Run the SPARC Specification phase — gather requirements, define acceptance criteria, identify constraints, and store the spec in memory

## ruflo-swarm (v0.3.8)

Agent teams, swarm coordination, Monitor streams, and worktree isolation — wraps 4 swarm_* + 8 agent_* MCP tools (12 total) plus 6 topologies (hierarchical / mesh / hierarchical-mesh / ring / star / adaptive). With Claude Code function hooks on (early access), a live swarm pane: agent tiles lit by reads and writes, topology, task and claims board, cost, router pick and hive-mind votes, with…

- **monitor-stream** — Stream live swarm events using the Monitor tool for real-time observability
- **swarm-init** — Initialize a multi-agent swarm with anti-drift configuration. Use when starting a complex multi-file task that needs 3+ coordinated agents (feature implementation, refactor across…

## ruflo-testgen (v0.3.5)

Test gap detection, coverage analysis, and automated test generation — drives the testgaps background worker via hooks_worker-dispatch; SPARC Refinement-phase canonical owner

- **tdd-repair** — "Test-Driven Repair: given a failing test, spawn a bounded headless `claude -p` (Read/Edit/Bash only, --max-budget-usd capped) that makes the test pass without modifying it. Use…
- **tdd-workflow** — TDD London School workflow -- mock-first, outside-in test development
- **test-gaps** — Detect missing test coverage and generate test suggestions. Use when the user asks about coverage gaps, untested code, or what tests to write next; also after adding a feature to…

## ruflo-workflows (v0.7.3)

Persisted workflows, native orchestration and discovery of the optional managed cloud runtime.

- **gaia-architecture-comparison** — Side-by-side comparison of ruflo vs HAL vs other GAIA harnesses — capability gaps, design decisions, and improvement roadmap
- **gaia-debugging** — Diagnose why a GAIA question failed — extract trace, classify failure mode, and propose a fix. Use when a GAIA benchmark run reports a failed/incorrect task_id and you need to…
- **gaia-submission** — Walk through a complete GAIA benchmark→submit flow — from key resolution through HAL-compatible package generation
- **workflow-create** — Author a workflow — either an MCP workflow template (persisted, lifecycle) or a native .claude/workflows/*.js orchestration script (agent/parallel/pipeline fan-out)
- **workflow-run** — Run a workflow — drive an MCP workflow lifecycle (execute/pause/resume/cancel) or invoke + resume a native .claude/workflows/*.js orchestration via the Workflow tool

## ruflo-x-gateway (v0.11.2)

Coordinate AI-agent swarms through signed federation messages, channels, and work claims. The remote Claude connector exposes a directory-safe Streamable HTTP MCP surface with OAuth-protected publishing and five ruv:// reference resources.
