// Ostrov má souřadnice 1000 × 720 (stejný poměr jako render 2400 × 1728).
// render: cesta k vrstvě z Blenderu (např. '/island/soucek.webp'), null = kreslený objekt.
// hotspot: body klikací plochy pro render, např. '600,250 700,250 700,320 600,320'.
// to: kam vede tlačítko v panelu (kotva na stránce nebo detail projektu).

export const islandBase = '/island/base.webp'

export const islandItems = [
  {
    // Strom je jen dekorace: není klikací, nemá štítek ani tlačítko.
    id: 'story', x: 470, y: 300, decor: true,
    render: '/island/story.webp',
  },
  {
    id: 'soucek', x: 615, y: 472, tagY: 116,
    label: 'Souček Whisky', kind: 'Sud a lahev', project: 'soucek',
    render: '/island/soucek.webp', hotspot: '558,410 562,390 574,380 650,356 660,358 668,404 668,474 660,480 606,486 582,486 570,482 562,474 558,454 556,436',
  },
  {
    id: 'zsv', x: 262, y: 345, tagY: 155,
    label: 'Zeptej se vědce', kind: 'Bubliny', project: 'zeptej-se-vedce',
    render: '/island/zsv.webp', hotspot: '198,198 200,194 210,190 266,190 276,194 322,258 324,262 324,282 320,290 308,302 262,344 260,344 242,326 198,234',
  },
  {
    id: 'umch', x: 505, y: 425, tagY: 171,
    label: 'ÚMCH AV ČR', kind: 'Molekula', project: 'umch',
    render: '/island/umch.webp', hotspot: '428,292 430,288 436,282 448,282 516,300 520,302 564,334 570,344 570,354 568,358 562,364 504,420 438,344 428,298',
  },
  {
    id: 'zahrada', x: 730, y: 335, tagY: 152,
    label: 'Zahrada nálad', kind: 'Lekníny', project: 'zahrada-nalad',
    render: '/island/zahrada.webp', hotspot: '636,240 650,200 676,182 764,182 774,190 784,218 784,228 782,306 774,328 736,354 680,352 672,346 664,338 662,334',
  },
  {
    id: 'mup', x: 418, y: 505, tagY: 91,
    label: 'Aplikace pro školy', kind: 'Tabule', project: 'skolstvi',
    render: '/island/mup.webp', hotspot: '366,400 468,400 468,460 456,488 378,488 366,460',
  },
  {
    id: 'kontakt', x: 298, y: 445, tagY: 119,
    label: 'Kontakt', kind: 'Schránka', title: 'Napiš mi',
    text: 'Hledám místo, kde můžu dál růst: ve frontendu nebo na sociálních sítích.',
    tags: ['Otevřená nabídkám'],
    to: '#kontakt', toLabel: 'Kontakt',
    render: '/island/kontakt.webp', hotspot: '264,346 266,340 268,336 272,334 280,332 332,326 334,326 354,328 354,338 298,438 296,438 266,378 264,370',
  },
]
