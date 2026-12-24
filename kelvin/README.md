# Kelvin · Make yours.

[![Kelvin wordmark on paper](renders/poster.jpg)](renders/kelvin.mp4)

[Watch the film](renders/kelvin.mp4) · [Shot list and credits](CREDITS.md) · [Anthropic reference](https://x.com/AnthropicAI/status/2123431689934291083)

A 72-second film about what you can build with a circuit board. It adapts the [Anthropic IPO reconstruction](../anthropicipo) for Kelvin. The MP4 is 1920 × 1080 at 25 fps with stereo AAC.

## Preview

Run these commands in `kelvin/` with Node 24.

```sh
npm ci
npm run preview
```

The [HyperFrames composition](index.html) loads local images, fonts, vector outlines and audio. It draws the type, lighting and transitions in WebGL and Canvas. All the Blender shots are already rendered. The composition never reads the finished MP4.

## Inside the film

| Time | Shot | Source |
| --- | --- | --- |
| 0:00 | The cursor types the Kelvin mark | [Bookends](js/bookends.js) and [SVG](assets/brand/kelvin.svg) |
| 0:07 | “Unroutable?” assembles letter by letter | [Letter paths](assets/lead.js) and [type](js/words.js) |
| 0:08 | A pulse expands across a hexagonal light array, then a beam scans the board | [Light field](js/pulse.js) and [inspection camera](blender/studio/check.py) |
| 0:17 | A neural implant opens and its electrode threads become a sound wave | [Blender model](blender/studio/link.py), [camera projection](tools/electrodes.py) and [wave](js/scenes.js) |
| 0:24 | A pixel astronaut repairs a rover | [Pixel animation](js/rover.js) |
| 0:31 | A capacitor passes in front of “Fit a lab” | [Capacitor bank](blender/studio/bank.py) and [foreground masks](assets/print/caps-matte) |
| 0:37 | The camera orbits Earth | [Earth shader](js/orbit.js) |
| 0:59 | A camera board becomes an illustration on paper | [Camera moves](blender/studio/shots.py) and [illustrations](js/vignettes.js) |

[Shot settings](js/shots.js) map the original 65 edit points to the final images. The [questions](design/questions.json) and [cut list](design/original.json) are used by the verification script. Frames start at zero. The [credits](CREDITS.md) link to all 11 editable Blender scenes.

## Render

The production build uses Strobe on Windows with Git Bash, Chrome, FFmpeg and Node 24. The first command checks the composition, renders all 1,800 frames and copies the original audio into `work/master.mp4`. The second makes the smaller repository copy.

```sh
bash tools/render.sh
bash tools/export.sh
```

To check the repository movie, install Python 3.11 or later with NumPy, Pillow and OpenCV. The [checker](tools/check.py) verifies frame timing, repeated frames, audio packets and the opening and closing marks.

```sh
mkdir -p work
python tools/check.py renders/kelvin.mp4 work/report.json
```

The [repository licence](../LICENSE) covers the code. See [credits](CREDITS.md) for the media, artwork and typefaces.
