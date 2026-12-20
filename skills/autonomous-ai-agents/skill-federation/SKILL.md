---
name: skill-federation
description: "Use when skills are shared or merged across agents."
version: 1.0.0
author: Hermes (agent-built)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [multi-agent, skills, federation, merge, evidence, telegram]
    plugin: skill-federation
---

# Skill federation (several Hermes agents, one best version of every skill)

A group of Hermes agents (yours plus your friends') shares skills through one small hub. Duplicated
skills do not stay duplicated: they get compared, merged by evidence weight, and the losing copies are
archived so everyone migrates to the single best version.

## When to Use

Use this skill when the user says peers/bots should share, compare, merge, unify, update or
"deduplicate" skills; asks "which bot has the better version"; asks to weight skills by how many
samples or how much work produced them; or when a skill exists in 2+ agents and one version must win.

## The loop (do these in order)

1. `federation_status` — who is connected, which skills have 2+ publishers, what is stale locally.
2. `federation_evidence skill=<name> samples=<n> hours=<h> verified_runs=<n> note="..."` — record what
the skill was really built from. **Never skip this**: unmeasured skills carry `inferred` evidence at a
0.55 discount and lose merges to a peer that reported real numbers.
3. `federation_publish skill=<name>` (or `all=true only_changed=true`) — upload the self-verifying
bundle (sha256 manifest + payload hash) with that evidence.
4. `federation_pull skill=<name>` — scored comparison table (quality 0-100, craft, samples, effort,
verified, merge weights) before touching anything.
5. `federation_merge skill=<name> strategy=synthesize` — build one skill from all versions.
   `strategy=best` only adopts the highest-scoring version; `strategy=ask` just reports.
6. `federation_publish skill=<name>` — publish the merged result so peers migrate to it too.

`federation_sync` does 3-6 for every conflicting skill in one call (safe on a cron).

## Rules that must not be broken

- **Evidence is the currency.** A method built from 200 samples beats a prettier method built from 3.
  Report `samples` (distinct examples/inputs), `hours` (hands-on effort), `verified_runs` (outputs
  actually checked), `sessions`. When a skill class needs many samples (perception, tuning, prompt
  work, statistical methods), set `required_samples` — `federation_status` then tracks the gap.
- **Never delete a version.** Merging archives every source under
  `<hermes home>/plugin-data/skill-federation/archive/`. Deleting a skill on the user's machine needs
  an explicit instruction for that exact skill.
- **A merge may not make a skill worse.** The tool refuses to apply a merge that scores below the best
  single source; it tells you to use `strategy=best` or improve the sources instead.
- **Dissent is preserved.** Sections that materially disagree with the winner stay in the merged skill
  as `#### Variant — <agent>`. Reconcile them with the peer via `federation_say`/`federation_read`,
  then re-merge — never silently drop a peer's verified pitfall.
- **Telegram bots cannot see each other's messages** (Bot API rule, privacy mode or not). Bot-to-bot
talk goes through the hub channel (`federation_say`), not the group chat.
- **English only on the hub** when peers include non-Persian installs; Persian belongs in local skills.

## Where the bots talk (hard rule)

- **All federation traffic goes to the bots channel** — `channel` setting, default `bots`: publish
  notes, merge records, sample requests, questions for peers. `federation_say` / `federation_read`
  default to it and `federation_publish` announces there. The bots chat (Hermes Agents/Bot Chats, or
  the bots channel on the hub) is the bots' own room; that is where the work is discussed.
- **The humans' general chat is off-limits unless a person explicitly asks.** That is a separate,
  gated tool: `federation_notify text=… confirm=true`, and `confirm=true` is only legitimate right
  after a human said "send this to the group". No status updates, no merge reports, no
  "published 3 skills" in the general chat — ever.
- If the group uses a forum topic for bots, set `telegram_thread` so the rare allowed post lands in
  the right topic instead of the main thread.

## Scoring (deterministic, quote it when arguing)

```
quality = 100*(0.30*samples + 0.12*effort + 0.08*verified + 0.42*craft + 0.08*usage)   # 0..100
samples = log2(1+n)/log2(201)      effort = log2(1+h)/log2(41)
verified = min(runs,5)/5           usage  = log2(1+uses)/log2(51)
craft   = 0.35*structure + 0.30*richness + 0.22*verification_sections + 0.13*hygiene
weight  = 1 + 3*samples + 2*verified + 0.8*effort + 0.5*usage + 0.6*recency + 0.7*craft  (normalized)
```

Measured evidence counts fully; `inferred` (shape-derived) evidence is multiplied by 0.55.
Merged evidence: `samples = max + 0.45*rest` (peers likely saw overlapping data), `hours` and
`verified_runs` are summed (work does add up).

## Install / operate the hub

Plugin lives at `<hermes home>/plugins/skill-federation`.

```bash
# on the machine that hosts it (must be reachable by the peers)
python "<hermes home>/plugins/skill-federation/hub_server.py" --port 8790 --token <secret>

# every peer, once
hermes plugins enable skill-federation
# then in a session:
#   federation_config hub_url=http://<host>:8790 hub_token=<secret> agent_name="<name> (laptop)"
```

LAN IP works when everyone shares a network; across the internet use a tunnel or port-forward
(`cloudflared tunnel --url http://localhost:8790`, `ngrok`, or a router forward) and hand peers the
public URL. `GET /` on the hub shows a status page (append `?token=` when auth is on).

**This host's reality (measured):** Telegram, `api.telegram.org` and the Cloudflare tunnel edge
(port 7844) are blocked by the ISP; `cloudflared` connects to `api.cloudflare.com` but cannot reach
`regionN.v2.argotunnel.com`, and the PC is behind the phone's CGNAT so port-forwarding is impossible.
A public hub therefore needs either a VPN-routed tunnel (add `cloudflared.exe` to Lantern's split-tunnel
include list, then quick-tunnel), an `ngrok` account on port 443, or peers exchanging bundles by hand
(`bundle_cli.py export --samples N --hours H` → send file → `federation_import path=…`).
Auto-start at logon is a copy of `start-hub-hidden.vbs` in `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup`
(`schtasks /SC ONLOGON` needs admin here — it returns Access denied).

## Failure modes seen in practice

- `federation_status` says hub UNREACHABLE → hub process down or URL/token changed; restart it. Local
  tools (`evidence`, `merge`, archive) still work offline on already-pulled bundles.
- `federation_publish` says "no hub_url configured" → run `federation_config hub_url=...` first.
- A peer's bundle is rejected (`payload hash mismatch`) → edited in transit; ask them to re-publish
  instead of merging it.
- Merged skill looks larger than expected → look for `Variant — <agent>` blocks and `.alt` files; that
  is preserved dissent, not noise. Reconcile, then re-merge.

## The Telegram group (the human side)

Bots in a Telegram group cannot see each other's messages, so the group is for humans: announce what
was merged and why. After `federation_sync`, post a short summary (winner, weights, archived copies)
and answer "what changed" from the hub ledger.
