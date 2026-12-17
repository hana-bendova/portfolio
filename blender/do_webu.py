"""Převede rendery z Blenderu do WebP, spočítá klikací plochy a zapíše je do webu.

Spuštění (v Terminálu, ze složky portfolia):
    python3 blender/do_webu.py ~/cesta/k/render

Co udělá:
- base.png  → public/island/base.webp (ostrov bez objektů); velký stín pod ostrovem zahodí, na webu je měkký stín z CSS
- story.png, soucek.png, … → public/island/<id>.webp (předmět, po najetí myší se nadzvedne)
  a public/island/<id>-stin.webp (jeho stín na trávě, zůstává na místě); doplní render a hotspot
- full.png  → public/og.webp (náhled pro sdílení)
"""

import re
from PIL import ImageChops
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ISLAND_JS = ROOT / 'src' / 'data' / 'island.js'
OUT = ROOT / 'public' / 'island'
W, H = 1000, 720
ALPHA_MIN = 200          # co je průhlednější, nepočítá se do klikací plochy


def hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def simplify(poly, max_points=14):
    while len(poly) > max_points:
        def area(i):
            a, b, c = poly[i - 1], poly[i], poly[(i + 1) % len(poly)]
            return abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]))
        poly.pop(min(range(len(poly)), key=area))
    return poly


def hotspot(img):
    small = img.resize((W // 2, H // 2), Image.NEAREST)
    alpha = small.getchannel('A')
    px = alpha.load()
    pts = [(x * 2, y * 2) for y in range(small.height) for x in range(small.width) if px[x, y] >= ALPHA_MIN]
    if not pts:
        return None, None
    poly = simplify(hull(pts))
    top = min(p[1] for p in poly)
    return ' '.join(f'{x},{y}' for x, y in poly), top


def set_field(js, item_id, field, value):
    pattern = re.compile(r"(id: '" + item_id + r"'.*?" + field + r": )('[^']*'|[^,\n]+)", re.S)
    js, n = pattern.subn(lambda m: m.group(1) + value, js, count=1)
    if not n:
        print(f'  pozor: u {item_id} jsem nenašla pole {field}')
    return js


def main():
    if len(sys.argv) < 2:
        sys.exit('Použití: python3 blender/do_webu.py <složka s rendery>')
    src = Path(sys.argv[1]).expanduser()
    OUT.mkdir(parents=True, exist_ok=True)
    js = ISLAND_JS.read_text()

    def split(img):
        """Stínochytač kreslí stín čistě černě, předmět černý není. Vrátí (předmět, stín)."""
        r, g, b, a = img.split()
        black = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v <= 3 else 0)
        thing, shadow = img.copy(), Image.new('RGBA', img.size)
        thing.putalpha(ImageChops.subtract(a, black))
        shadow.putalpha(ImageChops.multiply(a, black))
        return thing, shadow

    for need in ('base', 'full'):
        if not (src / f'{need}.png').exists():
            sys.exit(f'Ve složce {src} chybí {need}.png. Spusť v Blenderu render_vrstvy.py.')
    Image.open(src / 'full.png').convert('RGBA').save(ROOT / 'public' / 'og.webp', 'WEBP', quality=85, method=6)
    island, _ = split(Image.open(src / 'base.png').convert('RGBA'))
    island.save(OUT / 'base.webp', 'WEBP', quality=88, method=6)
    js = re.sub(r"export const islandBase = [^\n]+", "export const islandBase = '/island/base.webp'", js)
    print('base → ostrov, full → náhled pro sdílení')

    for png in sorted(src.glob('*.png')):
        name = png.stem
        if name in ('full', 'base'):
            continue
        if f"id: '{name}'" not in js:
            print(f'{name}: na ostrově takový objekt není, přeskakuju')
            continue
        thing, shadow = split(Image.open(png).convert('RGBA'))
        points, _ = hotspot(thing)
        if not points:
            print(f'{name}: vrstva je prázdná, přeskakuju')
            continue
        thing.save(OUT / f'{name}.webp', 'WEBP', quality=85, method=6)
        shadow.save(OUT / f'{name}-stin.webp', 'WEBP', quality=85, method=6)
        js = set_field(js, name, 'render', f"'/island/{name}.webp'")
        js = set_field(js, name, 'hotspot', f"'{points}'")
        print(f'{name} → předmět + stín + klikací plocha')

    ISLAND_JS.write_text(js)
    print('Hotovo. Zkontroluj web přes npm run dev.')


if __name__ == '__main__':
    main()
