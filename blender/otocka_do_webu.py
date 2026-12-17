# Převede snímky otočky (PNG z otocka.py) na WebP pro web.
# Všechny snímky jedné otočky ořízne na společný rámeček, aby kytka neposkakovala.
#   python3 blender/otocka_do_webu.py ~/Desktop/Blender/otocka/tulipan tulipan
# Výsledek: public/renders/otocka/<jméno>/00.webp … a rozměry v src/data/otocka.json.
import sys, json, os, glob
from PIL import Image

src, name = sys.argv[1], sys.argv[2]
HEIGHT = int(sys.argv[3]) if len(sys.argv) > 3 else 820
out = os.path.join(os.path.dirname(__file__), '..', 'public', 'renders', 'otocka')
files = sorted(glob.glob(os.path.join(os.path.expanduser(src), '*.png')))
frames = [Image.open(f).convert('RGBA') for f in files]

box = None
for im in frames:
    b = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    if b: box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
pad = 12
box = (max(0, box[0] - pad), max(0, box[1] - pad), min(frames[0].width, box[2] + pad), min(frames[0].height, box[3] + pad))
w, h = box[2] - box[0], box[3] - box[1]
scale = min(1, HEIGHT / h)
size = (round(w * scale), round(h * scale))

os.makedirs(os.path.join(out, name), exist_ok=True)
total = 0
for i, im in enumerate(frames):
    p = os.path.join(out, name, f'{i:02d}.webp')
    im.crop(box).resize(size, Image.LANCZOS).save(p, 'WEBP', quality=82, method=6, alpha_quality=90)
    total += os.path.getsize(p)

mp = os.path.join(os.path.dirname(__file__), '..', 'src', 'data', 'otocka.json')
manifest = json.load(open(mp)) if os.path.exists(mp) else {}
manifest[name] = {'count': len(frames), 'w': size[0], 'h': size[1]}
json.dump(manifest, open(mp, 'w'), indent=2)
print(f'{name}: {len(frames)} snímků {size[0]}×{size[1]}, celkem {total // 1024} KB')
