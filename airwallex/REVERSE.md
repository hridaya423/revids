# How this replica is made

Source: https://x.com/MarkKnd/status/2108887186452238575 (1920x1080, 25 fps, 805 frames, 32.2 s).

- `index.html` mounts 17 scenes from `compositions/` and one audio track. `js/film.js` drives each scene's SVG from measured motion keys.
- **Lettering and logos** are vector outlines traced from the source frames, not live fonts. To change a word, replace its path.
- **Motion** is position and scale measured on every source frame, held per frame.
- **Brush strokes, pixel mosaics and a few small leftovers** are one vector drawing per frame.
- **Photographic parts** are images cropped from the source: the orange cloud (`assets/nebula/`) and the textures inside four pixel shapes (`assets/tex/`).
- **Sound** is the source's own audio track, copied without re-encoding into `assets/soundtrack.m4a`.
- Blender was not needed: the source has no 3D.

## Rebuild and render

`tools/` holds the measuring and building scripts. They need the source frames, which are not in the repo: put them in `tools/work/frames` as `0000.png` onwards, or set `FRAMES` to their folder. After changing a scene, `python3 tools/assemble.py` rewrites `index.html`.

Render at 25 fps: `strobe render . -o out.mp4 --fps 25`. The installed Strobe supports HyperFrames 0.8.216, so install that version in the render copy. That runtime snaps time to a 30 fps grid, so scenes start 34.5 ms early (`data-lead`) and `film.js` subtracts it. Without this, 11 cuts land a frame late.

`tools/compare.py render source` checks every frame and `tools/patches.py render source` finds the worst local mismatch.
