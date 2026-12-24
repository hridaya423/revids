import {type PointerEvent, useCallback, useEffect, useRef, useState} from 'react';
import {ChevronLeft, ChevronRight, Icon, Pause, Play, SoundOff, SoundOn} from '@/components/glaze/icon';
import {Button} from '@/components/glaze/ui/button';
import {Kbd} from '@/components/glaze/ui/kbd';
import {SegmentedControl, SegmentedControlItem} from '@/components/glaze/ui/segmented-control';
import {type Clone, credit, media} from '../clones';
import {Timeline, type TimelineHandle} from './Timeline';

const modes = {split: 'Side by side', wipe: 'Wipe'} as const;
type Mode = keyof typeof modes;
const modeKeys: Record<string, Mode> = {1: 'split', 2: 'wipe'};

const clamp = (v: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, v));

export function Player({clone}: {clone: Clone}) {
  const {fps, frames} = clone.timing;
  const last = frames - 1;
  const video = useRef<HTMLVideoElement>(null);
  const left = useRef<HTMLCanvasElement>(null);
  const right = useRef<HTMLCanvasElement>(null);
  const stage = useRef<HTMLDivElement>(null);
  const timeline = useRef<TimelineHandle>(null);
  const counter = useRef<HTMLElement>(null);
  const frame = useRef(0);
  const wantsPlay = useRef(false);
  const [mode, setMode] = useState<Mode>('split');
  const [playing, setPlaying] = useState(false);
  const [muted, setMuted] = useState(true);
  const [failed, setFailed] = useState(false);
  const [wipe, setWipe] = useState(50);
  const [wiping, setWiping] = useState(false);

  // Both films live in one stacked video. The element can move on between two draws, so each paint
  // captures one VideoFrame and takes both halves, and the frame number, from it.
  useEffect(() => {
    const v = video.current!;
    const contexts = [left, right].map(c => c.current!.getContext('2d', {alpha: false})!);
    let handle = 0;
    const paint = () => {
      if (v.readyState < HTMLMediaElement.HAVE_CURRENT_DATA) return;
      const still = new VideoFrame(v);
      const w = still.displayWidth, h = still.displayHeight / 2;
      contexts.forEach((ctx, i) => {
        if (ctx.canvas.width !== w) { ctx.canvas.width = w; ctx.canvas.height = h; }
        ctx.drawImage(still, 0, h * i, w, h, 0, 0, w, h);
      });
      const f = frame.current = clamp(Math.round(still.timestamp / 1e6 * fps), 0, last);
      still.close();
      timeline.current?.show(f);
      counter.current!.textContent = String(f + 1);
    };
    const next = () => { handle = v.requestVideoFrameCallback(next); paint(); };
    handle = v.requestVideoFrameCallback(next);
    v.addEventListener('seeked', paint);
    v.src = media(`${clone.slug}/pair-${stage.current!.clientWidth * devicePixelRatio > 1100 ? 1080 : 540}.mp4?v=${clone.timing.version}`);
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) v.currentTime = 0.5 / fps;
    else wantsPlay.current = true;

    const view = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) v.pause();
      else if (wantsPlay.current) v.play().catch(() => {});
    }, {threshold: 0.2});
    view.observe(stage.current!);
    return () => {
      v.cancelVideoFrameCallback(handle);
      v.removeEventListener('seeked', paint);
      view.disconnect();
      // A removed video keeps downloading, and a few of those block the next film.
      v.removeAttribute('src');
      v.load();
    };
  }, [clone.slug, fps, last]);

  const seek = useCallback((f: number) => {
    video.current!.currentTime = (clamp(f, 0, last) + 0.5) / fps;
  }, [fps, last]);

  const toggle = useCallback(() => {
    const v = video.current!;
    wantsPlay.current = v.paused;
    if (v.paused) v.play().catch(() => {}); else v.pause();
  }, []);

  const step = useCallback((by: number) => {
    wantsPlay.current = false;
    video.current!.pause();
    seek(frame.current + by);
  }, [seek]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      const at = e.target as HTMLElement;
      if (at.closest('input, [role=slider], [role=radiogroup]') && !(e.key in modeKeys)) return;
      if (e.key === ' ' && !at.closest('a, button')) toggle();
      else if (e.key === 'ArrowLeft') step(-1);
      else if (e.key === 'ArrowRight') step(1);
      else if (e.key in modeKeys) setMode(modeKeys[e.key]);
      else return;
      e.preventDefault();
    };
    addEventListener('keydown', onKey);
    return () => removeEventListener('keydown', onKey);
  }, [step, toggle]);

  const drag = (e: PointerEvent<HTMLDivElement>) => {
    if (mode !== 'wipe') return;
    if (e.type === 'pointerdown') { e.currentTarget.setPointerCapture(e.pointerId); setWiping(true); }
    else if (!e.currentTarget.hasPointerCapture(e.pointerId)) return;
    const box = left.current!.getBoundingClientRect();
    setWipe(clamp((e.clientX - box.left) / box.width * 100, 0, 100));
  };

  const poster = {backgroundImage: `url(${media(`${clone.slug}/poster.jpg`)})`};
  return <section id="player" className="shell player" aria-label={`${clone.title}, original and recreation`} tabIndex={-1}>
    <div className="player-head">
      <p className="player-name"><span className="type-label">{clone.title}</span> <span className="type-caption text-text-2">{credit(clone)}</span></p>
      <SegmentedControl aria-label="Compare" value={mode} onValueChange={m => setMode(m as Mode)}>
        {Object.entries(modes).map(([value, label]) => <SegmentedControlItem key={value} value={value}>{label}</SegmentedControlItem>)}
      </SegmentedControl>
    </div>

    <div ref={stage} className="stage" data-mode={mode} data-wiping={wiping || undefined} style={{'--wipe': `${wipe}%`} as React.CSSProperties}
      onPointerDown={drag} onPointerMove={drag} onPointerUp={() => setWiping(false)} onPointerCancel={() => setWiping(false)}>
      <video ref={video} className="source" aria-hidden tabIndex={-1} muted={muted} loop playsInline preload="auto" onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)} onError={() => setFailed(true)}/>
      <div className="films-layer">
        <div className="film-frame original" style={poster}><canvas ref={left} role="img" aria-label="Original film"/></div>
        <div className="film-frame recreation" style={poster}><canvas ref={right} role="img" aria-label="Recreated film"/></div>
      </div>
      <div className="over original"><span className="tag type-label-sm">Original</span></div>
      <div className="over recreation"><span className="tag type-label-sm">{clone.adaptation ? 'Adaptation' : 'Recreation'}</span></div>
      <div className="over seam" inert={mode !== 'wipe'}>
        <input type="range" min={0} max={100} value={Math.round(wipe)} onChange={e => setWipe(+e.target.value)} aria-label="Wipe position" aria-valuetext={`${Math.round(wipe)}% original`}/>
        <span className="seam-line" aria-hidden><span className="seam-grip glass glass-ink"><Icon icon={ChevronLeft}/><Icon icon={ChevronRight}/></span></span>
      </div>
      {failed && <p role="alert" className="stage-error type-body">The film did not load. Reload the page to try again.</p>}
    </div>

    <Timeline ref={timeline} slug={clone.slug} frames={frames} onSeek={seek} onStep={step}/>

    <div className="shell-foot controls">
      <Button className="play" onClick={toggle}><Icon icon={playing ? Pause : Play} weight="fill"/>{playing ? 'Pause' : 'Play'}</Button>
      <Button variant="secondary" size="icon" aria-label="Back one frame" onClick={() => step(-1)}><Icon icon={ChevronLeft}/></Button>
      <Button variant="secondary" size="icon" aria-label="Forward one frame" onClick={() => step(1)}><Icon icon={ChevronRight}/></Button>
      <Button variant="secondary" size="icon" aria-label={muted ? 'Turn sound on' : 'Turn sound off'} onClick={() => setMuted(m => !m)}><Icon icon={muted ? SoundOff : SoundOn}/></Button>
      <p className="type-caption readout">Frame <b ref={counter}>1</b> of {frames}</p>
      <p className="hints type-caption" aria-hidden><Kbd>Space</Kbd> play <Kbd>←</Kbd><Kbd>→</Kbd> step <Kbd>1</Kbd><Kbd>2</Kbd> view</p>
    </div>
  </section>;
}
