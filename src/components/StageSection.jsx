import { useEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router-dom'

// Velká sekce podle vzoru Blenderu: vlevo nadpis a očíslovaný seznam, vpravo scéna s vybranou věcí.
// Odkaz na #id položky (třeba z ostrova) sekci vybere a sjede k ní.
// Česká typografie: jednopísmenné předložky a spojky nesmí zůstat na konci řádku.
const nbsp = (text) => text.replace(/(^|\s)([aikosuvzAIKOSUVZ])\s/g, '$1$2\u00a0')

export default function StageSection({ id, theme, title, intro, items, children }) {
  const [active, setActive] = useState(items[0].id)
  const section = useRef(null)
  const [near, setNear] = useState(false)
  const location = useLocation()

  useEffect(() => {
    const io = new IntersectionObserver(([e]) => {
      if (e.isIntersecting) { setNear(true); io.disconnect() }
    }, { rootMargin: '600px 0px' })
    io.observe(section.current)
    return () => io.disconnect()
  }, [])

  useEffect(() => {
    const hash = decodeURIComponent(location.hash.slice(1))
    if (items.some((i) => i.id === hash)) {
      setActive(hash)
      setNear(true)
      section.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [location.key, location.hash, items])

  const item = items.find((i) => i.id === active)

  return (
    <section ref={section} className={`band stagesec ${theme}`} id={id}>
      <div className="wrap">
        <div className="stagesec-side">
          <h2>{nbsp(title)}</h2>
          {intro && <p>{nbsp(intro)}</p>}
          <ul className="stagesec-list">
            {items.map((it) => (
              <li key={it.id}>
                <button type="button" aria-pressed={it.id === active} onClick={() => setActive(it.id)}>
                  {it.title}
                </button>
              </li>
            ))}
          </ul>
        </div>
        <div className="stage" aria-live="polite">
          {near && children(item)}
        </div>
      </div>
    </section>
  )
}
