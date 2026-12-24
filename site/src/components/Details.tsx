import {ArrowUpRight, Code, Icon} from '@/components/glaze/icon';
import {Button} from '@/components/glaze/ui/button';
import {CopyButton} from '@/components/glaze/ui/copy-button';
import {type Clone, REPO} from '../clones';

export function Details({clone}: {clone: Clone}) {
  const {fps, frames} = clone.timing;
  const command = `npx degit hridaya423/revids/${clone.folder} ${clone.folder} && cd ${clone.folder} && npx hyperframes preview`;
  const rows = [
    ...(clone.made ?? []),
    {label: 'Length', value: `${(frames / fps).toFixed(1)} seconds, ${frames.toLocaleString('en-US')} frames at ${fps} fps`},
  ];
  return <section className="details" aria-labelledby="film-title">
    <div className="details-lead">
      <h2 id="film-title" className="type-heading">{clone.title}</h2>
      <p className="type-body text-text-2">Original by <a className="link" href={`https://x.com/${clone.handle}`}>{clone.author}</a>, {clone.adaptation ? 'adapted' : 'rebuilt'} with <a className="link" href="https://hyperframes.heygen.com">HyperFrames</a>.</p>
      <div className="row wrap">
        <Button nativeButton={false} render={<a href={`${REPO}/tree/main/${clone.folder}`}/>}><Icon icon={Code}/>Read the code</Button>
        <Button variant="secondary" nativeButton={false} render={<a href={clone.original}/>}>Original on X<Icon icon={ArrowUpRight}/></Button>
      </div>
    </div>
    <div className="shell">
      <dl className="panel facts">
        {rows.map(r => <div key={r.label}><dt className="type-label">{r.label}</dt><dd className="type-body-sm text-text-2">{r.value}</dd></div>)}
      </dl>
      <div className="shell-foot"><code className="type-code-sm command">{command}</code><CopyButton size="icon-sm" variant="ghost" value={command} label="preview command"/></div>
    </div>
  </section>;
}
