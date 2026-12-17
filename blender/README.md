# Ostrov v Blenderu

Tři skripty, které tě dostanou od prázdného Blenderu až k ostrovu na webu.

| Skript | Kde se spouští | Co dělá |
|---|---|---|
| `postav_ostrov.py` | Blender | postaví ostrov, 8 objektů, materiály, světlo a kameru |
| `render_vrstvy.py` | Blender | vyrenderuje ostrov a každý objekt zvlášť do `render/` |
| `do_webu.py` | Terminál | převede rendery do WebP a sám je napojí na web |

## Z čeho skript vychází

Ostrov stojí na tvém prvním ostrůvku se stromem. Skript si z něj kopíruje strom, trsy trávy, plátky, jezírko, materiály, bodové světlo a nebe (HDRI), které ho nasvěcuje. Tvůj soubor se nemění.

Lekníny pro Zahradu nálad si skript bere z tvého souboru s leknínami: oba květy, vysoký kulatý list a jeden nízký. Jezírko, kameny a třpytky z něj nebere.

Skript potřebuje tyhle tři soubory (cesty jsou nahoře ve skriptu jako `SOURCE`, `LOTUS_SOURCE` a `HDRI`):
- `blender/zdroje/Untitled.blend` (kopie z Plochy)
- `blender/zdroje/lekniny.blend` (kopie tvého `treti.blend`)
- `~/Downloads/lakeside_sunrise_4k.exr`

Když je přesuneš, uprav cestu ve skriptu. Jinak skript skončí hláškou, že soubor nenašel.

Pozor: tvůj `Untitled.blend` sám o sobě HDRI nenajde, protože ho hledá na špatném místě. Proto ti v novém Blenderu vychází celý fialový. Skript si HDRI načte sám ze Stažených.

Dají se ladit i čísla nahoře ve skriptu: `K` (jak moc zvětšit tvoje tvary), `TUFTS` a `PETALS` (kolik trsů trávy a plátků) a `GRASS_T` a `SOIL_T` (tloušťka trávy a hlíny). Stíny ladí `LIGHT_FROM_CAMERA` (odkud svítí světlo), `SOFTNESS` (jak jsou měkké) a `HDRI_STRENGTH` (jak silné je slunce z nebe, to kreslí dlouhé pruhy). U leknínů `LOTUS_SCALE` (velikost) a `LOTUS_LAYOUT` (kde která rostlina stojí).

## 1. Postav scénu

1. Blender → **File → New → General**.
2. Nahoře přepni na záložku **Scripting**.
3. V textovém editoru **Open** → `~/Documents/portfolio/blender/postav_ostrov.py`.
4. **Run Script** (▶ nebo Alt+P).
5. **File → Save As** do vlastní složky, třeba `~/Desktop/Blender/ostrov/ostrov.blend`.

Kamera se dívá přes **Numpad 0**. Náhled s materiály: v 3D okně přepni vpravo nahoře na *Rendered*.

## 2. Uprav si to

Tohle je kostra, rukopis je tvůj. Každý objekt má vlastní kolekci (`story`, `soucek`, `zsv`, `green`, `umch`, `zahrada`, `mup`, `kontakt`) a jeden prázdný „rodičovský“ objekt stejného jména. Když posuneš rodiče, posune se celý objekt.

Pravidla, aby to na webu sedělo:
- **Kameru neměň** (pozici, natočení ani Orthographic Scale). Jinak nebudou vrstvy lícovat s webem.
- **Názvy kolekcí neměň.** Podle nich skripty poznají, co je co.
- Nové části objektu dávej **do stejné kolekce** jako zbytek objektu.
- Kolekce `catcher` a `ground` nech, jak jsou. Chytají stíny.
- Barvy jsou sdílené materiály (`ruzova`, `trava`, `listy`, `drevo`, `hlina`, `modra`, …). Ty hlavní jsou tvoje z ostrůvku se stromem. Změníš jeden a změní se všude.

## 3. Vyrenderuj vrstvy

1. Ulož soubor (Cmd+S).
2. Ve Scripting otevři `render_vrstvy.py` a **Run Script**.
3. Blender na pár minut zamrzne. To je v pořádku, renderuje 10 obrázků.
4. Vedle `.blend` souboru vznikne složka `render/` s `base.png` (ostrov bez objektů), `story.png`, `soucek.png`, … (každý objekt i se stínem) a `full.png` (všechno dohromady, náhled pro sdílení).

Tipy:
- Rychlý náhled: v `render_vrstvy.py` nastav `PREVIEW = True` (malé a rychlé), na finál zase `False`.
- Jen jeden objekt: `ONLY = ['soucek']`.
- Rychlejší render: Edit → Preferences → System → Cycles Render Devices → **Metal** a v Render Properties → Device → **GPU Compute**.

## 4. Pošli to na web

V Terminálu:

```bash
cd ~/Documents/portfolio && python3 blender/do_webu.py ~/Desktop/Blender/ostrov/render
```

Skript rozdělí každou vrstvu na předmět a jeho stín. Na webu se pak po najetí myší předmět nadzvedne a stín zůstane na trávě. Velký stín pod ostrovem zahodí, na webu je místo něj měkký stín. V `src/data/island.js` sám vyplní `render` a `hotspot` (klikací plochu) a z `full.png` udělá náhled pro sdílení `public/og.webp`. Spustit ho můžeš kolikrát chceš. Pak stačí `npm run dev` a podívat se.

Rendery jde posílat i postupně, třeba jen `ONLY = ['soucek']`. Objekt, který nemá render, zůstane na webu kreslený.
