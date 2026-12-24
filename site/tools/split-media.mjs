// Cuts every video in dist/ into parts that fit Cloudflare's asset limit. worker.js joins them again.
import {glob, readFile, rm, writeFile} from 'node:fs/promises';

// A request may read 50 parts, so this allows videos up to 100 MB.
const chunk = 2 * 1024 * 1024;
for await (const file of glob('dist/media/**/*.mp4')) {
  const data = await readFile(file);
  for (let i = 0; i * chunk < data.length; i++) await writeFile(`${file}.${i}`, data.subarray(i * chunk, (i + 1) * chunk));
  await writeFile(`${file}.json`, JSON.stringify({size: data.length, chunk}));
  await rm(file);
}
