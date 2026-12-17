# Vyrenderuje ostrov po vrstvách pro web.
# Soubor .blend musí být uložený. Vrstvy se uloží do složky render/ vedle něj.
# Blender: Scripting → Open → tenhle soubor → Run Script. Render trvá několik minut.
# Chceš jen některé vrstvy? Uprav ONLY, např. ONLY = ['soucek', 'zsv'].

import bpy
import os

OBJECTS = ['story', 'soucek', 'zsv', 'umch', 'zahrada', 'mup', 'kontakt']
ONLY = None
PREVIEW = False          # True = rychlý náhled (malé rozlišení, málo vzorků)

scene = bpy.context.scene
layer = bpy.context.view_layer
blend_dir = bpy.path.abspath('//')
if not blend_dir:
    raise SystemExit('Nejdřív ulož .blend soubor (Cmd+S).')
out_dir = os.path.join(blend_dir, 'render')
os.makedirs(out_dir, exist_ok=True)

if PREVIEW:
    scene.render.resolution_percentage = 25
    scene.cycles.samples = 16

def show(names):
    for lc in layer.layer_collection.children:
        lc.exclude = lc.name not in names

def render(name, collections):
    show(collections)
    scene.render.filepath = os.path.join(out_dir, f'{name}.png')
    bpy.ops.render.render(write_still=True)
    print('hotovo:', name)

jobs = [('base', ['island', 'ground'])]
jobs += [(o, [o, 'catcher']) for o in OBJECTS]
jobs += [('full', ['island', 'ground'] + OBJECTS)]

for name, cols in jobs:
    if ONLY and name not in ONLY:
        continue
    render(name, cols)

show(['island', 'ground'] + OBJECTS)
print('Všechny vrstvy jsou ve složce', out_dir)
