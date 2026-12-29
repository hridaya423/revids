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
  /** Set when the film follows the original's cut with its own content. */
  adaptation?: boolean;
  /** What each part is made from. */
  made: {label: string; value: string}[];
};

export type Clone = Film & {timing: Timing};

export const REPO = 'https://github.com/hridaya423/revids';

const films: Film[] = [
  {
    slug: 'grokbot', folder: 'grokbot', title: 'Grok Bot 1.0', author: 'Benji Taylor', handle: 'benjitaylor',
    original: 'https://x.com/benjitaylor/status/2120590804695589251',
    made: [
      {label: 'Drawn in code', value: 'Layout, text, charts, bots, cursors and camera moves'},
      {label: 'From the original', value: 'The people on the call, product photos, headphone shots, avatars, ads and the soundtrack'},
    ],
  },
  {
    slug: 'anthropic', folder: 'anthropicipo', title: 'What we make of this moment', author: 'Anthropic', handle: 'AnthropicAI',
    original: 'https://x.com/AnthropicAI/status/2123431689934291083',
    made: [
      {label: 'Drawn in code', value: 'All lettering, the logo, LED wall, pixel robot, end card, and the camera moves on stills'},
      {label: 'From the original', value: 'The live-action footage in 975 of 1,800 frames, the still photos, paper and star textures, letter and partner logo shapes, and the soundtrack'},
    ],
  },
  {
    slug: 'kelvin', folder: 'kelvin', title: 'Kelvin: Make yours.', author: 'Anthropic', handle: 'AnthropicAI', adaptation: true,
    original: 'https://x.com/AnthropicAI/status/2123431689934291083',
    made: [
      {label: 'Drawn in code', value: 'Type, lighting and transitions, the light array, pixel astronaut, Earth and illustrations'},
      {label: 'Made in Blender', value: 'The neural implant, capacitors and circuit board shots'},
      {label: 'Footage', value: 'Stock and NASA clips, credited in the repo'},
      {label: 'From the original', value: 'The cut, the lettering of the opening questions, two paper scans and the soundtrack'},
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
  {
    slug: 'creativeagain', folder: 'creativeagain', title: 'Make animations creative again', author: 'Filippo Carnevale', handle: 'filippocarnvl',
    original: 'https://x.com/filippocarnvl/status/2125222261334450371',
    made: [
      {label: 'Drawn in code', value: 'Type, the eight website prompts, symbol grids, the curved-screen lens and scanlines'},
      {label: 'Traced from the original', value: 'The dot-matrix and wireframe scenes, as vector outlines'},
      {label: 'From the original', value: 'Website cards, profile cards, posts, a few eye close-ups and the soundtrack'},
    ],
  },
  {
    slug: 'airwallex', folder: 'airwallex', title: 'Airwallex T:0', author: 'Mark Vassilevskiy', handle: 'MarkKnd',
    original: 'https://x.com/MarkKnd/status/2108887186452238575',
    made: [
      {label: 'Drawn in code', value: 'Lettering, logos, brush strokes and pixel shapes, as moving vector drawings'},
      {label: 'From the original', value: 'The orange cloud, the textures inside four pixel shapes and the soundtrack'},
    ],
  },
  {
    slug: 'elevenlabs', folder: 'elevenlabs', title: 'ElevenAgents Architect', author: 'ElevenLabs', handle: 'ElevenLabs',
    original: 'https://x.com/ElevenLabs/status/2107503346504634463',
    made: [
      {label: 'Drawn in code', value: 'Panels, chats, labels, transitions, the ring grid and the letter globe'},
      {label: 'From the original', value: 'Photos, avatars, colour samples for the moving gradients and the soundtrack'},
    ],
  },
  {
    slug: 'velotile', folder: 'velotile', title: 'Velotile', author: 'Kirtan Limbani', handle: 'kirtanlb',
    original: 'https://x.com/kirtanlb/status/2069452123524514243',
    made: [
      {label: 'Drawn in code', value: 'Text, the route, search pill, glass rings, dot mosaic and logo'},
      {label: 'From the original', value: 'Photos, the garage and map stills, the colours sampled for the mosaics and the soundtrack'},
    ],
  },
  {
    slug: '32bits', folder: '32bits', title: '2026 Creative Reel', author: '32BITS', handle: '32Bitsxz',
    original: 'https://x.com/32Bitsxz/status/2136178206147281390',
    made: [
      {label: 'Drawn in code', value: 'Text, panels, paper cut-outs, maps, bubbles, the planet, the notebook and transitions'},
      {label: 'Made in Blender', value: 'The room, lily, flower field, sky, plants, statue, app tiles and coin'},
      {label: 'Public-domain art', value: 'The opening portrait, reaching hands, doves and cracked eye, credited in the repo'},
      {label: 'From the original', value: 'Characters, client thumbnails, faces, some paintings and the soundtrack'},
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

export const credit = (clone: Clone) => `${clone.adaptation ? 'adapted from' : 'by'} ${clone.author}`;

export const media = (path: string) => `${import.meta.env.BASE_URL}media/${path}`;
