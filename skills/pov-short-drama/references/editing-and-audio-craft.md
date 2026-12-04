# Editing Rhythm, Transitions & FFmpeg Audio Craft

## 1. 5-Tier Director's Cut Transition Grammar
Do not apply uniform `0.6s` slow dissolves across every cut, and avoid overusing abrupt hard cuts. Match each transition to the dramatic beat:

1. **Same-Scene Focal Step (`Shot 1 → Shot 2`)**: `0.25s` micro soft-cut (`fade`) paired with a subtle `4%` `push_in` over the last `1.2s` of Shot 1.
2. **Daytime Location Jump (`Shot 2 → Shot 3`)**: `0.30s` sunlit film light leak (`fadewhite` + `light_leak: true` warm amber overlay) with **J-Cut Foley** (`frame_tap` triggered `0.18s` *before* the visual cut).
3. **Continuous Action Beat (`Shot 3 → Shot 4`)**: `0.22s` micro soft-cut (`fade`) to keep physical momentum crisp.
4. **Time-of-Day & Mood Drop (`Shot 4 → Shot 5`)**: `0.35s` dip-to-black (`fadeblack`) with a tactile midpoint switch Foley (`lamp_switch`) while BGM ramps smoothly from `0.42` down to `0.16`.
5. **Climax Twist — Single Hard Cut (`Shot 5 → Shot 6`)**: `0.0s` hard cut (`hard`) + `5%` focal `punch_in` (`1.05`) + BGM rapidly cutting from `0.16` to `0.0` over `0.15s` so urgent dialogue hits into silence.
6. **Cliffhanger Card (`Shot 6 → Ending Card`)**: `0.15s` fast dark fade (`fadeblack`) into a `2.7s` countdown/hook card with a `0.6s` master audio/video fade-out.

## 1B. One-Take Relay, Whip-Pan & Skateboard Foley
- **Seamless Relay Cut (`seamless`)**: Use `{"type": "seamless", "duration": 0.0}` between shots chained via `extract_strips_and_qa.py lastframe`. Runs zero-overlap `concat=n=2:v=1:a=0,settb=AVTB`.
- **Motion-Blurred Whip-Pan (`whip_right` / `whip_left`)**: Use `{"type": "whip_right", "duration": 0.15, "motion_blur": true, "blur_x": 22}`. Maps `whip_right` to `xfade=transition=slideleft` (`whip_left` to `slideright`) and applies `avgblur=sizeX=22:sizeY=1:enable='between(t,st,en)'` *before* stamps and captions so text overlays remain razor-sharp.
- **Skateboard Roll & Brake Foley (`skateboard_stop`)**: Pass `{"preset": "skateboard_stop", "start": ..., "volume": 0.9}` in `sfx` to synthesize a ~`1.35s` approaching pavement roll, brake scrape, and wood tail knock.

## 2. Mobile Safe-Zone Typography & Multi-Speaker Captions
Designed for `720×1280` vertical feeds (avoiding top status bars and bottom platform UI chrome):
- **Top-Left Scene Stamp**: `x=42, y=70`, `28px` light sans time + short amber rule + `20px` serif location, strong warm dark drop shadow (`alpha=230, blur=4.0`) for legibility over sunlit windows or white gallery walls.
- **Bottom Captions**: `y=1065`, `36px` light sans, `tracking=3`, pure white with soft warm blur shadow (no black pill box, no quotation marks or trailing periods).
- **Multi-Speaker Styling (`speakers`)**: Define top-level `"speakers"` entries (`label`, `color`, `accent`, `show_label`) and tag `"speaker"` on `captions` and `voiceovers` (with per-caption `"show_speaker"` / `"color"` overrides) to distinguish co-star dialogue cleanly without heavy UI boxes.
- **Vertical Cover Top Tag**: Place `top_tag_y` around `y=36` in the upper margin so text stays clear of high hairstyles or heads.

## 3. FFmpeg Correctness Gotchas (Baked into `compose_pov_episode.py`)
- **Exclude AI Video Audio**: Map only synthesized `[aout]` (`-map [vout] -map [aout]`); never include raw clip audio tracks.
- **Normalize Timebase Around `concat`**: FFmpeg `concat` outputs `1/1000000` (`AVTB`) timebase while `fps=24` uses `1/24`. Always attach `setsar=1,settb=AVTB` before and after `concat` if followed by `xfade`.
- **Avoid `-filter_complex_script`**: Newer FFmpeg builds can reject `-filter_complex_script`; pass `-filter_complex` inline instead.
- **Avoid Missing Fontconfig Errors**: Always pass explicit `fontfile=...` in `drawtext` (or fall back to clean tiling in `extract_strips_and_qa.py`).
- **Voiceover Ducking & Limiting**: Duck BGM under voiceover with `sidechaincompress` (`threshold=0.025, ratio=3.5, attack=40, release=350`) and cap peaks with `alimiter=limit=0.92`.
