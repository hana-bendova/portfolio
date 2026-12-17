import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <main className="band project">
      <div className="wrap">
        <h1>Tenhle exemplář v herbáři nemám</h1>
        <p className="lead">Stránka neexistuje nebo se přesunula.</p>
        <Link className="btn main" to="/">Zpět na ostrov</Link>
      </div>
    </main>
  )
}
