# How this film was rebuilt

Source: https://x.com/benjitaylor/status/2120590804695589251 (79.1 s, 2373 frames, 30 fps, 1920x1080).

| Part | How it is made here |
|---|---|
| Layout, UI, charts, text, camera moves | SVG drawn by code. Positions come from tracks measured on every source frame. |
| Bots, icons, cursors | Vector outlines traced from the film, one per frame where the shape changes. |
| Film typeface | `assets/fonts/BotSans.otf`, a font traced from the film's own letters. "good catch, yes" is a traced path. |
| Other type | Roboto, Merriweather, Lato, Inter, SF Pro. |
| People on the call, headphone shots, product photos, avatars, ads | Cropped and cleaned from the source film. They are not regenerated. |
| Sound | The source film's own soundtrack. |

`index.html` mounts 32 scenes from `compositions/`. Each scene is written by a script in `tools/s_*.py`, so change the script and run it, then `tools/pack.py` and `tools/mkindex.py`. A direct edit to a scene file is lost at the next run.

- `tools/render.sh` renders on the Windows PC with Strobe and copies the MP4 to `renders/`.
- `tools/filmdiff.py renders/grok-bot.mp4` compares every frame with the source.
- `tools/worst.sh 640 <frames>` makes a sheet: source, rebuild, difference x4.

`ref` links to a temporary folder holding the source frames and measurements. The film plays and renders without it; the scripts in `tools/` need it. To rebuild it, save the original video as `source/original.mp4` (it is not in this repo), then run:

```sh
rm -f ref; mkdir -p ref/f ref/m; cp -R source/t source/b source/z ref/; cp source/original.mp4 ref/hq.mp4
ffmpeg -i ref/hq.mp4 -start_number 0 ref/f/%04d.png
```
