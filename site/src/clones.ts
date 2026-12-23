type Timing = {fps: number; frames: number};

type Film = {
  slug: string;
  title: string;
  author: string;
  handle: string;
  original: string;
  /** What each part is made from. */
  made: {label: string; value: string}[];
};

export type Clone = Film & {timing: Timing};

export const REPO = 'https://github.com/hridaya423/revids';

const films: Film[] = [
  {
    slug: 'contentrewards', title: 'Content Rewards', author: 'GNN', handle: 'vfxgnn',
    original: 'https://x.com/vfxgnn/status/2135144510955159714',
    made: [
      {label: 'Drawn in code', value: 'Text, charts, the dashboard, glitches and camera moves'},
      {label: 'Made in Blender', value: 'The red button'},
      {label: 'From the original', value: 'Card photos, a few collage backgrounds and the soundtrack'},
    ],
  },
];

/** Written by tools/add-clone.mjs. */
const timings = import.meta.glob<Timing>('./timing/*.json', {eager: true, import: 'default'});

export const clones: Clone[] = films.map(film => {
  const timing = timings[`./timing/${film.slug}.json`];
  if (!timing) throw new Error(`Run tools/add-clone.mjs for ${film.slug}`);
  return {...film, timing};
});

export const media = (path: string) => `${import.meta.env.BASE_URL}media/${path}`;
