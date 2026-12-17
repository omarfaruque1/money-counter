# Style card: dark documentary explainer

**Reference:** your uploaded clip (1080 x 616, 81 s). I studied the first 60 s.
**This example:** "The AI race" (OpenAI / ChatGPT, Anthropic / Claude, GPUs) using free Wikimedia Commons photos. See CREDITS.md.
**In one line:** a fast, dark, premium mini-documentary where the words drive the edit: captions pop in one word at a time, and the key words slam in huge.

## Palette
| Role | Hex | Notes |
|---|---|---|
| Background | `#0A0B12` | near-black navy, never pure black |
| Type | `#F4F4F2` | warm white, always with a soft white glow |
| Accent gradient | `#6A7FD6` → `#E15EB3` → `#F9A363` | blue → pink → orange, used only on the chapter bar |
| Light sections | `#EEEEEA` | paper-white collage moments (photos pinned on a wall) |

## Type
- **Captions:** clean grotesque at regular weight (closest match: **Inter 400**), sentence case, about 4–5% of frame height, with a soft glow.
- **Slam words:** the same family at heavy weight (Inter 800), 40–70% of frame height, tight tracking. Sometimes condensed or stretched tall.
- **Chapter titles:** small mono-style caps with very wide tracking (closest match: **IBM Plex Mono**, ~0.55 em).
- **Stacked talking-head type:** right-aligned bold block with tight leading, plus tiny words tucked above or below ("a / **fighter** / jet").

## Rhythm
- About 60 shot changes a minute: a new visual roughly every second, cut on the voice.
- Mostly hard cuts. A few soft dissolves and mosaic glitch transitions.
- Captions: one word every **0.17 s** (5 frames at 30 fps), each popping in over about 2 frames.

## Layout
- Caption words sit in **fixed slots spread across the full width** (left edge to right edge), not in a centered block.
- Cards: top ~6% from the top, ~76% of the frame tall, corner radius ~2% of the height, with 3 small slots for caption words underneath (left / center / right).
- Lots of empty dark space. One idea on screen at a time.

## Signature moves
1. **Spread word-by-word captions → slam word.** The words pop in across the width, then the key word hits: **pixel mosaic (2 frames) → stretched tall (~1.75x, 3 frames) → settles over ~0.33 s** with an expo ease-out.
2. **Gradient chapter bar.** A small square appears, grows into a ~440 px glowing gradient bar (~0.2 s, expo out), then slides right and shrinks to an orange chip (~0.45 s), uncovering wide-spaced caps that **decode from scrambled letters**, left to right.
3. **Card split.** One wide rounded media card rises from below (~0.45 s, expo out), then splits into 2, then 3, each new card rising in. A big title types in letter by letter inside each card (0.06 s per letter), and the caption words fill the slots under the cards.

Also seen: cut-out subjects with a coloured outline, text placed behind the subject, name lower-thirds in small white boxes, a white collage of pinned photos, and a glowing number line ("$2 billion").

## What the example couldn't copy
- Real footage, cut-outs and text-behind-subject need the creator's own footage. The example uses stand-in panels.
- The fonts are close matches (Inter, IBM Plex Mono), not the originals.
