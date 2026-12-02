# Storyboard Example: Episode 01 — Seven Days Before Opening

> **Fully sanitized reference template** paired 1-to-1 with [episode-config.example.json](./episode-config.example.json).
> Replace the protagonist description with your own character sheet (`assets/character_anchor.jpg`) before generating images or videos.

---

## 1. Episode Spec & Narrative Arc

- **Title**: Seven Days Before Opening (*Episode 01*)
- **Format**: `720×1280` (`9:16`) · `24fps` · `~35.13s` total runtime (`6` shots across `3` progressive scenes + `2.7s` countdown cliffhanger card)
- **Protagonist Visual Anchor**: A 22-year-old East Asian visual artist wearing a cropped dark espresso-brown cotton workwear zip jacket worn open over a cream-white crewneck t-shirt, dark indigo straight-leg jeans, high wavy dark brown ponytail with black hair tie, and wispy side bangs.
- **POV Iron Rule**: Strict first-person boyfriend/companion POV. Solo protagonist only; the camera operator never appears on screen (no silhouettes, no foreground hands).
- **Dramatic Arc**:
  1. **Scene 1 (`14:20` · `Art Studio`)**: Bright afternoon sunlit studio — she greets the camera, shows the golden prairie exhibition frame, and picks it up to test in the gallery.
  2. **Scene 2 (`17:50` · `Main Gallery Wall`)**: Warm gallery spotlights — she levels the white-framed prairie photo on the main wall, turns happily toward the camera, and suggests heading back for the final master negative.
  3. **Scene 3 (`19:30` · `Studio Worktable`)**: Cool dusk windows vs warm brass desk lamp — searching a brown kraft string-tie folder, the upbeat guitar drops away as she realizes the main negative is missing before tomorrow morning's print deadline.

---

## 2. 6-Shot Pacing, Trims & Captions

| Shot | Scene Stamp | Raw Trim (`s`) | Clip Dur (`s`) | Timeline Start (`s`) | Motion / Camera | Spoken Caption (`36px`, no quotes/period) | VOX Start (`s`) |
| :---: | :--- | :---: | :---: | :---: | :--- | :--- | :---: |
| **Shot 1** | `14:20` / `Art Studio` | `0.00 → 5.70` | `5.70` | `0.00` | Greet wave → point to prints → `4%` `push_in` last `1.2s` | `Come help me carry these to the hall` | `0.55` |
| **Shot 2** | *(continues Scene 1)* | `1.20 → 7.00` | `5.80` | `5.45` | Hold white-framed prairie print → tilt smile → turn right | `Let us test this frame on the main wall` | `6.10` |
| **Shot 3** | `17:50` / `Main Gallery Wall` | `1.00 → 6.60` | `5.60` | `10.95` | Nudge bottom-right frame corner → glance back smiling | `Wait, is the right corner still slightly low` | `12.60` |
| **Shot 4** | *(continues Scene 2)* | `1.40 → 7.20` | `5.80` | `16.33` | Step back brushing hands → happy smile → glance at doorway | `All set, let us grab the final master print` | `17.30` |
| **Shot 5** | `19:30` / `Studio Worktable` | `1.50 → 7.50` | `6.00` | `21.78` | Flip through kraft string-tie folder under desk lamp → worry | `Strange, I clearly put it inside this folder` | `22.70` |
| **Shot 6** | *(continues Scene 3)* | `2.00 → 6.80` | `4.80` | `27.78` | `1.05x` focal `punch_in` close-up clutching half-empty folder | `Oh no, print deadline is tomorrow morning` | `28.10` |
| **End Card** | `EXHIBITION COUNTDOWN` | `—` | `2.70` | `32.43` | Dark amber glow card: `6 DAYS LEFT` / cliffhanger hook | *(Card overlay only)* | `—` |

---

## 3. 5-Tier Transition & Sound Design Blueprint

| Boundary | Time (`s`) | Transition Type | Audio / Foley Design |
| :--- | :---: | :--- | :--- |
| Shot 1 → Shot 2 | `5.45` | `0.25s` micro soft-cut (`fade`) + `4%` push-in | Upbeat acoustic guitar BGM at `0.42` (auto-ducked during VOX) |
| Shot 2 → Shot 3 | `10.95` | `0.30s` sunlit film light leak (`fadewhite` + `light_leak: true`) | `frame_tap` J-Cut SFX enters **0.18s early** at `10.77s` |
| Shot 3 → Shot 4 | `16.33` | `0.22s` micro soft-cut (`fade`) | Continuous warm gallery ambience under BGM `0.42` |
| Shot 4 → Shot 5 | `21.78` | `0.35s` dip-to-black (`fadeblack`) | Midpoint `lamp_switch` click (`21.95s`); BGM dips `0.42 → 0.16` |
| Shot 5 → Shot 6 | `27.78` | **Only hard cut (`0.0s`)** + `1.05x` focal `punch_in` | BGM cuts abruptly `0.16 → 0.0` over `0.15s` into tense silence |
| Shot 6 → End Card | `32.43` | `0.15s` fast dark cut (`fadeblack`) | Master `0.60s` video/audio fade-out finishing at `35.13s` |

---

## 4. First-Frame Image Prompts (`9:16`, GPT Image Generation)

Attach your multi-view `assets/character_anchor.jpg` inside one continuous image-generation session so facial structure, outfit, and recurring props match across all 3 scenes:

1. **`episodes/ep01/first_frames/scene1_studio.jpg`** (`Scene 1 · Afternoon Studio`)
   > Use the character from the attached reference sheet (`assets/character_anchor.jpg`), preserving her exact face, high wavy dark brown ponytail with wispy side bangs, and cropped dark brown cotton workwear zip jacket worn open over a cream crewneck t-shirt and dark indigo jeans. Medium first-person POV smartphone snapshot in a sunlit modern art studio at 14:20 afternoon: standing behind a cluttered wooden worktable holding framed prints, masking tape, and brush jars, she waves cheerfully toward the camera with a bright smile. Warm afternoon window sunlight, realistic skin texture, shallow indoor depth of field, solo person only, 9:16 vertical.

2. **`episodes/ep01/first_frames/scene2_gallery.jpg`** (`Scene 2 · Gallery Wall`)
   > Same character, hairstyle, and dark brown cotton workwear zip jacket from `assets/character_anchor.jpg` and the previous studio frame. Natural first-person POV smartphone photo inside a minimalist warm-lit modern art gallery hall at 17:50: standing slightly angled beside a clean matte white wall, both hands gently holding the edges of a crisp white-framed golden prairie landscape photograph on the wall while turning back toward the camera with a warm inquisitive smile. Track spotlights overhead, solo subject only, 9:16 vertical.

3. **`episodes/ep01/first_frames/scene3_night_desk.jpg`** (`Scene 3 · Night Worktable`)
   > Same character, hairstyle, and dark brown cotton workwear zip jacket returning to the same art studio worktable at dusk (19:30): deep blue evening windows behind her contrasted against a warm brass desk lamp on the right edge of the wooden table. Holding open a brown kraft string-tie portfolio folder with both hands as she looks down flipping through prints with a puzzled slight frown. Realistic filmic indoor contrast, solo subject only, 9:16 vertical.

---

## 5. Sanitized Google Flow Prompts (`9:16 · 720p · 8s · x1 · Omni 1.2 Flash`)

> Submit **Batch A** first, then switch mode for **Batch B**. Wait **8–10 seconds** between every submission.

### Batch A — Start Frame Mode (`Frames`)

- **Shot 1** *(Start Frame: `scene1_studio.jpg`)*
  `Steady handheld first-person POV camera with subtle natural breathing in the sunlit modern art studio. Standing behind the wooden worktable with framed prints, masking tape, and paintbrushes, the 22-year-old East Asian woman finishes her cheerful wave, lowers her hand to point lightly down toward the prints on the table, then looks up with a bright playful grin beckoning toward the camera. Warm afternoon window sunlight illuminates her dark brown ponytail and cropped dark brown cotton workwear jacket. Solo subject only, camera operator completely invisible, no other people, no foreground hands, no dialogue.`

- **Shot 3** *(Start Frame: `scene2_gallery.jpg`)*
  `Steady handheld first-person POV camera in the warm spotlight-lit white-wall gallery hall. With both hands gently holding the edges of the white-framed golden prairie landscape photograph on the white wall, the 22-year-old East Asian woman subtly nudges the bottom-right corner slightly upward to level it, turns her gaze back warmly toward the camera with an inquisitive playful smile, and waits for approval. Soft warm gallery spotlights and clean white wall. Solo subject only, camera operator completely invisible, no other people, no foreground hands, no dialogue.`

- **Shot 5** *(Start Frame: `scene3_night_desk.jpg`)*
  `Subtle handheld first-person POV close-up beside the wooden studio worktable at night lit by the warm brass desk lamp with dark blue evening windows behind her. Holding open the brown kraft string-tie portfolio folder with both hands, the 22-year-old East Asian woman carefully flips through the prints inside, her puzzled furrowed brow deepening into genuine worry as she realizes a sheet is missing and glances urgently across the wooden table. Solo subject only, camera operator completely invisible, no other people, no foreground hands, no dialogue.`

### Batch B — Reference Mode (`Ingredients`)

- **Shot 2** *(Ingredient: `scene1_studio.jpg`)*
  `Gentle handheld first-person POV close-up in the same sunlit modern art studio. The 22-year-old East Asian woman from the reference image—same cropped dark espresso-brown cotton workwear zip jacket worn open over cream-white crewneck t-shirt, high wavy dark brown ponytail—holds up a single white-framed minimalist golden prairie landscape photograph in both of her own hands at mid-torso level, tilts her head with a satisfied bright smile toward the camera, then lifts the frame slightly to the side as if ready to carry it into the gallery. She keeps holding the frame herself and never hands anything toward the camera. Warm sunlit studio background. Solo subject only, camera operator completely invisible, no other people, no foreground hands, no dialogue.`

- **Shot 4** *(Ingredient: `scene2_gallery.jpg`)*
  `Warm handheld first-person POV close-up in the same modern gallery hall under soft warm ceiling spotlights. The 22-year-old East Asian woman from the reference image—same cropped dark espresso-brown cotton workwear zip jacket worn open over cream-white crewneck t-shirt, high dark brown ponytail—releases the white-framed landscape photograph on the wall, steps half a step back facing the camera, lightly brushes her hands together with a relieved happy smile, and glances gently toward the gallery doorway inviting the camera to head back. Solo subject only, camera operator completely invisible, no other people, no foreground hands, no dialogue.`

- **Shot 6** *(Ingredient: `scene3_night_desk.jpg`)*
  `Intimate handheld first-person POV close-up beside the same wooden studio worktable at night under warm brass desk lamp light. The 22-year-old East Asian woman from the reference image—same cropped dark espresso-brown cotton workwear zip jacket worn open over cream-white crewneck t-shirt, high wavy dark brown ponytail—clutches the half-empty brown kraft string-tie folder against the table edge, lifts her head straight up to look into the camera with wide flustered worried brown eyes and a tiny helpless frown seeking help. Warm brass lamp glow and deep blue evening windows behind her. Solo subject only, camera operator completely invisible, no other people, no foreground hands, no dialogue.`

---

## 6. Instrumental BGM Prompt & Composer Dry-Run

Generate pure instrumental BGM (`episodes/ep01/audio/bgm_acoustic_guitar.mp3`) with [generate_bgm_lyria.py](../scripts/generate_bgm_lyria.py):

```bash
python skills/pov-short-drama/scripts/generate_bgm_lyria.py \
  --out episodes/ep01/audio/bgm_acoustic_guitar.mp3 \
  --prompt "Pure instrumental modern slice-of-life film score, strictly no vocals, no singing, no humming, no spoken words. Duration around 90 seconds, 88 BPM, bright warm major key. Crisp fingerstyle acoustic guitar paired with light warm electric piano chords and subtle brushed percussion, evoking a sunny art studio exhibition prep afternoon, clean transparent mix leaving generous mid-range space for dialogue."
```

Validate the complete composition timeline and filtergraph before rendering using [episode-config.example.json](./episode-config.example.json):

```bash
python skills/pov-short-drama/scripts/compose_pov_episode.py \
  --config skills/pov-short-drama/examples/episode-config.example.json \
  --dry-run
```
