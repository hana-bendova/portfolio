import { Link } from 'react-router-dom'

export default function Nav() {
  return (
    <nav className="nav">
      <div className="wrap">
        <Link to="/" className="brand">HB</Link>
        <Link to="/#socialni-site">Sociální sítě</Link>
        <Link to="/#weby">Weby</Link>
        <Link to="/#sklenik" className="opt">Blender</Link>
        <Link to="/#kontakt">Kontakt</Link>
      </div>
    </nav>
  )
}
