# Video production with Antigravity — deep reference

Read this before any video job. It assumes `SKILL.md` already picked the route.
Everything here is either from the official Antigravity docs or from the skills
shipped inside the Kling AI and invideo plugins — not from memory.

## 0. The brief (fill before spending)

`templates/video-brief.md` captures: goal, platform + placement, aspect,
duration, audience, existing assets (footage, stills, logo, brand fonts),
language of on-screen text and voice, music/SFX, captions, accessibility,
delivery (file/project/link), credit cap, and who approves.

If the person cannot answer platform and duration, propose the smallest
useful cut and say why. One video, one idea.

## 1. Format matrix

From invideo's ad-platform reference (safe zones are percentages of frame):

| Platform | Placement | Frame | Keep clear | Length |
|---|---|---|---|---|
| Meta | Feed | 4:5 or 1:1 | — | — |
| Meta | Reels / Stories | 9:16 1080×1920 | top 14%, bottom 35%, 6% sides | — |
| TikTok | In-feed | 9:16 1080×1920 | right-side buttons + bottom caption | 5–60 s (21–34 s ideal) |
| YouTube | Skippable in-stream | 16:9 | — | point before 5 s |
| YouTube | Bumper | 16:9 | — | 6 s, no skip |
| YouTube | Shorts | 9:16 | right buttons + bottom title | — |
| Amazon | Sponsored Brands | 16:9 1920×1080, no bars | — | 6–45 s |
| App Store | App preview | per device | — | 15–30 s; poster at 5 s |
| CTV | Spot | 16:9 1920×1080 | text inside center 90% | 15 or 30 s |

AI disclosure: realistic generated people, voices, or scenes get the
platform's AI label; political/social ads need disclosure everywhere. When in
doubt, label.

## 2. Route A — Kling AI (shot generation)

### Setup and auth

- Plugin: `agy plugin install https://github.com/klingai-dev/antigravity-plugin`
  (or Marketplace → Kling AI). Server URL must be `https://kling.ai/mcp/plugin`.
- App: Customizations → Installed → MCP Servers → Kling AI → Authenticate.
  CLI: start `agy`, approve the browser sign-in, then `/mcp` to confirm.
- OAuth only; no API key. Use the Kling AI **Global** account.
- Read-only smoke test before anything else:
  “Use Kling AI to show my available models and credit balance. Don't generate anything.”

### Capability discovery, not guessing

The live tool list is the truth: models, durations, ratios, resolutions, HDR,
sound, and which reference roles each model accepts. Compare `text_to_video`
with `omni_ref_video` for text-driven jobs, and `image_to_video` with
`omni_ref_video` for image-driven jobs. Read the selected tool's full
`inputSchema` (Antigravity lazily loads MCP tool schemas) before building the
request. If the requested combination is impossible (e.g. HDR at an
unsupported resolution), say so and stop — do not silently downgrade.

### Settings to present for approval

Model (Kling 4.0 vs 4.0 Flash), duration, aspect ratio, resolution, HDR/SDR,
sound on/off, count, reference roles, and the credit estimate. Never lower a
higher live default. Defaults that work:

- 5 s ≈ one action or one shot; 10 s ≈ dialogue, a product action, two beats.
- 1080p for normal delivery; 4k only for commercial/large-screen when offered;
  720p for drafts or credit savings.
- One primary camera move per 5 s shot. Multiple shots only when location,
time, scale, or information state changes.

### Prompt anatomy

```
[Subject and one action]. [One camera move]. [Lighting]. [Lens/style anchor].
Preserve: [identity / product / composition].
No on-screen text, no extra characters, no logos, no claims.
```

- Put physics before adjectives. “Rain hits the window and runs in sheets”
  beats “cinematic rain, very dramatic”.
- Separate subject motion from camera motion: “the dancer spins, camera holds fixed”.
- Image-to-video: name the first-frame role explicitly; keep the first-frame
  composition unless a ratio was requested.
- Elements/identity references: only pass roles the selected model declares.
  Don't stack first frame + tail frame + identity unless the schema allows it.
- Multi-shot storyboard: one confirmed video task. Write each shot's action
  and sum durations correctly.
- Unrequested narration, readable text, prices, endorsements, certifications:
  leave them out.

### After generation

Kling returns a `generationId`; poll it once per check, don't hammer. On
success, open/download the media, save it into the workspace (not just the
chat), then run the QA gate. If credits run out mid-job, resume with the same
model/settings/prompt and re-verify the reference slots before resubmitting.

## 3. Route B — invideo (timeline + generation)

### Connect

- Plugin: Marketplace → invideo, or `agy plugin install https://github.com/invideoio/skills`.
  The installed plugin exposes `https://mcp.invideo.io/mcp/antigravity`.
- CLI alternative (preferred when available): install with
  `npm install -g invideo`, `brew install invideoio/tap/invideo`, or
  `uv tool install invideo`; then `invideo auth login` (no browser:
  `INVIDEO_NO_BROWSER=1 invideo auth login` and give the person the link + code).
  `invideo auth status` must show a user.
- First prompt that proves the connection: “Use invideo to show me my projects.”

### Work loop

1. Understand the ask; open the project or create one.
2. Register the agent name once per project and pass it on every call
   (`--as` / `as`).
3. If a timeline exists, read it before editing — the person may have cut it.
4. Work on a branch unless asked to edit main; checkpoint before big changes.
5. Edits are operation lists applied all-or-none. Look up an operation's
   fields (`timeline_catalog` / `edit --help`) before first use.
6. Check, look, listen; fix everything; show links with timecodes.
7. Export only on approval (video file or project file).

### Cost rule (copy it exactly)

- `--dry-run` / `dry_run: true` → price with no spend.
- Say the price (say “estimate” when it is one).
- Run with `--max-credits` equal to the price you said.
- Pass `--idempotency-key` so a timeout retry finds the first run.
- Report the spend on delivery. Editor edits are free; generation is not.

### Model selection (live list wins)

| Need | Default choice |
|---|---|
| Video from reference media, with sound in one pass | Seedance 2.5 (`.frames` start/end, `.r2v` refs, `.edit` one change, `.extend` continue) |
| Photoreal/cinematic stills, characters locked across frames | `nanobanana_pro` |
| Text in image, UI mockups, infographics, non-Latin type | latest GPT Image, `reasoning_effort: high` |
| Editable vector, icons, brand systems | Recraft |
| Voice-over | latest ElevenLabs TTS; text-to-dialogue for 2–4 speakers |
| SFX / music | `elevenlabs_sfx` / latest ElevenLabs Music (instrumental under voice) |
| 3D object | Meshy multi-image-to-3D, 2–4 photos, front first |

A model the person picks stays for that piece. Retry on the same model by
fixing prompt/references/tier — switching models may lose the strength you
chose it for. Max three tries per asset, changing one thing each time.

### Prompting rules that matter

- Seedance: simple ask = subject + one action + one style anchor. Past ~150
  words it drops instructions. Attachment order is binding: the Nth image is
  `@ImageN` (also `@VideoN`, `@AudioN`) — a mismatch silently gives the wrong
  clip. One camera move per shot; stacked moves jitter.
- Frames mode: “Show what happens in between”, plus an explicit angle count
  (3 for ~5 s, 4–5 for ~10 s).
- Dialogue in double quotes (lip-sync signal), each line under ~12 words; name
  what is heard in the last seconds.
- `generate_audio` off when your own voice-over/music will sit under it.
- Identity refs: front + left/right three-quarter views, ≥1024 px short edge,
  face 30–50% of frame, varied light/expression; six strong refs beat fourteen
  mixed ones; re-attach every generation.
- Stills: phrase positively (“empty street”, not “no cars”); ban text
  explicitly when unwanted; exact text in quotes + role + “Render verbatim.”
- Camera and subject motion separate; leave out “fast” — describe physics.
  Slow motion: `recorded at 240fps, played back at 24fps`.
- `[MM:SS – MM:SS]` brackets make hard cuts; say `one continuous shot, no cuts`
  when you want none.
- Narration-first: generate voice, read its length, then generate picture to fit.

### Check before delivery

- `invideo edit check` / `check_timeline` — fix everything it reports.
- Capture each changed moment and the frames either side.
- Probe new media (length, fps, peaks, silence) before it goes on the timeline.
- First/last frame: no flash, no cut-off fade, no stray next-clip frame.
- Phone speaker test: every word clear, nothing clipped, music never covers a line.
- Read every name, number, URL on screen letter by letter.

## 4. Route C — code-rendered video

Use for type, charts, UI, diagrams, slides, repeatable templates. Keep sources
+ a render script so the video can be regenerated.

```bash
# 1) stills → 9:16, 3 s each, 30 fps
ffmpeg -framerate 1/3 -i stills/%03d.png \
  -vf "scale=1080:1920:force_original_aspect_ratio=decrease,\
pad=1080:1920:(ow-iw)/2:(oh-ih)/2,format=yuv420p" \
  -c:v libx264 -crf 18 -r 30 -c:a aac -b:a 192k -shortest out.mp4

# 2) burn captions from SRT
ffmpeg -i cut.mp4 -vf "subtitles=captions.srt:force_style='Fontsize=18,Outline=2'" \
  -c:v libx264 -crf 18 -c:a copy captioned.mp4

# 3) social loudness: -14 LUFS integrated, true peak -1 dBTP
ffmpeg -i captioned.mp4 -af "loudnorm=I=-14:TP=-1:LRA=11" \
  -c:v copy -c:a aac -b:a 192k final.mp4

# 4) contact sheet for eyeballing every 0.5 s
ffmpeg -i final.mp4 -vf "fps=2,scale=270:-1,tile=5x5" -frames:v 1 sheet.png
```

Remotion for React-driven motion, Manim for math/algorithm explainers,
HyperFrames for HTML compositions. Render inside the workspace so the agent
can diff and re-run the source.

## 5. Route D — `/browser` demo recordings

`/browser Open http://localhost:3000, walk the checkout happy path, and stop
when the success toast shows` produces a browser recording artifact saved as
MP4 (Chrome's built-in recorder; previously WebM). Use it for product demos,
bug repros, and UI before/after proof. Needs Node/npx and Chrome 144+ on CLI
hosts, with remote debugging allowed for that Chrome instance.

## 6. Route E — Gemini API plugin

`agy plugin install gemini-api` installs official Gemini API skills (current
model IDs, Interactions API, Live API, GenAI SDK patterns, image/video
workflows). Use when the pipeline must be code and billed to your own key.
Read <https://ai.google.dev/gemini-api/docs> for model IDs — never invent
them, and never present a preview model as GA.

## 7. Delivery QA gate (run every time)

```bash
python scripts/video_qa.py final.mp4 --ratio 9:16 --max-duration 32 --require-audio
```

It fails on: no video stream, zero duration, over max duration, wrong aspect,
black first frame. It warns on: unusual codec/fps, no audio, loudness outside
−26…−9 LUFS, black tail. Then, by hand:

- Watch the first 2 s and last 2 s at full size.
- Watch every cut point; look for one-frame flashes and jump cuts.
- Read on-screen text aloud, character by character for names/URLs.
- Listen once on a phone speaker.
- Confirm the file plays in a clean player (not only the generating app).

## 8. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Kling tools absent | plugin disabled or not authenticated; re-auth, check `/mcp` |
| “Authorize” loops | wrong account (use Kling Global), or two Kling connections active |
| Generation rejected | unsupported model/ratio/HDR/resolution combo — rediscover capabilities |
| invideo `exit 4` | not signed in: `invideo auth login` |
| invideo sign-in tab never opens | `INVIDEO_NO_BROWSER=1 invideo auth login`, send link + code |
| Wrong reference applied | attachment order ≠ @ImageN; re-attach in the intended order |
| Clip ignores instructions | prompt too long (Seedance), stacked camera moves, or too many refs |
| Audio clipped / music over voice | re-mix, duck music, normalize to platform loudness |
| Aspect wrong after generation | request ratio explicitly; for image-to-video state it, don't assume |
| Black first frame | regenerate or trim; never ship it |
| “You do not have a valid license … (#3501)” on every prompt | server-side account/geo gate, not a plugin issue: use a real non-blocked egress, update and re-login (re-apply the region patch after any update), or switch Settings → Models → API Keys to a Gemini API key |
| Kling `invalid_grant` / “authorization code is invalid or expired” | the OAuth code sat too long; Restart sign-in and paste the new code within ~1–2 minutes |
| OAuth callback page shows 403 Forbidden | `antigravity.google/oauth-callback` is geo-blocked; connect a working VPN/TUN, then restart sign-in |
| Plugin stuck on “Setup required” / “MCP error” | not authenticated yet; finish the Accounts → Sign in flow before using its tools |
| Credits exhausted mid-job | resume same settings/prompt; report unspent/remaining |

## 9. What “done” means

A playable file at the requested ratio/duration, technical QA passed, first and
last frames checked, audio checked on a phone speaker, on-screen text proofread,
cost reported, sources/project links included. Anything less is a draft — say so.
