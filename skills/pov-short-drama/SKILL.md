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
1. **Strict First-Person POV**: Solo protagonist only. No camera-operator body parts, stray foreground hands, or unintended background people.
2. **Design & Approval Before Generation**: Lock the 3-scene storyboard, colloquial lines, and transition rhythm with the user before spending video generation credits or rendering.
3. **Zero Raw AI Audio**: Always strip AI-generated video audio tracks and build sound from clean per-line voiceovers, procedural Foley cues, and sidechain-ducked instrumental BGM.

## 6-Phase Workflow

### Phase 0: Storyboard & Transition Plan (Approval Gate)
Design a **3-scene × 6-shot** progression (2 shots per scene) rather than 3 static clips. See [character-and-storyboard.md](./references/character-and-storyboard.md) for dialogue pacing and POV prompt rules, and follow [storyboard.example.md](./examples/storyboard.example.md) as a complete reference template.
- Target `32–40s` total runtime (`4.8–6.0s` active motion per shot + `2.5–3.0s` cliffhanger ending card).
- Write short spoken lines (`2.5–3.8s` each) that directly motivate camera movement or scene changes.
- Wait for explicit user approval of the storyboard, transitions, and first-frame images before moving to video generation.

### Phase 1: Consistent 9:16 First-Frame Anchors
Generate 1 key `9:16` starting image per scene (3 images total) from a single multi-view adult-casual character reference sheet (`character_anchor.jpg`).
- Keep recurring props (framed artwork, kraft portfolio folder, camera, etc.) visually identical across scenes.
- Archive starting frames under `assets/first_frames/epXX/`.

### Phase 2: Parallel Voiceover & Instrumental BGM Prep
- **Voiceovers**: Synthesize 1 `.wav` per line using your preferred TTS engine (recording exact duration per line). Audition every clip to confirm natural breathing and clean pronunciation.
- **Instrumental BGM**: Reuse an existing fit track or generate a purely instrumental track (`no vocals, no singing, no humming`) using [generate_bgm_lyria.py](./scripts/generate_bgm_lyria.py) (`lyria-3.5`). Always audition the track to verify no unwanted vocal bleed.

### Phase 3: Image-to-Video Generation (Google Flow Best Practices)
Follow [flow-video-workflow.md](./references/flow-video-workflow.md) for settings, batching, anti-throttling, and prompt sanitization:
- Configure `Video · 9:16 · 720p · 8s · x1 · Omni 1.2 Flash` (verify settings are not reset when switching modes).
- **Manual Upload Rule**: Ask the user to upload the 3 approved first frames manually on protected browser pages; do not attempt script-driven file injection or CAPTCHA bypassing.
- **Dual-Batch Pairing & Cooldown**:
  - **Batch A (Start Frame mode)**: Shot 1, Shot 3, Shot 5 (1 per scene).
  - **Batch B (Ingredient / Reference mode)**: Shot 2, Shot 4, Shot 6 (re-framing the same character and props smoothly).
  - **Wait 8–10 seconds between every submission** to avoid anti-bot rate triggers.

### Phase 4: Contact-Strip Trim Selection & FFmpeg Assembly
Follow [editing-and-audio-craft.md](./references/editing-and-audio-craft.md) for transition timing, safe zones, and FFmpeg rules:
1. Run [extract_strips_and_qa.py](./scripts/extract_strips_and_qa.py) (`strips` subcommand) to create 8-frame `1fps` strips for all 6 raw clips.
2. Inspect every strip visually via image reader to verify face/wardrobe/prop continuity and select the tightest `4.8s–6.0s` active window per shot (`trim_start` to `trim_end`) covering each line's audio length.
3. Build an episode JSON following [episode-config.example.json](./examples/episode-config.example.json), validate with `--dry-run`, then render with [compose_pov_episode.py](./scripts/compose_pov_episode.py):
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
