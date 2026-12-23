/** `version` is a hash of the video, so a replaced film never mixes with cached parts of the old one. */
type Timing = {fps: number; frames: number; version: string};

type Film = {
  slug: string;
  /** Where the project sits in the repo. */
  folder: string;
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
    slug: 'anthropic', folder: 'anthropicipo', title: 'What we make of this moment', author: 'Anthropic', handle: 'AnthropicAI',
    original: 'https://x.com/AnthropicAI/status/2123431689934291083',
    made: [
      {label: 'Drawn in code', value: 'All lettering, the logo, LED wall, pixel robot, end card, and the camera moves on stills'},
      {label: 'From the original', value: 'The live-action footage in 975 of 1,800 frames, the still photos, paper and star textures, letter and partner logo shapes, and the soundtrack'},
    ],
  },
  {
    slug: 'contentrewards', folder: 'contentrewards', title: 'Content Rewards', author: 'GNN', handle: 'vfxgnn',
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
