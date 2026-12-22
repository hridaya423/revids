# How the rebuild works

## Files

| Frames | File |
|---|---|
| 1-168 | `js/scenes-a.js` (button, chart, logo) |
| dashboard shots | `js/dashboard.js`, `js/scenes-b.js` |
| card cloud | `js/cloud.js`, `js/cloud-data.js` |
| collage | `js/collage.js` |
| 169-170, 303-357, 455-617 | `js/scenes-c.js`, `js/backdrop-data.js` |
| shared | `js/kit.js` (drawing), `js/fx.js` (WebGL2 effects), `js/main.js` (frame clock) |

The button is modelled and rendered in Blender from `blender/`, then stored in `assets/button/`.

## What comes from the original's pixels

- `assets/cards.webp` and `assets/collage.webp`: social card pictures cropped from the original. Code places and animates them. They are stills; some cards in the original play video. Used in frames 167-168 and 292-302 (collage) and 358-454 (cloud).
- `assets/flashA.webp`, `flashB.webp`: blurred black and white backgrounds stitched from frames 346-349 and 352-355, with number, curve and labels removed. `flashB.webp` is reused in frames 166, 169 and 170.
- `assets/flashC.webp`: the one-frame colour collage at 326, with curve and label removed.
- `js/backdrop-data.js`: 64x36 colour grids for the dark blurred backdrops, and traced curve paths.
- Frame 328 is a vector tracing.
- `blender/light.npz`: button lighting fitted to the original's reflections.
- `assets/soundtrack.m4a`: the original soundtrack.

Fonts are Geist, Inter and Inter Tight, chosen as close matches.

## Rendering

Render with Strobe at 24 fps on the Windows PC. When packing on macOS, set `COPYFILE_DISABLE=1` and pass `--no-xattrs` to `tar`; the hidden `._` files stop Strobe.

HyperFrames 0.8.216 rounds seek times down to a 1/30 s grid, which makes 24 fps drawings one frame late. The `+ 0.61` in `js/main.js` corrects this.
