---
name: pov-short-drama
description: >-
  End-to-end production workflow and FFmpeg composer for vertical (9:16)
  first-person POV companion AI short dramas. Use this skill whenever planning
  a multi-scene POV micro-drama storyboard, writing image-to-video / Google Flow
  prompts with character consistency and safety-filter sanitization, generating
  instrumental BGM with Lyria 3.5, extracting contact strips to trim clips, or
  assembling multi-transition vertical videos with Foley SFX, voiceover sidechain
  ducking, clean shadow-only subtitles, cliffhanger ending cards, and covers.
---

# First-Person POV Short Drama Production Workflow

A repeatable 6-phase pipeline for turning a protagonist character sheet into a polished `30–45s` vertical (`720×1280`, `24fps`) serialized short drama with cinematic pacing, Foley sound design, and zero third-person POV breaks.

## Core Principles
1. **Strict First-Person POV**: Camera operator never enters frame. Solo protagonist by default, or paired with a single documented co-star with clearly separated hair/wardrobe silhouettes. Zero camera-operator body parts, stray foreground hands, or unintended bystanders.
2. **Design & Approval Before Generation**: Lock the episode template, storyboard, colloquial lines, and transition rhythm with the user before spending video generation credits or rendering.
3. **Zero Raw AI Audio**: Always strip AI-generated video audio tracks and build sound from clean per-line voiceovers, procedural Foley cues, and sidechain-ducked instrumental BGM.

## 6-Phase Workflow

### Phase 0: Storyboard & Transition Plan (Approval Gate)
Choose between two proven templates depending on the episode structure (see [character-and-storyboard.md](./references/character-and-storyboard.md) and [storyboard.example.md](./examples/storyboard.example.md)):
- **Template A — 3-Scene × 6-Shot Progression**: 2 shots per scene (`32–40s` total runtime, `4.8–6.0s` active motion per shot + `2.5–3.0s` cliffhanger ending card) with 5-tier Director's Cut transitions across locations/times of day.
- **Template B — Single-Path One-Take Relay**: 4 consecutive `8s` shots (`30–34s` runtime) locked along one consistent street/lighting path using **start-frame + `lastframe` real-frame chaining** (leaving the end-frame slot blank during prop pickups/walks to avoid hand-swap artifacts), joined via `seamless` (`0.0s`) cuts and a `whip_right` / `whip_left` motion-blur whip-pan hidden cut.
- Write short spoken lines (`2.5–3.8s` each) that directly motivate camera movement or scene changes.
- Wait for explicit user approval of the storyboard, transitions, and first-frame images before moving to video generation.

### Phase 1: Consistent 9:16 First-Frame Anchors
Generate `9:16` starting image(s) from a single multi-view adult-casual character reference sheet (`character_anchor.jpg`), plus a distinct co-star reference sheet if introducing a second recurring character.
- Keep recurring props (framed artwork, kraft portfolio folder, art tube, camera, etc.) and lighting direction visually identical across frames.
- For Template B one-take relays, extract intermediate relay keyframes (`K2`, `K3`, ...) directly from approved raw clips via `extract_strips_and_qa.py lastframe`.
- Archive starting frames under `assets/first_frames/epXX/`.

### Phase 2: Parallel Voiceover & Instrumental BGM Prep
- **Voiceovers**: Synthesize 1 `.wav` per line per speaker using your preferred TTS engine (recording exact duration per line). For multi-character scenes, tag each entry with `"speaker"` and configure matching `speakers` colors/labels in the episode JSON. Audition every clip to confirm natural breathing and clean pronunciation.
- **Instrumental BGM**: Reuse an existing fit track or generate a purely instrumental track (`no vocals, no singing, no humming`) using [generate_bgm_lyria.py](./scripts/generate_bgm_lyria.py) (`lyria-3.5`). Always audition the track to verify no unwanted vocal bleed.

### Phase 3: Image-to-Video Generation (Google Flow Best Practices)
Follow [flow-video-workflow.md](./references/flow-video-workflow.md) for settings, batching, anti-throttling, restrained acting prompts, and prompt sanitization:
- Configure `Video · 9:16 · 720p · 8s · x1 · Omni 1.2 Flash` (verify settings are not reset when switching modes).
- **Manual Upload Rule**: Ask the user to upload approved first frames manually on protected browser pages; do not attempt script-driven file injection or CAPTCHA bypassing.
- **Batching & Cooldown**:
  - **Template A**: **Batch A (`Frames`)** for Shot 1, Shot 3, Shot 5; **Batch B (`Ingredients`)** for Shot 2, Shot 4, Shot 6.
  - **Template B (One-Take Relay)**: Generate Shot 1 → extract `lastframe` → upload & generate Shot 2 (leave end-frame blank on prop-pickup/walk beats) → repeat, plus optional whip-pan reveal shot.
  - **Wait 8–10 seconds between every submission** to avoid anti-bot rate triggers.

### Phase 4: Contact-Strip Trim Selection & FFmpeg Assembly
Follow [editing-and-audio-craft.md](./references/editing-and-audio-craft.md) for transition timing, safe zones, multi-speaker captions, and FFmpeg rules:
1. Run [extract_strips_and_qa.py](./scripts/extract_strips_and_qa.py) (`strips` subcommand) to create 8-frame `1fps` strips for all raw clips (and `lastframe` when chaining a one-take relay).
2. Inspect every strip visually via image reader to verify face/wardrobe/prop continuity (same-hand prop consistency, understated natural expressions, zero POV breaks) and select the tightest active window per shot (`trim_start` to `trim_end`) covering each line's audio length.
3. Build an episode JSON following [episode-config.example.json](./examples/episode-config.example.json) or [onetake-multi-speaker.example.json](./examples/onetake-multi-speaker.example.json), validate with `--dry-run`, then render with [compose_pov_episode.py](./scripts/compose_pov_episode.py):
   ```bash
   python scripts/compose_pov_episode.py --config episode.json --dry-run
   python scripts/compose_pov_episode.py --config episode.json
   ```

### Phase 5: Mandatory Multimodal Visual & Audio QA
1. Run QA extraction:
   ```bash
   python scripts/extract_strips_and_qa.py qa --video output/ep01_final.mp4 --out-dir work/qa
   ```
2. Visually inspect keyframe screenshots, transition midpoints, ending card, and cover `.jpg`.
3. **Listen to the entire `final_audio.mp3`** and verify word-for-word subtitle synchronization (TTS engines occasionally add/drop particles), crisp J-Cut Foley timing, smooth BGM ducking, and the climax BGM cutoff. Fix any mismatch in JSON and re-render before delivery.
