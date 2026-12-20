# Durable & Background Systems

Four systems run alongside the main conversation loop. Quick reference
here; full developer notes live in `AGENTS.md`, user-facing docs under
`website/docs/user-guide/features/`.

### Delegation (`delegate_task`)

Spawn a subagent with an isolated context + terminal session.

- **Single:** `delegate_task(goal, context)`.
- **Batch:** `delegate_task(tasks=[{goal, ...}, ...])` runs children in
  parallel, capped by `delegation.max_concurrent_children` (default 3).
- **Background:** `delegate_task(background=true)` returns a handle
  immediately and keeps the parent loop going; the child's result
  re-enters the conversation as a new turn when it finishes.
- **Roles:** `leaf` (default; cannot re-delegate) vs `orchestrator`
  (can spawn its own workers, bounded by `delegation.max_spawn_depth`).
- **Not durable.** A backgrounded child is still process-local — if the
  parent process exits, the child is lost. For work that must outlive
  the process, use `cronjob` or
  `terminal(background=True, notify_on_complete=True)`.

Config: `delegation.*` in `config.yaml`.

**Supervising children from a messaging chat (Telegram/Discord/…).** On a gateway
session `delegate_task` runs in background mode by default: dispatch returns
`subagent_ids` + live transcripts, and each child's result re-enters the chat as
its own message when it finishes. That message is an *unattended turn*
(`turn_origin=delegation_result`), so approvals raised there resolve from
`approvals.unattended_mode` (default deny) — ask the user to re-run something from
a normal turn if it was refused.
- Live control: `delegate_task(action='list')`, `action='steer'` +
  `subagent_id` + `message`, `action='stop'` + `subagent_id`,
  `action='continue'` for a finished child.
- Approvals inside a *running* child go through the dispatcher's lease
  (`approval/notify_lease.py`), so the exec-approval card lands in the chat that
  dispatched it and stays answerable after the parent turn ends; no transport
  left ⇒ fail-closed denial (`notify_failed`), never a silent hang.
- Telegram renders the approval as an inline keyboard
  (`once` / `session` / `always` / `deny`, `plugins/platforms/telegram/adapter.py::_send_exec_approval_prompt`);
  text `/approve` / `/deny` works too. `approvals.timeout` (default 300s) bounds
  the wait — silence means the command does NOT run.

### Cron (scheduled jobs)

Durable scheduler — `cron/jobs.py` + `cron/scheduler.py`. Drive it via
the `cronjob` tool, the `hermes cron` CLI (`list`, `add`, `edit`,
`pause`, `resume`, `run`, `remove`), or the `/cron` slash command.

- **Schedules:** duration (`"30m"`, `"2h"`), "every" phrase
  (`"every monday 9am"`), 5-field cron (`"0 9 * * *"`), or ISO timestamp.
- **Per-job knobs:** `skills`, `model`/`provider` override, `script`
  (pre-run data collection; `no_agent=True` makes the script the whole
  job), `context_from` (chain job A's output into job B), `workdir`
  (run in a specific dir with its `AGENTS.md` / `CLAUDE.md` loaded),
  multi-platform delivery.
- **Invariants:** 3-minute hard interrupt per run, `.tick.lock` file
  prevents duplicate ticks across processes, cron sessions pass
  `skip_memory=True` by default, and cron deliveries are framed with a
  header/footer instead of being mirrored into the target gateway
  session (keeps role alternation intact).

**Diagnosing a job that fails every run** (repeated failure notices, same job id):

1. `hermes cron list` — read the last run's status and the failure count; several
   consecutive failures on one job mean a systemic cause, not a flaky run.
2. `hermes cron runs <job_id>` — the durable attempt log. Repeated
   `RuntimeError: [Errno 11001] getaddrinfo failed` / timeout / 403 lines from the
   provider mean the network or the account, not the job's prompt.
3. `hermes cron doctor` — reports the latest underlying provider error in plain
   words (e.g. a 404 "requires available credits" or an exhausted balance). Trust
   it over the alert text, which lags several runs behind.
4. `hermes -z "Reply with exactly: PONG"` — tests the CURRENT default model. If
   this also fails with a billing/credit error, every job and chat will fail
   until credit is restored or `model.default` moves to a model the key can
   serve; editing the job is pointless.
5. `hermes cron edit <job_id> --unpin` when the job is pinned to its own
   provider/model: a pinned job never falls back to `fallback_providers`, so it
   keeps failing on a provider the main model already left behind.
6. `hermes cron run <job_id>` to retry immediately, then `hermes cron pause
   <job_id>` if it still fails: a paused job stops the hourly noise and keeps
   its config for `resume` once the provider works again.

Do not "fix" the job's prompt when the error is a provider/credit/dial error.
`hermes cron edit` has no `--show` flag; `hermes cron list` is how you inspect
an existing job's config.

User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/cron

### Curator (skill lifecycle)

Background maintenance for agent-created skills. Tracks usage, marks
idle skills stale, archives stale ones, keeps a pre-run tar.gz backup
so nothing is lost.

- **CLI:** `hermes curator <verb>` — `status`, `usage`, `run`, `pause`,
  `resume`, `pin`, `unpin`, `archive`, `restore`, `list-archived`, `prune`,
  `backup`, `rollback`.
- **Slash:** `/curator <subcommand>` mirrors the CLI.
- **Scope:** only touches skills with `created_by: "agent"` provenance.
  Bundled + hub-installed skills are off-limits. **Never deletes** —
  max destructive action is archive. Pinned skills are exempt from
  every auto-transition and every LLM review pass.
- **Cost:** the deterministic inactivity/prune sweep runs for free. The
  aux-model "consolidate overlapping skills into umbrellas" pass is
  **off by default** — opt in with `curator.consolidate: true` or
  `hermes curator run --consolidate`. Routine background curation costs
  zero tokens.
- **Telemetry:** sidecar at `~/.hermes/skills/.usage.json` holds
  per-skill `use_count`, `view_count`, `patch_count`,
  `last_activity_at`, `state`, `pinned`.

Config: `curator.*` (`enabled`, `interval_hours`, `min_idle_hours`,
`stale_after_days`, `archive_after_days`, `backup.*`).
User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/curator

### Kanban (multi-agent work queue)

Durable SQLite board for multi-profile / multi-worker collaboration.
Users drive it via `hermes kanban <verb>`; dispatcher-spawned workers
see a focused `kanban_*` toolset gated by `HERMES_KANBAN_TASK`, and
orchestrator profiles can opt into the broader `kanban` toolset. Normal
sessions still have zero `kanban_*` schema footprint unless configured.

- **CLI verbs (common):** `init`, `create`, `list` (alias `ls`),
  `show`, `assign`, `link`, `unlink`, `comment`, `complete`, `block`,
  `unblock`, `archive`, `tail`. Less common: `watch`, `stats`, `runs`,
  `log`, `dispatch`, `daemon`, `gc`.
- **Worker/orchestrator toolset:** `kanban_show`, `kanban_complete`,
  `kanban_block`, `kanban_heartbeat`, `kanban_comment`, `kanban_create`,
  `kanban_link`; profiles that explicitly enable the `kanban` toolset
  outside a dispatcher-spawned task also get `kanban_list` and
  `kanban_unblock` for board routing.
- **Dispatcher** runs inside the gateway by default
  (`kanban.dispatch_in_gateway: true`) — reclaims stale claims,
  promotes ready tasks, atomically claims, spawns assigned profiles.
  Auto-blocks a task after `failure_limit` consecutive spawn failures
  (default 2; configurable via `kanban.failure_limit` or per-task
  `max_retries`).
- **Isolation:** board is the hard boundary (workers get
  `HERMES_KANBAN_BOARD` pinned in env); tenant is a soft namespace
  within a board for workspace-path + memory-key isolation.

Project-linked tasks (worktree + branch by default under a Project's primary folder, when it has one):
`references/projects-and-folders.md`.
User docs: https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban
