// Cloudflare caps a static asset at 25 MiB and answers Range requests with the whole file, which breaks
// seeking and iOS playback. tools/split-media.mjs cuts each video into parts; this serves any range of them.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (!url.pathname.endsWith('.mp4') || !['GET', 'HEAD'].includes(request.method)) return env.ASSETS.fetch(request);

    const part = name => env.ASSETS.fetch(new URL(url.pathname + name, url));
    const index = await part('.json');
    if (!index.ok) return index;
    const {size, chunk} = await index.json();
    const headers = new Headers({'Content-Type': 'video/mp4', 'Accept-Ranges': 'bytes', 'Cache-Control': 'public, max-age=3600'});

    const [, from, to] = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('Range') ?? '') ?? [];
    const ranged = !!(from || to);
    const start = from ? +from : to ? Math.max(0, size - +to) : 0;
    const end = from && to ? Math.min(+to, size - 1) : size - 1;
    if (start > end) return new Response(null, {status: 416, headers: {'Content-Range': `bytes */${size}`}});
    if (ranged) headers.set('Content-Range', `bytes ${start}-${end}/${size}`);
    const init = {status: ranged ? 206 : 200, headers};
    if (request.method === 'HEAD') {
      headers.set('Content-Length', String(end - start + 1));
      return new Response(null, init);
    }

    let at = start;
    const body = new ReadableStream({
      type: 'bytes',
      async pull(controller) {
        const i = Math.floor(at / chunk), offset = i * chunk;
        const asset = await part(`.${i}`);
        if (!asset.ok) throw new Error(`Missing ${url.pathname}.${i}`);
        const stop = Math.min(end + 1, offset + chunk);
        controller.enqueue(new Uint8Array(await asset.arrayBuffer()).slice(at - offset, stop - offset));
        at = stop;
        if (at > end) controller.close();
      },
    });
    const {readable, writable} = new FixedLengthStream(end - start + 1);
    body.pipeTo(writable).catch(() => {});
    return new Response(readable, init);
  },
};
