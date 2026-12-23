# revids site

One page that plays each original beside its recreation, frame for frame. Built with React and [Glaze](https://design.how/systems/glaze).

```sh
npm install
npm run dev
```

## Add a finished film

1. Add its entry to `src/clones.ts`.
2. Run the script with both videos. They need the same frame rate and frame count.

```sh
node tools/add-clone.mjs <slug> <original.mp4> <recreation.mp4> [poster seconds]
```

It stacks both films into one video, checks that every pair of frames still matches, and stops if one is misaligned. Needs `ffmpeg`.

## Deploy

`npm run deploy` publishes to [revids.hridya.tech](https://revids.hridya.tech) on Cloudflare Workers.
