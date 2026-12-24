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

    const {readable, writable} = new FixedLengthStream(end - start + 1);
    // Whole parts are piped without passing through JavaScript: copying them exceeds the CPU limit and cuts the video off.
    const send = async () => {
      for (let i = Math.floor(start / chunk); i * chunk <= end; i++) {
        const asset = await part(`.${i}`), offset = i * chunk;
        if (!asset.ok) throw new Error(`Missing ${url.pathname}.${i}`);
        if (start <= offset && end + 1 >= Math.min(offset + chunk, size)) {
          await asset.body.pipeTo(writable, {preventClose: true});
          continue;
        }
        const bytes = new Uint8Array(await asset.arrayBuffer());
        const writer = writable.getWriter();
        await writer.write(bytes.subarray(Math.max(0, start - offset), end + 1 - offset));
        writer.releaseLock();
      }
      await writable.close();
    };
    send().catch(error => writable.abort(error).catch(() => {}));
    return new Response(readable, init);
  },
};
