# What is code and what comes from the video

The original changes picture 30 times a second, so it has 545 drawings. Frame numbers below count those drawings from 1. The render runs at 60 fps like the original and shows each drawing twice.

## Drawn in code

| Frames | Scene | How |
|---|---|---|
| 1-19 | "In 2026" on paper | Geist type through a fitted curved-screen warp, rolling digit, symbol mesh |
| 39, 45-94, 96 | Eight website prompts | Rebuilt interfaces, measured lens, focus that softens away from the typed line, curved scanlines, per-site lighting |
| 99-167 | "Thousands of products are built every day." | Type, trackers, dashed arcs; each card has its own warp |
| 181-459 | Captions over the picture | Geist type and its typing rhythm, with weight, letter positions and softness fitted to the original |

## Drawn in code from data measured on the video

| Frames | Data | File |
|---|---|---|
| 38-44, 95-107, 128-134, 181-226, 294-352, 391-407 | One symbol, colour and brightness per grid cell | `assets/cells/` |
| 20-37 | Outlines for the white, red and green inks | `js/shapes-data.js` |
| 168-180 | Outlines of "BUT" and its overlays | `js/eye-data.js` |
| 223-293, 316-325, 351, 354-390, 456-545 | Outlines plus a 160x90 colour field per frame | `js/shapes-data.js`, `assets/fields.webp` |

Within the cell ranges, some single frames use another method.

## Pictures taken from the video

| Frames | Picture | File |
|---|---|---|
| 39, 64-66, 89-91 | Sky and flowers behind one prompt | `assets/sky.webp` |
| 129-167 | 15 website cards, flattened | `assets/wall/` |
| 200-214 (11 frames) | Eye close-ups | `assets/eye/` |
| 237-262 | 13 profile cards | `assets/cards/` |
| 408-459 | 12 posts | `assets/cards/` |
| 461, 495-524 | Logo backgrounds | `assets/cards/461.webp`, `assets/cards/510.webp` |
| All | Soundtrack | `assets/soundtrack.m4a` |

## How close it is

Compared with the original MP4 at half resolution over all 1,090 frames:

- The average difference is 2.9 out of 255 per colour value. The median frame is 2.1.
- The audio lines up with 0 ms of lag.
- 16 of the 545 drawings differ by more than 10, all of them symbol grids (38-41, 97-107, 128-134). The symbols match there. The thin lines differ by less than a pixel, and the original's compression noise is not reproduced.

The original's fonts are unknown. Geist, Inter, Arimo and Source Serif are the closest matches.
