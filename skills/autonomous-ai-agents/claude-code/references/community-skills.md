# Community Agent-Skill Catalog (what users mean by "there's a skill for that")

Source: a CodeHype.ai carousel the user saved (Vibe Coding / Security /
UI Design / Marketing / Video Editing). None of these are installed here; the
value is the *mapping*: when a user names one of these, do the underlying job
with what this profile already has (or install it properly) instead of saying
it does not exist.

## Vibe coding

| Named skill | What it does | Do this here |
| --- | --- | --- |
| Superpowers.skill | plans, tests, debugs like a senior dev | `plan` + `test-driven-development` + `systematic-debugging` |
| WebappTesting | drives the UI with Playwright | `browser_exec` (same capability, no install) |
| Playwright.skill | automates a real browser | `browser_exec` / `dogfood` |
| MCPbuilder.skill | connects the agent to an API/tool | `manage_connections` (MCP catalog) |
| SkillCreator.skill | authors custom skills | `skill_manage(action='create')` |
| GetShitDone.skill | spec-driven coding that stays on track | `spike` → `ecc-engineering` gates |
| ExpoSkills.skill | React Native/Expo patterns | no native skill; check the docs before writing |
| iOSimulator.skill | builds/tests iOS app automatically | macOS only; on Windows say so |

## Security

| Named skill | Underlying tool | Note |
| --- | --- | --- |
| StaticAnalysis.skill | CodeQL + Semgrep | `semgrep --config auto`, `codeql` if installed |
| DifferentialReview | security review of a diff | `requesting-code-review` |
| VariantAnalysis | find bugs similar to a known one | grep the pattern across the repo |
| SupplyChainRiskAuditor.skill | risky npm/PyPI packages | `npm audit`, `pip-audit`, check typosquats |
| SharpEdges.skill | dangerous APIs/configs | manual review: `eval`, `exec`, `pickle`, `CORS *`, `verify=False` |
| ffufWebFuzzing | hidden endpoints | `ffuf -w wordlist -u URL/FUZZ` |
| FPCheck.skill | is a reported bug real | reproduce before fixing (`systematic-debugging` phase 1) |
| InsecureDefaults | unsafe defaults | review config templates, not just code |

## UI / design

| Named skill | What it does | Do this here |
| --- | --- | --- |
| FrontendDesign | non-generic UI | `claude-design` + `popular-web-designs` |
| CanvasDesign.skill | posters/art as PNG/PDF | HTML → `capture_screenshot()` / `pdf` skill |
| UI/UXProMax.skill | palettes, fonts, stacks | `popular-web-designs` (54 design systems) |
| WebAssetGenerator | favicons, OG images | generate SVG → convert with `ffmpeg`/`rsvg` |
| shadcn/ui.skill | consistent components | `npx shadcn@latest add <component>` |
| UIAnimation.skill | motion in UI | CSS transitions; `p5js` for canvas motion |
| WebArtifactBuilder | React + Tailwind mini apps | single-file HTML artifact first |
| FrontendSlides.skill | animated HTML decks | `premium-slide-design` + `::preview{file=}` |

## Marketing

Copywriting.skill, ContentStrategy, SEOAudit.skill, MarketingPsychology,
AISEO.skill (getting cited in ChatGPT answers = structured, quotable,
crawlable pages), PricingStrategy, ProgrammaticSEO, A/BTesting.skill. No skill
here covers these; if the user asks, treat it as a research + writing task
(`grounded-citations`), and be explicit that claims need data, not vibes.

## Video editing

| Named skill | What it does | Do this here |
| --- | --- | --- |
| Remotion.skill | video as React code | `manim-video`/`ascii-video` for programmatic video; Remotion needs a Node project |
| FFmpeg.skill | trim/cut/export for Reels | `reels-video-editing` (ffmpeg recipes) |
| RemotionCaptions | animated captions | whisper (local `faster-whisper`) + ffmpeg `subtitles` |
| SlackGIFCreator | small optimized GIFs | `ffmpeg palettegen/paletteuse` |
| HyperFrames.skill | motion graphics | `p5js`/`manim-video` |
| RemotionMaps.skill | animated map routes | `maps` skill for data + ffmpeg/manim for the animation |
| video-use.skill | edit video by editing the transcript | `youtube-content` transcript → cut list → ffmpeg |
| VideoEdit.skill | trim/resize/overlay/compress | `reels-video-editing` |

## Rule

When a user drops one of these names: say which of the two it is — (a) a real
tool to install, or (b) a capability this profile already has under another
name — and never imply a paid/marketed skill is present locally.
