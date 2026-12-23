// Static assets answer Range requests with the whole file, which breaks seeking and iOS playback.
// The edge cache does honour Range, so videos are served through it.
export default {
  async fetch(request, env) {
    const range = request.headers.get('Range');
    if (request.method !== 'GET' || !range) return env.ASSETS.fetch(request);

    const key = new URL(request.url);
    key.search = env.VERSION.id;
    const ranged = new Request(key, {headers: {Range: range}});
    const hit = await caches.default.match(ranged);
    if (hit) return hit;

    const asset = await env.ASSETS.fetch(new Request(request.url));
    if (!asset.ok) return asset;
    const headers = new Headers(asset.headers);
    headers.set('Accept-Ranges', 'bytes');
    headers.set('Cache-Control', 'public, max-age=3600');
    const body = await asset.arrayBuffer();
    await caches.default.put(new Request(key), new Response(body, {headers}));

    const [, from, to] = /^bytes=(\d*)-(\d*)$/.exec(range) ?? [];
    if (!from && !to) return new Response(body, {headers});
    const size = body.byteLength;
    const start = from ? +from : Math.max(0, size - +to);
    const end = from && to ? Math.min(+to, size - 1) : size - 1;
    if (start > end) return new Response(null, {status: 416, headers: {'Content-Range': `bytes */${size}`}});
    headers.set('Content-Range', `bytes ${start}-${end}/${size}`);
    headers.set('Content-Length', String(end - start + 1));
    return new Response(body.slice(start, end + 1), {status: 206, headers});
  },
};
