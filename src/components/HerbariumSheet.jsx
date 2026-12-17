import Sprig from './Sprig.jsx'

export function SheetLabel({ sheet, title }) {
  return (
    <div className="label">
      {title && <span className="t">{title}</span>}
      <span className="row"><span>Druh</span><span><i>{sheet.species}</i></span></span>
      <span className="row"><span>Sběr</span><span>{sheet.year}</span></span>
      <span className="row"><span>Det.</span><span>{sheet.det}</span></span>
    </div>
  )
}

export function Specimen({ project }) {
  if (project.image) {
    return (
      <div className="mount">
        <span className="tape a" />
        <img src={project.image} alt={project.imageAlt ?? ''} width="1080" height="1080" loading="lazy" />
      </div>
    )
  }
  return (
    <div className={project.sealed ? 'empty sealed' : 'empty'}>
      <div><Sprig />{project.placeholder}</div>
    </div>
  )
}
