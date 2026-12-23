# How this replica is built

Source: the 72-second film at https://x.com/AnthropicAI/status/2123431689934291083 (1920×1080, 25 fps, 1,800 frames). It reproduces Anthropic's film, logo and partner logos, which belong to their owners. Anthropic did not make or endorse this version.

`js/film.js` draws one canvas per frame. Footage clips play underneath it as ordinary HyperFrames `<video>` clips.

## Drawn in code

- Logo sequence at both ends, every word, all 30 montage labels, the end card and the partner logos. These are vector outlines traced from the original, not live type, so the words can't be retyped by changing a string.
- The backslash opening into a window (frames 98–123).
- LED wall (202–223): a hex lattice with separate scale and barrel distortion for each colour.
- Pixel robot (624–661): circles and flat shapes.
- Montage camera moves, dissolves and the double exposure of the nebula at 1499. The final fade to paper (1511–1517) mixes in linear light, as the original does.
- Film grain.

## Taken from the original

- Live-action and moving macro shots: 41 clips with the lettering removed by an inpainting model. A 42nd clip holds the vial seen through the window.
- 19 montage stills, two paper textures and the star field, each averaged from many frames.
- Small colour grids that correct slow light changes.
- The soundtrack.

Dissolves that touch a moving montage shot are part of the footage clip.

## Known differences

- Grain has the same strength but not the same pattern. This is most of the remaining error on the satellite map (1195–1209) and the leaf (1058–1066).
- LED blobs are smoother than the filmed ones, mostly near the edges at 217–221.
- Frame 117 is missing a sliver of the letter C at the right edge.

Per-shot numbers are in `renders/diff.txt`. `tools/` keeps the measuring scripts for reference; they expect the working files from the original session and won't run from this folder alone.
