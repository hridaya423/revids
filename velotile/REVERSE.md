# How the film is built

Source: https://x.com/kirtanlb/status/2069452123524514243 (1280x720, 30 fps, 603 frames). Frame n sits at (n - 1) / 30 s.

| Frames | Scene | Made from |
| --- | --- | --- |
| 1-56 | Glow, arrow, typed prompt, code snippets | CSS, SVG, text |
| 57-73 | Dot mosaic | Canvas dots; positions and colours sampled from the source (`js/dots-data.js`) |
| 74-83 | Pixel map | Small colour grids sampled from the source (`assets/mosaic`) |
| 84-97 | Map card over clouds | Two stills recovered from the source |
| 98-181 | Garage, route, search pill, glass rings | Garage still; everything over it is code |
| 182-267 | AND NOBODY KNOWS IT, photo strip | Text and squares in code; photos recovered |
| 268-303 | who won didn't just | Text |
| 304-400 | Collage, THEY MADE THE WORLD | Photos recovered, with overlaid text averaged out; text in code |
| 401-603 | Believe, Sell your story, logo | CSS, SVG, text |

## Editing
- `index.html` is generated. Edit `tools/build-html.py` and `tools/style.css`, then run `python3 tools/build-html.py`.
- Motion is in `js/film.js`; measured per-frame positions are in `js/motion-data.js`. Both were corrected by hand after generation, so do not regenerate them from `tools/gen.py`.
- `tools/recolor.py` has already been applied. Running it again would shift every colour.
- Clip starts are rounded down. A start rounded up past its frame time renders that frame black.
- The source has no colour tag. Decode it as BT.709, as players do; ffmpeg assumes BT.601.
- The measuring scripts in `tools/` expect extracted source frames in a working folder and are kept as a record.

## Fonts

Text is set in Apple's SF Pro, whose licence does not allow redistribution, so the file is not in this repo. Get it from https://developer.apple.com/fonts/ and either install it or save the variable font as `assets/fonts/SFDisplay.ttf`. Without it the text falls back to another font and shifts. Source Code Pro is under the SIL Open Font License.
