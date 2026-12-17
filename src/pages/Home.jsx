import { useNavigate } from 'react-router-dom'
import Island from '../components/Island.jsx'
import StageSection from '../components/StageSection.jsx'
import ProjectStage from '../components/ProjectStage.jsx'
import Turntable from '../components/Turntable.jsx'
import { islandItems } from '../data/island.js'
import { projectGroups, getProject } from '../data/projects.js'
import { renders, greenhouseIntro, contact } from '../data/content.js'

const sectionIds = { social: 'socialni-site', web: 'weby' }
const themes = { social: 'theme-social', web: 'theme-web' }
const groups = projectGroups.map((g) => ({ ...g, items: g.order.map(getProject) }))

export default function Home() {
  const navigate = useNavigate()
  // Klik na ostrově sjede dolů na projekt; state s časem, aby fungoval i druhý klik na totéž.
  const go = (id) => {
    const item = islandItems.find((i) => i.id === id)
    navigate(item.project ? `#${item.project}` : item.to, { state: { t: Date.now() } })
  }

  return (
    <main>
      <section className="band hero">
        <div className="wrap">
          <div className="hero-head">
            <h1>Hana Bendová</h1>
            <p><strong>Weby a sociální sítě</strong><br />Frontend, popularizace vědy</p>
          </div>
          <Island items={islandItems} active={null} onSelect={go} />
          <div className="picker">
            {islandItems.filter((i) => !i.decor).map((i) => (
              <button key={i.id} type="button" onClick={() => go(i.id)}>{i.label}</button>
            ))}
          </div>
        </div>
      </section>

      {groups.map((g) => (
        <StageSection
          key={g.id}
          id={sectionIds[g.id]}
          theme={themes[g.id]}
          title={g.title}
          intro={g.intro}
          items={g.items}
        >
          {(project) => <ProjectStage project={project} />}
        </StageSection>
      ))}

      <StageSection id="sklenik" theme="theme-blender" title="Blender" intro={greenhouseIntro} items={renders}>
        {(piece) => <Turntable key={piece.id} piece={piece} />}
      </StageSection>

      <section className="band contact" id="kontakt">
        <div className="wrap">
          <div>
            <h2>Hledám místo, kde můžu dál růst</h2>
            <p className="lead">Máš práci, projekt, nebo jen otázku? Napiš mi.</p>
            <div className="cta">
              {contact.email && <a className="btn main" href={`mailto:${contact.email}`}>{contact.email}</a>}
              <a className={contact.email ? 'btn alt' : 'btn main'} href={contact.github}>GitHub</a>
              {contact.linkedin && <a className="btn alt" href={contact.linkedin}>LinkedIn</a>}
            </div>
          </div>
        </div>
      </section>
    </main>
  )
}
