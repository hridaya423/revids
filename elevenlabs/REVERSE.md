# How this film is rebuilt

Source: https://x.com/ElevenLabs/status/2107503346504634463 (1920x1080, 60 fps, 4,029 frames, 67.15 s).

`index.html` is a HyperFrames composition with one canvas. On each seek, `js/main.js` turns the time into a frame number and the matching scene file (`js/s01.js` to `js/s11.js`) draws that frame.

## Drawn by code

- Every panel, chat, label, icon, cursor, typed line and transition.
- The curved ring grid (`js/grid-data.js`), traced from the source.
- The letter globe at the end: latitude rings spelling ELEVENAGENT, fitted to the source's size, spin and perspective.
- Film grain, generated to match the source's strength and grain size.

## Taken from the source's pixels

- Photos and avatars are stills cropped from the video.
- Moving gradients are small colour samples baked from the video (`assets/sNN/*.webp`) and scaled up when drawn.
- The headline type is traced as vector outlines, because the original typeface was not available. Interface text is live Inter and Geist Mono.
- The soundtrack is the original audio, copied without re-encoding into `assets/soundtrack.m4a`.

## Measured against the original

Mean difference over all 4,029 frames, at half size: 1.50 out of 255. The worst frame is 3420, at 6.56.

Known differences:

- 1256-1390 (wall of calls, flip to dark): some edges and photos are about 1 px off, some dark grid lines are a few px off, and their glow is missing.
- 1791-1960: a few faint letters at the edges of the black tile are wrong or missing.
- 3410-3458 (blue ChatGPT card): the grain matches in strength, not speck for speck.
- Some typed text runs a few characters ahead of or behind the original.

## Editing and rendering

The scene files hold keyframes measured from the video. The scripts that generated them are not in this folder, so edit `js/` directly. `tools/` has the measuring and comparison scripts; they expect the original at `ref/src.mp4` and its frames in `ref/f/`.

Render at 60 fps. The first script in `index.html` sets the seek grid to 60 fps. Without it, Strobe 0.1.0 repeats every second frame.
