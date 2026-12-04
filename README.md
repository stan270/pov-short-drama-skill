# pov-short-drama

An AI agent skill and local FFmpeg production toolkit for creating **serialized vertical (`9:16`) first-person POV companion short dramas** — covering storyboard design, character consistency, Google Flow batch video generation, instrumental BGM synthesis, 5-tier Director's Cut transitions, Foley sound effects, and multimodal audio/visual QA.

---

## Core Capabilities

- **6-Phase Production Pipeline** ([skills/pov-short-drama/SKILL.md](skills/pov-short-drama/SKILL.md)): Structured workflow supporting both **3-Scene × 6-Shot** progressions and **Single-Path One-Take Last-Frame Relays** (`lastframe`), from storyboard approval gates to final delivery.
- **Character & POV Iron Rules**: Keeps a strict first-person POV camera (solo protagonist or contrasting co-star pair, zero foreground hands/bystanders) with adult-casual wardrobe anchors, understated micro-expression discipline, and prompt sanitization for video generation safety filters.
- **5-Tier Director's Cut & Whip-Pan Transitions**: Supports both 5-tier narrative pacing (`fade` + `push_in`, sunlit `light_leak` + J-Cut Foley, `fadeblack` + switch SFX, single climax `hard` cut + `punch_in`, and countdown cliffhanger card) and one-take relay cuts (`seamless` `0.0s` joins + motion-blurred `whip_right`/`whip_left` whip-pans).
- **JSON-Driven FFmpeg Composer** ([compose_pov_episode.py](skills/pov-short-drama/scripts/compose_pov_episode.py)): Strips hallucinated AI clip audio tracks, mixes multi-speaker voiceovers with automatic `sidechaincompress` BGM ducking, synthesizes procedural Foley WAVs (`frame_tap`, `lamp_switch`, `skateboard_stop`), renders speaker-styled shadow-only typography (`36px` subtitles + optional speaker labels + top-left timestamp), and outputs both `.mp4` and vertical `.jpg` cover.
- **Clip Strip, Last-Frame Relay & QA Tooling** ([extract_strips_and_qa.py](skills/pov-short-drama/scripts/extract_strips_and_qa.py)): Generates `1fps` 8-frame contact strips, extracts clean `lastframe` relay JPGs for seamless shot chaining, and extracts final keyframes + `final_audio.mp3` for word-for-word audio/subtitle QA.

---

## Prerequisites

- **Python**: `3.10+`
- **FFmpeg & FFprobe**: On system `PATH`
- **Python packages**:
  ```bash
  pip install pillow
  # Optional, only needed if generating instrumental BGM via Lyria 3.5:
  pip install google-genai python-dotenv
  ```

---

## Installation (Antigravity / Compatible Skill Agents)

### Option 1: Install Globally
Copy `skills/pov-short-drama` into your global skills directory:

- **Windows (PowerShell)**:
  ```powershell
  Copy-Item -Recurse .\skills\pov-short-drama "$env:USERPROFILE\.gemini\config\skills\pov-short-drama"
  ```
- **macOS / Linux**:
  ```bash
  mkdir -p ~/.gemini/config/skills
  cp -r ./skills/pov-short-drama ~/.gemini/config/skills/pov-short-drama
  ```

### Option 2: Install Per Project
Copy `skills/pov-short-drama` into `<your-project>/.agents/skills/pov-short-drama`.

---

## Quick Start (FFmpeg Composer)

1. Prepare your trimmed `9:16` clips (`720×1280` or scaled automatically), per-line voiceover `.wav` files (from any TTS engine), and an instrumental BGM `.mp3`.
2. Copy and customize [episode-config.example.json](skills/pov-short-drama/examples/episode-config.example.json) into your episode folder as `episode.json`.
3. Validate the timeline & filtergraph without modifying files:
   ```bash
   python skills/pov-short-drama/scripts/compose_pov_episode.py --config episode.json --dry-run
   ```
4. Render the final video and vertical cover:
   ```bash
   python skills/pov-short-drama/scripts/compose_pov_episode.py --config episode.json
   ```
5. Extract keyframes & full audio track for QA:
   ```bash
   python skills/pov-short-drama/scripts/extract_strips_and_qa.py qa --video output/EP01_final.mp4 --out-dir work/qa
   ```

---

## End-to-End Example

A complete sanitized 3-scene / 6-shot pilot walkthrough (*"Episode 01 — Seven Days Before Opening"*, `~35s`) is included so you can see how every phase connects together:

1. **Storyboard, Prompts & Pacing Blueprint**: [storyboard.example.md](skills/pov-short-drama/examples/storyboard.example.md) — covers scene progression, `9:16` first-frame image prompts, sanitized Google Flow `Frames` + `Ingredients` prompts, 5-tier transition design, Foley cues, and Lyria 3.5 BGM prompt.
2. **Executable Composer Config**: [episode-config.example.json](skills/pov-short-drama/examples/episode-config.example.json) — maps 1-to-1 with the storyboard trims, captions, Foley timestamps (`frame_tap`, `lamp_switch`), BGM ducking envelope, cliffhanger card, and cover layout.

---

## Repository Structure

```text
.
├── README.md
├── LICENSE
├── .gitignore
└── skills/
    └── pov-short-drama/
        ├── SKILL.md
        ├── examples/
        │   ├── storyboard.example.md
        │   ├── episode-config.example.json
        │   └── onetake-multi-speaker.example.json
        ├── references/
        │   ├── character-and-storyboard.md
        │   ├── flow-video-workflow.md
        │   └── editing-and-audio-craft.md
        └── scripts/
            ├── compose_pov_episode.py
            ├── extract_strips_and_qa.py
            └── generate_bgm_lyria.py
```

---

## Customizing for Your Own Character & Voice

1. Replace the generic character sheet (`character_anchor.jpg`) and English prompt description in [character-and-storyboard.md](skills/pov-short-drama/references/character-and-storyboard.md) with your own protagonist's facial anchors and wardrobe.
2. Connect any preferred TTS engine that outputs one `.wav` per line and plug those file paths into `voiceovers` inside your episode JSON config.
3. Optional: Set `GEMINI_API_KEY` in `.env` and run [generate_bgm_lyria.py](skills/pov-short-drama/scripts/generate_bgm_lyria.py) to create custom pure-instrumental BGM tracks.
