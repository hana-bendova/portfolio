// Kreslené náhrady za rendery z Blenderu. Až bude render hotový,
// nastav v data/island.js `render` a `hotspot` a tahle kresba se přestane používat.

const Shadow = ({ rx = 46, ry = 14 }) => <ellipse cx="0" cy="0" rx={rx} ry={ry} fill="#000" opacity=".13" />

const canopy = [[-48, -120, 34], [48, -122, 34], [-30, -160, 36], [30, -162, 36], [0, -130, 38], [-55, -165, 28], [55, -168, 28], [0, -195, 36], [-28, -200, 28], [28, -204, 28]]

const Tree = () => (
  <>
    <Shadow rx={70} ry={20} />
    <path d="M-20 0 L-12 -95 L12 -95 L20 0 Z" fill="url(#gWood)" />
    <ellipse cx="0" cy="0" rx="20" ry="7" fill="#c98a4c" />
    {canopy.map(([x, y, r]) => <circle key={`${x}${y}`} cx={x} cy={y} r={r} fill="url(#gPink)" />)}
  </>
)

const Whisky = () => (
  <>
    <Shadow rx={52} ry={15} />
    <path d="M-40 0 C-47 -24 -47 -50 -40 -74 L14 -74 C21 -50 21 -24 14 0 Z" fill="url(#gWood)" />
    <path d="M-43 -16 C-25 -10 -3 -10 17 -16 M-43 -58 C-25 -52 -3 -52 17 -58" stroke="#9c6534" strokeWidth="5" fill="none" />
    <path d="M-27 -2 L-28 -72 M-1 -2 L0 -72" stroke="#c98a4c" strokeWidth="1.5" opacity=".7" />
    <ellipse cx="-13" cy="-74" rx="27" ry="8" fill="#e8b47c" />
    <ellipse cx="-13" cy="-74" rx="20" ry="5" fill="#d29a5e" />
    <path d="M22 -2 L22 -84 Q22 -96 30 -100 L30 -122 L38 -122 L38 -100 Q46 -96 46 -84 L46 -2 Z" fill="url(#gAmber)" stroke="#fff" strokeOpacity=".5" strokeWidth="1.5" />
    <rect x="28" y="-132" width="12" height="12" rx="2" fill="url(#gPink)" />
    <rect x="25" y="-62" width="18" height="26" rx="2" fill="#fbf3df" />
    <path d="M29 -53 L39 -53 M29 -46 L36 -46" stroke="#c95580" strokeWidth="2" strokeLinecap="round" />
  </>
)

const Bubbles = () => (
  <>
    <Shadow rx={36} ry={10} />
    <path d="M0 0 C-1 -10 -2 -18 -4 -26" stroke="#7d9a45" strokeWidth="3" fill="none" strokeLinecap="round" />
    <ellipse cx="-12" cy="-22" rx="8" ry="4.5" fill="url(#gLeaf)" transform="rotate(-25 -12 -22)" />
    <ellipse cx="4" cy="-16" rx="7" ry="4" fill="url(#gLeaf)" transform="rotate(25 4 -16)" />
    <circle cx="-4" cy="-30" r="6" fill="url(#gPink)" />
    <rect x="-62" y="-158" width="84" height="62" rx="26" fill="url(#gPink)" />
    <path d="M-40 -100 L-50 -78 L-22 -98 Z" fill="#e994b3" />
    <text x="-20" y="-112" textAnchor="middle" fontFamily="Fraunces, Georgia, serif" fontWeight="650" fontSize="44" fill="#fff">?</text>
    <rect x="-4" y="-118" width="62" height="52" rx="22" fill="url(#gSky)" />
    <path d="M38 -70 L50 -50 L24 -68 Z" fill="#8fc4dc" />
    <text x="27" y="-78" textAnchor="middle" fontFamily="Fraunces, Georgia, serif" fontWeight="650" fontSize="38" fill="#fff">!</text>
  </>
)

const Molecule = () => (
  <>
    <Shadow rx={40} ry={12} />
    <path d="M0 -40 L-34 -78 M0 -40 L36 -72 M0 -40 L4 -100 M-34 -78 L-30 -122" stroke="#d6c7a0" strokeWidth="7" strokeLinecap="round" />
    <circle cx="0" cy="-40" r="24" fill="url(#gPink)" />
    <circle cx="-34" cy="-78" r="18" fill="url(#gLeaf)" />
    <circle cx="36" cy="-72" r="16" fill="url(#gSky)" />
    <circle cx="4" cy="-100" r="15" fill="url(#gAmber)" />
    <circle cx="-30" cy="-122" r="12" fill="url(#gSky)" />
  </>
)

const Bloom = ({ x, y, r }) => (
  <g transform={`translate(${x} ${y})`}>
    {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => (
      <ellipse key={a} cx="0" cy={-r * 0.62} rx={r * 0.34} ry={r * 0.62} fill="url(#gPink)" transform={`rotate(${a})`} />
    ))}
    <circle cx="0" cy="0" r={r * 0.24} fill="#f7d977" />
  </g>
)

const Lotus = () => (
  <>
    <Shadow rx={50} ry={14} />
    <path d="M18 0 C20 -40 22 -80 26 -112" stroke="#b5cf3c" strokeWidth="4" fill="none" strokeLinecap="round" />
    <path d="M34 -150 C14 -150 8 -128 16 -114 C28 -104 52 -108 56 -126 C58 -142 48 -150 34 -150 Z" fill="#d7e24a" />
    <path d="M-30 0 C-30 -12 -32 -22 -38 -28" stroke="#b5cf3c" strokeWidth="3" fill="none" strokeLinecap="round" />
    <ellipse cx="-42" cy="-30" rx="17" ry="9" fill="#d7e24a" transform="rotate(-18 -42 -30)" />
    <path d="M-6 0 C-6 -30 -10 -60 -14 -86" stroke="#b5cf3c" strokeWidth="4" fill="none" strokeLinecap="round" />
    <Bloom x={-14} y={-98} r={34} />
    <path d="M24 0 C24 -16 22 -30 20 -42" stroke="#b5cf3c" strokeWidth="3.5" fill="none" strokeLinecap="round" />
    <Bloom x={20} y={-50} r={22} />
  </>
)

const Board = () => (
  <>
    <Shadow rx={42} ry={12} />
    <path d="M-30 0 L-24 -96 M30 0 L24 -96" stroke="url(#gWood)" strokeWidth="6" strokeLinecap="round" />
    <rect x="-44" y="-100" width="88" height="64" rx="5" fill="#f0b77a" />
    <rect x="-39" y="-95" width="78" height="54" rx="3" fill="#4f6f5f" />
    <rect x="-42" y="-36" width="84" height="5" rx="2" fill="#f0b77a" />
    <path d="M-31 -82 l4 4 l7 -9 M-31 -68 l4 4 l7 -9 M-31 -54 h10" stroke="#fff" strokeWidth="2.5" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    <path d="M-12 -82 h40 M-12 -68 h28 M-12 -54 h14" strokeWidth="4" strokeLinecap="round" stroke="#f29bba" />
  </>
)

const Mailbox = () => (
  <>
    <Shadow rx={30} ry={9} />
    <rect x="-5" y="-70" width="10" height="70" rx="5" fill="url(#gWood)" />
    <path d="M-34 -70 L-34 -102 A24 24 0 0 1 34 -102 L34 -70 Z" fill="url(#gPink)" />
    <rect x="-24" y="-96" width="30" height="5" rx="2.5" fill="#b8507a" />
    <rect x="34" y="-120" width="5" height="40" rx="2.5" fill="#d9688f" />
    <rect x="39" y="-120" width="22" height="14" rx="3" fill="#f7d977" />
  </>
)

export const art = {
  story: Tree,
  soucek: Whisky,
  zsv: Bubbles,
  umch: Molecule,
  zahrada: Lotus,
  mup: Board,
  kontakt: Mailbox,
}

const grass = [[190, 370], [230, 410], [360, 250], [600, 230], [640, 560], [760, 470], [540, 545], [340, 470], [830, 410], [430, 230]]
const petals = [[380, 300], [560, 350], [700, 350], [450, 460], [600, 450], [350, 410]]

export function DrawnIsland() {
  return (
    <>
      <ellipse cx="520" cy="640" rx="430" ry="70" fill="#000" opacity=".1" />
      <path d="M100 380 L500 580 L500 640 L100 440 Z" fill="url(#gSide)" />
      <path d="M500 580 L900 380 L900 440 L500 640 Z" fill="#d5873f" />
      <path d="M100 380 L500 580 L500 598 L100 398 Z" fill="#b5d68d" />
      <path d="M500 580 L900 380 L900 398 L500 598 Z" fill="#9cc271" />
      <path d="M500 180 L900 380 L500 580 L100 380 Z" fill="url(#gTop)" />
      <ellipse cx="800" cy="385" rx="52" ry="22" fill="#8cc6dc" />
      <ellipse cx="796" cy="381" rx="40" ry="15" fill="#b8e0ee" />
      {grass.map(([x, y], i) => <path key={i} d={`M${x} ${y} q4 -${14 + (i % 3) * 6} 8 0 z`} fill="#8fb35a" />)}
      {petals.map(([x, y]) => <ellipse key={`${x}${y}`} cx={x} cy={y} rx="7" ry="4" fill="#f29bba" />)}
    </>
  )
}

export function Gradients() {
  return (
    <defs>
      <radialGradient id="gPink" cx=".35" cy=".3" r=".8"><stop offset="0" stopColor="#ffd3e1" /><stop offset=".55" stopColor="#f29bba" /><stop offset="1" stopColor="#d9688f" /></radialGradient>
      <radialGradient id="gLeaf" cx=".35" cy=".3" r=".8"><stop offset="0" stopColor="#e6f3c4" /><stop offset="1" stopColor="#8fb35a" /></radialGradient>
      <radialGradient id="gSky" cx=".35" cy=".3" r=".8"><stop offset="0" stopColor="#e3f4fb" /><stop offset="1" stopColor="#76b9d6" /></radialGradient>
      <radialGradient id="gAmber" cx=".35" cy=".3" r=".9"><stop offset="0" stopColor="#ffe0a3" /><stop offset="1" stopColor="#e09a3c" /></radialGradient>
      <linearGradient id="gWood" x1="0" x2="1"><stop offset="0" stopColor="#f0b77a" /><stop offset="1" stopColor="#c98a4c" /></linearGradient>
      <linearGradient id="gTop" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#d4ebb0" /><stop offset="1" stopColor="#a9cf80" /></linearGradient>
      <linearGradient id="gSide" x1="0" x2="1"><stop offset="0" stopColor="#f0b06c" /><stop offset="1" stopColor="#e39a52" /></linearGradient>
    </defs>
  )
}
