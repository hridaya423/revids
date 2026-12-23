import {useState} from 'react';
import {Dark, GitHub, Icon, Light} from '@/components/glaze/icon';
import {Button} from '@/components/glaze/ui/button';
import {clones, REPO, type Clone} from '../clones';
import {Details} from './Details';
import {FilmCard} from './FilmCard';
import {Player} from './Player';

function ThemeButton() {
  const [theme, setTheme] = useState(document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light');
  const next = theme === 'dark' ? 'light' : 'dark';
  return <Button variant="secondary" size="icon" aria-label={`Use ${next} theme`} onClick={() => {
    document.documentElement.dataset.theme = next;
    try { localStorage.setItem('theme', next); } catch { /* storage can be blocked */ }
    setTheme(next);
  }}><Icon icon={theme === 'dark' ? Light : Dark}/></Button>;
}

export function App() {
  const [current, setCurrent] = useState(clones[0]);
  const pick = (clone: Clone) => {
    setCurrent(clone);
    document.getElementById('player')?.scrollIntoView({block: 'start'});
  };

  return <>
    <a className="skip type-label" href="#player">Skip to the player</a>
    <header className="page bar">
      <a href="./" className="mark type-heading-sm" aria-label="revids home">
        <span className="mark-glyph" aria-hidden><i/><i/></span>revids
      </a>
      <div className="row">
        <ThemeButton/>
        <Button variant="secondary" nativeButton={false} render={<a href={REPO}/>}><Icon icon={GitHub}/>GitHub</Button>
      </div>
    </header>

    <main className="page">
      <div className="intro">
        <h1 className="headline">Great videos, rebuilt in code.</h1>
        <p className="type-body text-text-2">The original and our version play together, locked to the same frame. Slide one over the other to compare them.</p>
      </div>
      <Player key={current.slug} clone={current}/>
      <Details clone={current}/>
      {clones.length > 1 && <section className="films" aria-labelledby="films-title">
        <h2 id="films-title" className="type-heading">More films</h2>
        <ul className="film-grid">
          {clones.filter(c => c.slug !== current.slug).map(c => <li key={c.slug}>
            <FilmCard clone={c} onPick={() => pick(c)}/>
          </li>)}
        </ul>
      </section>}
    </main>

    <footer className="page foot type-caption text-text-2">
      <p>The original videos belong to the people who made them, credited on each film.</p>
      <a className="link" href={REPO}>Source on GitHub</a>
    </footer>
  </>;
}
