// Scéna projektu: levitující náhled webu (když ho máme) a pod ním popis, štítky a odkazy.
// Široký snímek dostane víc šířky, čtvercový méně, aby se scéna vešla na obrazovku.
const shape = ([w, h] = [16, 10]) => (w / h > 1.8 ? 'wide' : w / h < 1.2 ? 'square' : '')

export default function ProjectStage({ project }) {
  return (
    <div className={project.shot || project.slides || project.shots ? 'pstage' : 'pstage noshot'} key={project.id}>
      {project.shots && (
        <div className="float stack">
          {project.shots.map((s, i) => (
            <div key={s.src} className="browser" style={{ '--i': i, '--n': project.shots.length }}>
              <span className="dots" aria-hidden="true"><i /><i /><i /></span>
              <img src={s.src} alt={`${project.title}: ${s.alt}`} width={s.size[0]} height={s.size[1]} />
            </div>
          ))}
          <span className="float-shadow" aria-hidden="true" />
        </div>
      )}
      {project.slides && (
        <div className="float fan">
          {project.slides.map((src, i) => (
            <img key={src} src={src} alt={i === 0 ? `Ukázka carouselu: ${project.title}` : ''} width="400" height="533" style={{ '--i': i, '--n': project.slides.length }} />
          ))}
          <span className="float-shadow" aria-hidden="true" />
        </div>
      )}
      {project.shot && (
        <div className={`float shot ${shape(project.shotSize)}`}>
          <div className="browser">
            <span className="dots" aria-hidden="true"><i /><i /><i /></span>
            <img src={project.shot} alt={`Náhled: ${project.title}`} width={project.shotSize?.[0] ?? 1200} height={project.shotSize?.[1] ?? 750} />
          </div>
          <span className="float-shadow" aria-hidden="true" />
        </div>
      )}
      <div className="pinfo">
        <h3>{project.title}</h3>
        <p>{project.text}</p>
        <ul className="ptags">{project.tags.map((t) => <li key={t}>{t}</li>)}</ul>
        <div className="plinks">
          {project.links.map((l, i) => <a key={l.href} className={i === 0 ? 'pbtn main' : 'pbtn'} href={l.href}>{l.label}</a>)}
        </div>
      </div>
    </div>
  )
}
