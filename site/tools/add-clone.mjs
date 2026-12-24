// node tools/add-clone.mjs <slug> <original.mp4> <recreation.mp4> [poster seconds]
// Builds public/media/<slug>/ and src/timing/<slug>.json.
import {execFile, spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';
import {promisify} from 'node:util';

const run = promisify(execFile);
const root = fileURLToPath(new URL('..', import.meta.url));
const [slug, original, recreation, posterAt = '5'] = process.argv.slice(2);
if (!recreation) throw new Error('Usage: add-clone.mjs <slug> <original.mp4> <recreation.mp4> [poster seconds]');

const W = 960, H = 540, SIZE = W * H * 3, SAMPLES = 60;
const out = `${root}public/media/${slug}`;
await mkdir(out, {recursive: true});
const ff = (...args) => run('ffmpeg', ['-v', 'error', '-y', ...args]);

const probe = async file => {
  const {stdout} = await run('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', file]);
  const [n, d] = stdout.trim().split('/').map(Number);
  return n / d;
};
const [fps, fpsB] = await Promise.all([probe(original), probe(recreation)]);
if (Math.abs(fps - fpsB) > 0.01) throw new Error(`Frame rates differ: ${fps} and ${fpsB}`);

async function* frames(file, crop = '') {
  const p = spawn('ffmpeg', ['-v', 'error', '-i', file, '-vf', `${crop}scale=${W}:${H}:flags=area:in_color_matrix=bt709:in_range=tv`, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], {stdio: ['ignore', 'pipe', 'inherit']});
  let parts = [], held = 0;
  for await (const chunk of p.stdout) {
    parts.push(chunk); held += chunk.length;
    if (held < SIZE) continue;
    let buf = Buffer.concat(parts), at = 0;
    for (; buf.length - at >= SIZE; at += SIZE) yield buf.subarray(at, at + SIZE);
    parts = [buf.subarray(at)]; held = parts[0].length;
  }
}

const distance = (x, y) => {
  let sum = 0;
  for (let i = 0; i < SIZE; i++) sum += Math.abs(x[i] - y[i]);
  return sum / SIZE;
};

/** Each frame of one half must look like its own source frame. Matching a neighbour twice as well means a shift, not compression.
 * The 2 levels of slack are for blank frames, where the encoder can flatten a small brightness step. */
async function verify(file, crop, source) {
  const half = frames(file, crop), src = frames(source);
  let before, own = (await src.next()).value, after = (await src.next()).value, n = 0;
  for await (const frame of half) {
    if (!own) throw new Error(`${file} has more frames than ${source}`);
    n++;
    const error = distance(frame, own);
    if ([before, after].some(near => near && 2 * distance(frame, near) + 2 < error)) throw new Error(`${file} is misaligned at frame ${n}`);
    [before, own, after] = [own, after, (await src.next()).value];
  }
  if (own) throw new Error(`${file} ends after ${n} frames, before ${source}`);
  return n;
}

// Some originals carry no colour tag, and ffmpeg would then guess and shift their colours.
const BT709 = 'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709';
const pair = (h, crf, rate, audio) => ff('-i', original, '-i', recreation,
  '-filter_complex', [0, 1].map(i => `[${i}:v]${BT709},settb=1/90000,setpts=N/${fps}/TB,scale=${h * 16 / 9}:${h}[s${i}];`).join('') + `[s0][s1]vstack=shortest=1,format=yuv420p,fps=${fps}[v]`,
  '-map', '[v]', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'medium', '-crf', crf, '-maxrate', `${rate}M`, '-bufsize', `${rate * 2}M`, '-g', String(Math.round(fps)),
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', audio, '-movflags', '+faststart', `${out}/pair-${h}.mp4`);

await Promise.all([pair(1080, '22', 8, '160k'), pair(540, '23', 3, '128k')]);
const counts = await Promise.all([540, 1080].flatMap(h => [
  verify(`${out}/pair-${h}.mp4`, 'crop=iw:ih/2:0:0,', original),
  verify(`${out}/pair-${h}.mp4`, 'crop=iw:ih/2:0:ih/2,', recreation),
]));
const total = counts[0];
const step = total / SAMPLES;
const picks = Array.from({length: SAMPLES}, (_, i) => `eq(n\\,${Math.floor((i + 0.5) * step)})`).join('+');
await Promise.all([
  ff('-i', `${out}/pair-540.mp4`, '-vf', `select='${picks}',scale=192:216,tile=${SAMPLES}x1`, '-fps_mode', 'vfr', '-frames:v', '1', '-q:v', '5', `${out}/strip.jpg`),
  ff('-ss', posterAt, '-i', `${out}/pair-1080.mp4`, '-frames:v', '1', '-vf', 'scale=1280:-2', '-q:v', '4', `${out}/poster.jpg`),
]);
const version = createHash('sha256').update(await readFile(`${root}public/media/${slug}/pair-1080.mp4`)).digest('hex').slice(0, 8);
await writeFile(`${root}src/timing/${slug}.json`, JSON.stringify({fps, frames: total, version}));
console.log(`${slug}: ${total} frames at ${fps} fps, every pair aligned`);
