import { Link, useParams } from 'react-router-dom'
import { getProject } from '../data/projects.js'
import { SheetLabel, Specimen } from '../components/HerbariumSheet.jsx'
import NotFound from './NotFound.jsx'

export default function Project() {
  const { id } = useParams()
  const project = getProject(id)
  if (!project) return <NotFound />
  const cs = project.caseStudy

  return (
    <main className="band project">
      <div className="wrap">
        <Link className="back" to={`/#${project.id}`}>Zpět na projekty</Link>
        <div className="project-head">
          <div>
            <h1>{project.title}</h1>
            <p className="lead">{project.text}</p>
            <ul className="tags">{project.tags.map((t) => <li key={t}>{t}</li>)}</ul>
            {project.links.length > 0 && (
              <div className="cta">
                {project.links.map((l) => <a key={l.href} className="btn alt" href={l.href}>{l.label}</a>)}
              </div>
            )}
          </div>
          <div className="sheet">
            <Specimen project={project} />
            <SheetLabel sheet={project.sheet} title="Herbarium Hana Bendová" />
          </div>
        </div>

        {cs && (
          <div className="case">
            {cs.role && <section><h2>Moje role</h2><p>{cs.role}</p></section>}
            {cs.did?.length > 0 && <section><h2>Co dělám</h2><ul>{cs.did.map((d) => <li key={d}>{d}</li>)}</ul></section>}
            {cs.result && <section><h2>Výsledek</h2><p>{cs.result}</p></section>}
            {cs.learned && <section><h2>Co jsem se naučila</h2><p>{cs.learned}</p></section>}
          </div>
        )}
      </div>
    </main>
  )
}
