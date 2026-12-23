// node tools/add-clone.mjs <slug> <original.mp4> <recreation.mp4> [poster seconds]
// Builds public/media/<slug>/ and src/timing/<slug>.json.
import {execFile, spawn} from 'node:child_process';
import {mkdir, writeFile} from 'node:fs/promises';
import {promisify} from 'node:util';

const run = promisify(execFile);
const root = new URL('..', import.meta.url).pathname;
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
  const p = spawn('ffmpeg', ['-v', 'error', '-i', file, '-vf', `${crop}scale=${W}:${H}:flags=area`, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], {stdio: ['ignore', 'pipe', 'inherit']});
  let parts = [], held = 0;
  for await (const chunk of p.stdout) {
    parts.push(chunk); held += chunk.length;
    if (held < SIZE) continue;
    let buf = Buffer.concat(parts), at = 0;
    for (; buf.length - at >= SIZE; at += SIZE) yield buf.subarray(at, at + SIZE);
    parts = [buf.subarray(at)]; held = parts[0].length;
  }
}

async function measure(a, b) {
  const diff = [];
  for (;;) {
    const [x, y] = await Promise.all([a.next(), b.next()]);
    if (x.done || y.done) {
      if (x.done !== y.done) throw new Error(`Lengths differ after ${diff.length} frames`);
      return diff;
    }
    let sum = 0;
    for (let i = 0; i < SIZE; i++) sum += Math.abs(x.value[i] - y.value[i]);
    diff.push(Math.round(sum / SIZE * 100) / 100);
  }
}

const pair = (h, crf, rate, audio) => ff('-i', original, '-i', recreation,
  '-filter_complex', [0, 1].map(i => `[${i}:v]settb=1/90000,setpts=N/${fps}/TB,scale=${h * 16 / 9}:${h}[s${i}];`).join('') + `[s0][s1]vstack=shortest=1,format=yuv420p,fps=${fps}[v]`,
  '-map', '[v]', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'medium', '-crf', crf, '-maxrate', `${rate}M`, '-bufsize', `${rate * 2}M`, '-g', String(Math.round(fps)),
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', audio, '-movflags', '+faststart', `${out}/pair-${h}.mp4`);

const [diff] = await Promise.all([measure(frames(original), frames(recreation)), pair(1080, '22', 8, '160k'), pair(540, '23', 2.5, '128k')]);
// The page shows whatever the pair holds, so prove each half still carries the matching frame.
await Promise.all([540, 1080].map(async h => {
  const file = `${out}/pair-${h}.mp4`;
  const paired = await measure(frames(file, 'crop=iw:ih/2:0:0,'), frames(file, 'crop=iw:ih/2:0:ih/2,'));
  if (paired.length !== diff.length) throw new Error(`pair-${h} has ${paired.length} frames, expected ${diff.length}`);
  const off = paired.findIndex((d, i) => Math.abs(d - diff[i]) > 3);
  if (off >= 0) throw new Error(`pair-${h} is misaligned at frame ${off + 1}: ${paired[off]}, expected ${diff[off]}`);
}));
const step = diff.length / SAMPLES;
const picks = Array.from({length: SAMPLES}, (_, i) => `eq(n\\,${Math.floor((i + 0.5) * step)})`).join('+');
await Promise.all([
  ff('-i', `${out}/pair-540.mp4`, '-vf', `select='${picks}',scale=192:216,tile=${SAMPLES}x1`, '-fps_mode', 'vfr', '-frames:v', '1', '-q:v', '5', `${out}/strip.jpg`),
  ff('-ss', posterAt, '-i', `${out}/pair-1080.mp4`, '-frames:v', '1', '-vf', 'scale=1280:-2', '-q:v', '4', `${out}/poster.jpg`),
]);
await writeFile(`${root}src/timing/${slug}.json`, JSON.stringify({fps, frames: diff.length}));
const sorted = [...diff].sort((a, b) => a - b);
console.log(`${slug}: ${diff.length} frames, ${fps} fps, median ${sorted[diff.length >> 1]}, mean ${(diff.reduce((a, b) => a + b) / diff.length).toFixed(2)}, worst ${sorted.at(-1)}`);
