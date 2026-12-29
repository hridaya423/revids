# How this reel was rebuilt

Source: https://x.com/32Bitsxz/status/2136178206147281390 (1280x720, 12 fps, 366 frames, 30.5 s).
The rebuild is one 1920x1080 canvas in HyperFrames. Every scene in `js/scenes/` is a pure function of the frame number, so the same frame always draws the same picture. `js/main.js` listens for `hf-seek`; `js/kit.js` holds the shared drawing, shader and perspective helpers.

| Frames | File | What happens |
|---|---|---|
| 1-19 | `01-paintings.js` | paintings |
| 20-41 | `02-field.js` | field |
| 42-92 | `03-clients.js` | clients |
| 93-115 | `04-editor.js` | editor boxes, bubbles, lime brush |
| 116-127 | `05-tunnel.js` | square tunnel and fan |
| 128-143 | `06-found.js` | found |
| 144-165 | `07-title.js` | title |
| 166-189 | `08-room.js` | room |
| 190-222 | `09-typing.js` | typing card, foliage, break-up |
| 214-250 | `10-planet.js` | planet, phone, video card |
| 251-275 | `11-move.js` | move |
| 276-366 | `12-desk.js`, `12-desk-ink.js` | desk, notebook, ribbons, end card |

## Drawn in code
Layouts, type, interface panels, gradients, halftones, bubbles, tunnel, planet, phone, particles, notebook pages, ribbons, light, camera moves and transitions. Also the paper bird, paper people, globe, torn paper, newspaper, simple avatars, icon tiles, boar, crate, pencil storyboards, maps and the river valley card. Map borders: Natural Earth, public domain.

## Rendered in Blender (`blender/`)
The room, desk, lily and pot (`room*.py`), flower field, sky and foreground flower (`field_*.py`), plant collage (`leaves*.py`), statue head (`david.py`, from a public museum scan), Pr and Ae tiles and coin (`typing_*.py`).

## From public-domain and CC0 originals
The opening portrait and close-ups, reaching hands, doves, cracked eye, green picture cards and the musical angel. Every source and licence is in `ASSET-SOURCES.md`. The dollar note is a public Wikimedia scan.

## Still copied from the video
- Characters, client thumbnails and faces: most of `assets/clients`, `assets/title`, the portraits in `assets/desk`, `assets/typing` and `assets/planet`, and `girl`, `robo`, `people` and `thumbs` in `assets/field`.
- Paintings with no original found: `angel`, `angel72`, `angelA`, `angelB`, `cherubs`, `putto` and `hands84` in `assets/paintings`; `angel` and `angel_wide` in `assets/move`; `disc_angel`, `disc_cat` and `disc_roses` in `assets/clients`.
- Other pictures: `land`, `disc_fire` and `disc_jester` in `assets/clients`, `dove` in `assets/found`.
- The soundtrack.

## Measured from the video
Positions, colours, outlines, handwriting strokes and hole shapes are number tables traced from the source frames, so the timing follows the original frame by frame.

## Rendering
Rendered with HyperFrames 0.8.216. Each Blender script in `blender/` writes one group of pictures in `assets/`; `field_measure.py` and `leaves_motion.py` read extracted source frames, which are not in this repo.
