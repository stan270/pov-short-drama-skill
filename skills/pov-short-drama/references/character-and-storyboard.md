# Character Anchors & Storyboard Craft

## 1. Protagonist Anchor Design
Before generating any episode assets, create one multi-view character reference sheet (`assets/character_anchor.jpg`) containing a close-up portrait plus front and three-quarter full-body views:
- **Locked Facial Anchors**: Define 3–4 unmistakable traits (e.g., hairstyle + hair tie, bangs style, subtle under-eye beauty mark, eye color, natural skin texture) and repeat them verbatim in every image-generation prompt.
- **Adult-Casual Wardrobe Default**: Prefer mature everyday clothing (workwear jacket, crewneck tee, straight-leg jeans, canvas sneakers) rather than school uniforms, which frequently trigger false-positive minor safety blocks in automated video pipelines.

## 2. First-Person POV Iron Rule
To preserve viewer immersion, **the camera operator never exists inside the frame**:
- **Allowed**: Eye contact with lens, waving/gesturing toward camera, holding props up for inspection, glancing toward doorways inviting the viewer to follow.
- **Forbidden**: Over-the-shoulder male silhouettes, foreground hands reaching into frame to take items, dialogue written as `"passes camera"` or `"takes viewer's hand"`.

## 3. 3-Scene × 6-Shot Serialized Structure
| Scene | Narrative Function | Shot Pair | Visual / Prop Continuity |
| :--- | :--- | :--- | :--- |
| **Scene 1** (Warm Daylight) | Setup & task hook | **Shot 1** (Greeting/action) + **Shot 2** (Close-up prop reveal) | Same hero prop visible in Shot 2 moves directly into Scene 2 |
| **Scene 2** (New Space) | Progress & tiny relief | **Shot 3** (Interacting with prop) + **Shot 4** (Step back, transition cue) | Dialogue motivates returning to Scene 1 space or opening a new beat |
| **Scene 3** (Dusk/Night Contrast) | Twist & cliffhanger | **Shot 5** (Searching/mounting tension) + **Shot 6** (Climax close-up + Ending Card) | Warm lamp vs cool blue twilight creates instant visual turn |

## 4. Spoken Line Guidelines
- Keep each line short (`2.5–3.8s`), conversational, and tied to the physical action on screen.
- Avoid quotation marks or trailing periods in rendered bottom captions.
- Keep `0.6–1.5s` of silent breathing room on transitions where Foley SFX or emotional beats carry the cut.

## 5. Template B: Single-Path One-Take Relay & Co-Star Contrast
For continuous street/path beats (4 × `8s` shots, `~30–34s` total):
- **Single Lighting & Path Lock**: Anchor all keyframes to the same street angle, sunlight direction, and pavement/wall texture so cuts disappear.
- **Co-Star Separation**: When introducing a second recurring character (e.g., an energetic sporty friend arriving by longboard), assign sharply contrasting hair and jacket silhouettes (e.g., high wavy ponytail + espresso workwear jacket vs. chin-length layered short hair + mint-green/off-white windbreaker) to prevent identity bleed.
- **Whip-Pan Handoff**: End the reveal beat with a fast horizontal camera whip (`whip_right` or `whip_left`) timed to an approaching Foley cue (`skateboard_stop`) to hide the cut onto the co-star.
