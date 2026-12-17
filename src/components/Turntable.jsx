import { useEffect, useRef, useState } from 'react'
import sizes from '../data/otocka.json'

const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

// Levitující otočka z Blenderu. Sama se pomalu točí, tažením myší nebo prstem se otáčí ručně.
export default function Turntable({ piece }) {
  const { count, w, h } = sizes[piece.id]
  const canvas = useRef(null)
  const imgs = useRef([])
  const frame = useRef(0)
  const drag = useRef(null)
  const idleUntil = useRef(0)
  const [grabbing, setGrabbing] = useState(false)

  useEffect(() => {
    const ctx = canvas.current.getContext('2d')
    let shown = -1
    const draw = () => {
      // Kreslí nejbližší už načtený snímek, aby při načítání nic neblikalo.
      const want = ((Math.round(frame.current) % count) + count) % count
      for (let d = 0; d < count; d++) {
        const i = (want - d + count) % count
        const im = imgs.current[i]
        if (im?.complete && im.naturalWidth) {
          if (i !== shown) { ctx.clearRect(0, 0, w, h); ctx.drawImage(im, 0, 0, w, h); shown = i }
          return
        }
      }
    }

    imgs.current = Array.from({ length: count }, (_, i) => {
      const im = new Image()
      im.decoding = 'async'
      im.onload = draw
      im.src = `/renders/otocka/${piece.id}/${String(i).padStart(2, '0')}.webp`
      return im
    })

    let raf, last = performance.now(), t = 0
    const tick = (now) => {
      const dt = Math.min(now - last, 100) / 1000
      last = now
      if (!drag.current && now > idleUntil.current && !reduced()) {
        if (piece.arc) {
          t += dt * 0.5
          frame.current = ((Math.sin(t) + 1) / 2) * (count - 1)
        } else {
          frame.current += dt * (count / 14) // jedno kolečko za 14 s
        }
      }
      draw()
      raf = requestAnimationFrame(tick)
    }
    raf = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(raf)
  }, [piece, count, w, h])

  const down = (e) => {
    canvas.current.setPointerCapture(e.pointerId)
    drag.current = { x: e.clientX, f: frame.current }
    setGrabbing(true)
  }
  const move = (e) => {
    if (!drag.current) return
    const px = canvas.current.clientWidth
    let f = drag.current.f - ((e.clientX - drag.current.x) / px) * count * (piece.arc ? 1 : 1.2)
    if (piece.arc) f = Math.max(0, Math.min(count - 1, f))
    frame.current = f
  }
  const up = () => {
    drag.current = null
    idleUntil.current = performance.now() + 2500
    setGrabbing(false)
  }
  const key = (e) => {
    const step = e.key === 'ArrowLeft' ? 1 : e.key === 'ArrowRight' ? -1 : 0
    if (!step) return
    e.preventDefault()
    idleUntil.current = performance.now() + 4000
    frame.current = piece.arc ? Math.max(0, Math.min(count - 1, frame.current + step * 2)) : frame.current + step * 2
  }

  return (
    <div className="float" style={{ '--ratio': `${w} / ${h}` }}>
      <canvas
        ref={canvas}
        width={w}
        height={h}
        className={grabbing ? 'grabbing' : undefined}
        role="img"
        aria-label={`${piece.title}, 3D render z Blenderu. Otáčí se tažením nebo šipkami.`}
        tabIndex={0}
        onPointerDown={down}
        onPointerMove={move}
        onPointerUp={up}
        onPointerCancel={up}
        onKeyDown={key}
      />
      <span className="float-shadow" aria-hidden="true" />
    </div>
  )
}
