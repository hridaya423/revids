# How this replica is built

Source: the 72-second film at https://x.com/AnthropicAI/status/2123431689934291083 (1920×1080, 25 fps, 1,800 frames). The project folder is for local use. It reproduces Anthropic's film, logo and partner logos, so don't publish it as your own.

Two canvases sit over ordinary HyperFrames `<video>` clips. `#film` draws the scenes. `#type` draws the white lettering and is blended as added light (`plus-lighter`), which is how the original behaves over pale footage.

## Drawn in code

| File | What it holds |
|---|---|
| `js/type.js` | Type engine: letter spacing, weight, tilt, ragged ink edge, softness |
| `js/alphabet.js` | One outline per letter for the serif and the monospaced label face |
| `js/cues.js` | Every word as a plain string, with its position, size, light and softness over time. Also the floating braille alphabet and its camera move |
| `js/labels.js` | The 30 montage labels, as names and times |
| `js/logo.js` | The wordmark as hand-written geometry, the shapes that replace its letters, the reveal order, and the camera push through the backslash |
| `js/robot.js` | The welding robot scene: rectangles, dot rails, bugs, sparks |
| `js/film.js` | Scene drawing, montage camera moves, dissolves, grain |

To change a word, edit its `text` in `cues.js`. Available serif characters: `? C D E G H M P R S T W A a b c d e f g h i k l m n o p r s t u v w y z ’ , .`

## Taken from the original

- Live-action and moving macro shots: 42 clips, with the lettering removed by an inpainting model.
- Images: 19 montage stills, two paper scans, the star field.
- The soundtrack.
- Letter shapes. No open font matched, so each letter was averaged from the film's own lettering. The 23 partner marks are outlines traced from the film.
- Nine frames of "second?" bent through moving glass (264–267, 270–274), kept as measured outlines in `js/refracted.js`.
- Measured data: LED brightness per frame (`led.js`), and small colour grids for slow light changes (`paper.js`, `space.js`, `montage.js`).

## Known differences

- Torn ink edges and film grain have the same character but a different random pattern.
- "second?" at 254–255 has broken, jagged edges in the original; here it is whole.
- LED blobs are smoother than the filmed ones, mostly at 217–221.

Per-shot numbers are in `renders/diff.txt`. `tools/` keeps the measuring scripts for reference. They expect working files from the original session and won't run from this folder alone.
