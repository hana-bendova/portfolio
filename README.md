# Portfolio Hana Bendová

Osobní web: izometrický ostrov s objekty z Blenderu a pod ním herbář projektů.
Vite + React + React Router, obyčejné CSS.

## Spuštění

```bash
npm install
npm run dev
```

## Kde co je

| Soubor | Co v něm měníš |
|---|---|
| `src/data/island.js` | objekty na ostrově: pozice, popisky, rendery a klikací plochy |
| `src/data/projects.js` | projekty v herbáři a jejich detailní stránky |
| `src/data/content.js` | příběh, skleník, dovednosti, kontakt |
| `src/components/IslandArt.jsx` | kreslené náhrady objektů (dokud nejsou rendery) |
| `src/index.css` | všechny styly a barvy |
| `public/renders/` | obrázky do herbáře a skleníku |
| `public/island/` | vrstvy ostrova z Blenderu |

## Výměna kresby za render z Blenderu

1. Vyrenderuj vrstvu ve stejném rozlišení jako ostrov (2400 × 1728, průhledné pozadí) a převeď do WebP.
2. Ulož ji do `public/island/`, např. `public/island/soucek.webp`.
3. V `src/data/island.js` u objektu nastav:
   - `render: '/island/soucek.webp'`
   - `hotspot: '610,180 720,180 720,320 610,320'` – body klikací plochy v souřadnicích 1000 × 720
4. Až budeš mít vyrenderovaný i samotný ostrov, nastav `islandBase = '/island/base.webp'`.

Objekty můžeš měnit postupně, kresby a rendery se dají kombinovat.

## Detail projektu

V `src/data/projects.js` vyplň u projektu `caseStudy`:

```js
caseStudy: {
  role: 'Moje role a s kým jsem pracovala',
  did: ['Co jsem udělala', 'Další bod'],
  result: 'Co z toho vzniklo',
  learned: 'Co jsem se naučila',
},
```

## Nasazení na Netlify

1. Nahraj repo na GitHub.
2. Netlify → Add new site → Import an existing project → GitHub → `portfolio`.
3. Build command `npm run build`, Publish directory `dist`.
4. Soubor `public/_redirects` zajišťuje, že podstránky `/projekty/...` fungují i po obnovení.
