import {type Clone, credit, media} from '../clones';

export function FilmCard({clone, onPick}: {clone: Clone; onPick: () => void}) {
  const poster = {backgroundImage: `url(${media(`${clone.slug}/poster.jpg`)})`};
  return <button type="button" className="shell film" onClick={onPick}>
    <span className="pair"><span className="half" style={poster}/><span className="half recreation" style={poster}/></span>
    <span className="shell-foot"><span className="film-name"><span className="type-label text-text-1">{clone.title}</span> {credit(clone)}</span></span>
  </button>;
}
