import { useState } from 'react'
import { islandBase } from '../data/island.js'
import { art, DrawnIsland, Gradients } from './IslandArt.jsx'

function bounds(hotspot) {
  const pts = hotspot.split(' ').map((p) => p.split(',').map(Number))
  const xs = pts.map(([x]) => x)
  const ys = pts.map(([, y]) => y)
  return { x: (Math.min(...xs) + Math.max(...xs)) / 2, top: Math.min(...ys), bottom: Math.max(...ys) }
}

function tagPosition(item) {
  if (item.hotspot) {
    const b = bounds(item.hotspot)
    return [b.x, b.top - 30]
  }
  return [item.x, item.y - item.tagY - 26]
}

function Tag({ item, on }) {
  const w = item.label.length * 8.4 + 28
  const [x, y] = tagPosition(item)
  return (
    <g className={on ? 'tag on' : 'tag'} transform={`translate(${x} ${y})`}>
      <rect x={-w / 2} y="-17" width={w} height="30" rx="15" />
      <text x="0" y="3" textAnchor="middle">{item.label}</text>
    </g>
  )
}

function IslandObject({ item, active, onSelect, onHover }) {
  if (item.decor) {
    return <image className="decor" href={item.render} width="1000" height="720" aria-hidden="true" />
  }
  const Art = art[item.id]
  const onKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault()
      onSelect(item.id)
    }
  }
  const props = {
    className: active ? 'obj on' : 'obj',
    role: 'button',
    tabIndex: 0,
    'aria-label': item.label,
    'aria-pressed': active,
    onClick: () => onSelect(item.id),
    onKeyDown,
    onMouseEnter: () => onHover(item.id),
    onMouseLeave: () => onHover(null),
    onFocus: () => onHover(item.id),
    onBlur: () => onHover(null),
  }

  if (item.render) {
    return (
      <g {...props}>
        <g className="lift"><image href={item.render} width="1000" height="720" /></g>
        {item.hotspot && <polygon className="hit" points={item.hotspot} />}
      </g>
    )
  }

  return (
    <g {...props} transform={`translate(${item.x} ${item.y})`}>
      <ellipse className="ring" cx="0" cy="0" rx="58" ry="20" fill="none" />
      <g className="lift">{Art && <Art />}</g>
    </g>
  )
}

export default function Island({ items, active, onSelect }) {
  const [hover, setHover] = useState(null)
  const sorted = [...items].sort((a, b) => a.y - b.y)
  return (
    <div className="island">
      <svg viewBox="0 0 1000 720" role="group" aria-label="Ostrůvek s projekty">
        <Gradients />
        {islandBase ? (
          <>
            <ellipse className="island-shadow" cx="510" cy="655" rx="400" ry="52" />
            <image href={islandBase} width="1000" height="720" />
          </>
        ) : <DrawnIsland />}
        <g className="shadows" aria-hidden="true">
          {sorted.filter((item) => item.render).map((item) => (
            <image key={item.id} href={item.render.replace('.webp', '-stin.webp')} width="1000" height="720" />
          ))}
        </g>
        {sorted.map((item) => (
          <IslandObject key={item.id} item={item} active={item.id === active} onSelect={onSelect} onHover={setHover} />
        ))}
        <g className="tags-layer" aria-hidden="true">
          {sorted.filter((item) => !item.decor).map((item) => <Tag key={item.id} item={item} on={item.id === hover} />)}
        </g>
      </svg>
    </div>
  )
}
