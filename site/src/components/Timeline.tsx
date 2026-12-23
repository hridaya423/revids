import {type PointerEvent, type Ref, useEffect, useImperativeHandle, useRef} from 'react';
import {media} from '../clones';

export type TimelineHandle = {show: (frame: number) => void};
type Props = {ref: Ref<TimelineHandle>; slug: string; frames: number; onSeek: (frame: number) => void; onStep: (by: number) => void};

const SAMPLES = 60;

/** The scrubber: the original's frames over the recreation's. */
export function Timeline({ref, slug, frames, onSeek, onStep}: Props) {
  const root = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const tip = useRef<HTMLSpanElement>(null);
  const last = frames - 1;

  useImperativeHandle(ref, () => ({
    show(frame) {
      root.current!.style.setProperty('--at', String(frame / last));
      root.current!.setAttribute('aria-valuenow', String(frame + 1));
      root.current!.setAttribute('aria-valuetext', `Frame ${frame + 1} of ${frames}`);
    },
  }), [frames, last]);

  useEffect(() => {
    const strip = new Image();
    const draw = () => {
      if (!strip.naturalWidth) return;
      const c = canvas.current!, dpr = devicePixelRatio, width = c.clientWidth, height = c.clientHeight, film = height / 2;
      const thumbs = Math.max(4, Math.round(width / (film * 16 / 9))), tw = width / thumbs;
      const sw = strip.naturalWidth / SAMPLES, sh = strip.naturalHeight / 2, crop = Math.min(sw, sh * tw / film);
      const ctx = c.getContext('2d')!;
      c.width = width * dpr; c.height = height * dpr;
      ctx.scale(dpr, dpr);
      for (let i = 0; i < thumbs; i++) {
        const pick = Math.floor((i + 0.5) / thumbs * SAMPLES);
        for (const row of [0, 1]) ctx.drawImage(strip, pick * sw + (sw - crop) / 2, row * sh, crop, sh, i * tw, row * film, tw + 0.5, film);
      }
    };
    strip.onload = draw;
    strip.src = media(`${slug}/strip.jpg`);
    const size = new ResizeObserver(draw);
    size.observe(root.current!);
    return () => { strip.onload = null; size.disconnect(); };
  }, [slug]);

  const point = (e: PointerEvent<HTMLDivElement>) => {
    const el = e.currentTarget, box = el.getBoundingClientRect();
    const at = Math.min(1, Math.max(0, (e.clientX - box.left) / box.width)), frame = Math.round(at * last);
    el.style.setProperty('--hover', String(at));
    const t = tip.current!;
    t.textContent = `Frame ${frame + 1}`;
    t.style.translate = `${Math.min(box.width - t.offsetWidth, Math.max(0, at * box.width - t.offsetWidth / 2))}px 0`;
    if (e.type === 'pointerdown') el.setPointerCapture(e.pointerId);
    if (el.hasPointerCapture(e.pointerId)) onSeek(frame);
  };

  return <div className="timeline-wrap">
    <div ref={root} className="timeline panel" role="slider" tabIndex={0} aria-label="Frame" aria-valuemin={1} aria-valuemax={frames} aria-valuenow={1}
      onPointerDown={point} onPointerMove={point}
      onKeyDown={e => {
        const by = {ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1, PageDown: -24, PageUp: 24}[e.key];
        if (by) onStep(by);
        else if (e.key === 'Home') onSeek(0);
        else if (e.key === 'End') onSeek(last);
        else return;
        e.preventDefault();
      }}>
      <canvas ref={canvas} className="track" aria-hidden/>
      <span className="ghost" aria-hidden/>
      <span className="playhead" aria-hidden/>
    </div>
    <span ref={tip} className="tip type-label-sm" aria-hidden/>
  </div>;
}
