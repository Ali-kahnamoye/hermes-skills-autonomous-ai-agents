# Hermes Skills — autonomous-ai-agents

**11 skills · 2.3 MB** — every skill from the `autonomous-ai-agents` category of a Hermes Agent profile's skills directory, published as a standalone repository.

Part of the [**hermes-skills**](https://github.com/Ali-kahnamoye/hermes-skills) archive, which holds all categories in one place.

> Skills for spawning and orchestrating autonomous AI coding agents and multi-agent workflows — running independent agent processes, delegating tasks, and coordinating parallel workstreams.

Each folder is a complete skill: the `SKILL.md` the agent reads, plus whatever that skill needs at
runtime — reference files, scripts, templates and assets. Nothing is summarised or trimmed.

## Install

```bash
# Linux / macOS / Git Bash
./install.sh                 # every skill in this repository
./install.sh archify         # just one
```

```powershell
# Windows / PowerShell
pwsh -File ./install.ps1
pwsh -File ./install.ps1 -Name archify,remotion
```

Skills are copied to `<skills-dir>/autonomous-ai-agents/<skill>/` under the Hermes skills directory —
`%LOCALAPPDATA%\hermes\skills` on Windows, `~/.hermes/skills` elsewhere. Set `HERMES_SKILLS` to
point at a different directory. Restart Hermes (or start a new session) to pick them up.

## Layout

```
skills/autonomous-ai-agents/<skill-name>/
├── SKILL.md        # frontmatter (name / description / tags) + the instructions
├── references/     # long-form references the SKILL.md points to
├── scripts/        # executables the skill runs
├── templates/      # ready-made templates
└── assets/         # images, fonts, sample data
```

## Skills

| Skill | What it covers | Size |
|---|---|---:|
| [`antigravity`](skills/autonomous-ai-agents/antigravity/) | Drive Google Antigravity agents and produce video with it. | 44 KB |
| [`best-self-agent-clone`](skills/autonomous-ai-agents/best-self-agent-clone/) | Use only when user names it. Builds best-self agent team. | 11 KB |
| [`claude-code`](skills/autonomous-ai-agents/claude-code/) | Delegate coding to Claude Code CLI (features, PRs). | 40 KB |
| [`codex`](skills/autonomous-ai-agents/codex/) | Delegate coding to OpenAI Codex CLI (features, PRs). | 6 KB |
| [`computer-use`](skills/autonomous-ai-agents/computer-use/) | Drive the desktop background-first; escalate on signal. | 35 KB |
| [`hermes-agent`](skills/autonomous-ai-agents/hermes-agent/) | Use, configure, theme, extend, and orchestrate Hermes Agent. | 165 KB |
| [`opencode`](skills/autonomous-ai-agents/opencode/) | Delegate coding to OpenCode CLI (features, PR review). | 7 KB |
| [`openhands`](skills/autonomous-ai-agents/openhands/) | Delegate coding to OpenHands CLI (model-agnostic, LiteLLM). | 8 KB |
| [`openjarvis-stack`](skills/autonomous-ai-agents/openjarvis-stack/) | Use when installing, running, or fixing OpenJarvis locally. | 16 KB |
| [`ruflo`](skills/autonomous-ai-agents/ruflo/) | Use when a task needs Ruflo swarm/memory coordination. | 1.9 MB |
| [`skill-federation`](skills/autonomous-ai-agents/skill-federation/) | Use when skills are shared or merged across agents. | 7 KB |

## Updating this repository

```bash
./tools/sync.sh        # re-copy this category from the live profile, rebuild README + index.json
```

```powershell
pwsh -File ./tools/sync.ps1
```

## Licensing

Every skill keeps its own `author`, `license` and `source` fields in its `SKILL.md` frontmatter.
This repository only packages them; it does not relicense anything. See [`NOTICE.md`](NOTICE.md).

_Last synced: 2026-12-20_
