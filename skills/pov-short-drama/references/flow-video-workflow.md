# Google Flow Batch Video Generation Workflow

## 1. Recommended Settings
Verify these exact settings before every batch (especially after switching between **Frames** and **Ingredients** tabs):
- **Aspect Ratio**: `9:16`
- **Resolution**: `720p`
- **Duration**: `8s`
- **Outputs per prompt**: `x1`
- **Model**: `Omni 1.2 Flash`

## 2. Template A: Dual-Batch Shot Pairing (3-Scene × 6-Shot)
Splitting 6 shots into two 3-shot batches maximizes visual continuity while avoiding static loop repetition:
1. **Batch A — Start Frame Mode (`Frames`)**:
   - Generate **Shot 1, Shot 3, Shot 5** from each scene's first-frame image so every scene opens cleanly on its locked composition.
2. **Batch B — Reference Mode (`Ingredients`)**:
   - Generate **Shot 2, Shot 4, Shot 6** by referencing the corresponding scene image as an Ingredient. This lets the camera move to closer framing, side turns, or direct-to-camera reactions while keeping outfit, hair, and props consistent.

## 2B. Template B: One-Take Last-Frame Relay (`Frames`)
When shooting a continuous walking/street tracking sequence:
1. **Leave End-Frame Blank on Prop/Walk Beats**: Whenever a shot involves picking up a prop and walking forward, provide **only the Start Frame** and leave the End Frame empty. Hard-locking both start and end frames on action shots often forces the video model to teleport props between left and right hands mid-walk.
2. **Chain via `lastframe` CLI**: Extract a clean real frame from the end of Shot *N* with `extract_strips_and_qa.py lastframe --video shotN.mp4 --out relay_N.jpg`, upload it as Shot *N+1*'s Start Frame, and stitch with `seamless` (`0.0s` concat) for zero color drift or face jump.
3. **Whip-Pan Cut Hiding**: End the handoff shot with a rapid lateral camera pan (`whip-pan to the right/left`) and begin the incoming shot settling from the same pan momentum, then pair with `whip_right` / `whip_left` in `compose_pov_episode.py`.

## 3. Rate-Limit & Safety Etiquette
- **Mandatory Cooldown**: Wait **8–10 seconds** between every submission. Firing multiple prompts rapidly frequently triggers enterprise anti-bot verification popups.
- **Manual Uploads Only**: Always let the user manually upload reference images into protected web sessions; automate only prompt entry, submission pacing, status polling, and 720p downloads.
- **No Anti-Bot Bypass**: If a CAPTCHA or verification prompt appears, pause immediately and hand control back to the user.

## 4. Prompt Sanitization Checklist
Video generation filters often reject harmless words or proper names. Apply these substitutions before submitting:

| Avoid | Replace With | Reason |
| :--- | :--- | :--- |
| Character proper names | `the 22-year-old East Asian woman` | Prevents celebrity/real-person likeness blocks |
| `shoulder`, `chest`, `damp`, `sigh`, `wet` | `turned slightly back`, `at mid-torso level`, `lightly misted`, `soft breath` | Reduces false-positive moderation rejections |
| `toothy grin`, `huge smile`, `radiant grin`, `beaming`, `laughing` | `understated candid acting`, `calm natural expression`, `subtle closed-lip half-smile`, `relaxed eyes`, `NO wide toothy grin` | Prevents stiff uncanny AI over-smiling |
| Prompts implying hands touching camera/viewer | `keeps holding the prop herself and never hands anything toward the camera` | Prevents multi-hand artifacts and POV breaks |

### Standard Prompt Suffix & Same-Hand Prop Discipline
Append this constraint to every solo prompt:
`Solo subject only, camera operator completely invisible, no other people, no foreground hands, no dialogue.`
(For two-character co-star shots, replace the opening clause with `Only the two women from the reference images in frame` and keep contrasting hair/jacket descriptors explicit.)
- **Same-Hand Prop Rule**: Keep props in the same hand across adjacent keyframes, or use single start-frame + `lastframe` chaining so hand placement evolves naturally.
