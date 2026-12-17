# Otočka pro web: vyrenderuje scénu dokola (např. 48 snímků po 7,5°) s průhledným pozadím.
# Na webu se z těch snímků skládá kytka, která levituje a jde točit tažením.
#
# Spouští se v Terminálu, Blender se neotevírá:
#   /Applications/Blender.app/Contents/MacOS/Blender -b ~/Desktop/Blender/tulip.blend \
#     --python blender/otocka.py -- --out ~/Desktop/Blender/otocka/tulipan --hide Plane.003 \
#     --hdri ~/Downloads/studio_small_05_4k.exr --pivot 0 0
#
# --hide     objekty, které se nerenderují (pozadí, podlaha)
# --pivot    x y středu, kolem kterého se scéna točí (střed ostrůvku / květináče)
# --frames   kolik snímků na celou otočku (výchozí 48)
# --only     jen vybrané snímky na zkoušku, např. --only 0 12 24 36
# --res --samples  rozlišení a kvalita (výchozí 900 px, 96 vzorků)
# --zoom     >1 oddálí kameru, aby se při otáčení nic neuřízlo
# --arc      místo celého kolečka jen výkyv o tolik stupňů (scéna dělaná na pohled zepředu)
import bpy, sys, math, argparse, os

a = argparse.ArgumentParser()
a.add_argument('--out', required=True)
a.add_argument('--hide', nargs='*', default=[])
a.add_argument('--hdri')
a.add_argument('--pivot', nargs=2, type=float, default=[0, 0])
a.add_argument('--frames', type=int, default=48)
a.add_argument('--only', nargs='*', type=int)
a.add_argument('--res', type=int, default=900)
a.add_argument('--samples', type=int, default=96)
a.add_argument('--zoom', type=float, default=1.0)
a.add_argument('--arc', type=float, default=360)
args = a.parse_args(sys.argv[sys.argv.index('--') + 1:])

scene = bpy.context.scene
r = scene.render
r.engine = 'CYCLES'
r.film_transparent = True
r.resolution_x = r.resolution_y = args.res
r.resolution_percentage = 100
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices: d.use = True
    scene.cycles.device = 'GPU'
except Exception as e:
    print('GPU nejde, renderuju na CPU:', e)

if args.hdri:
    for n in scene.world.node_tree.nodes:
        if n.type == 'TEX_ENVIRONMENT':
            n.image = bpy.data.images.load(os.path.expanduser(args.hdri), check_existing=True)

for name in args.hide:
    o = bpy.data.objects.get(name)
    if o: o.hide_render = True

# Kamera se oddálí od středu, aby se při otáčení nic neuřízlo.
cam = scene.camera
if args.zoom != 1.0:
    if cam.data.type == 'ORTHO':
        cam.data.ortho_scale *= args.zoom
    else:
        cam.data.lens /= args.zoom

pivot = bpy.data.objects.new('otocka_pivot', None)
scene.collection.objects.link(pivot)
pivot.location = (args.pivot[0], args.pivot[1], 0)
for o in list(scene.objects):
    if o.type in ('MESH', 'CURVE', 'EMPTY') and o is not pivot and o.parent is None and not o.hide_render:
        mw = o.matrix_world.copy()
        o.parent = pivot
        o.matrix_world = mw

os.makedirs(os.path.expanduser(args.out), exist_ok=True)
frames = args.only if args.only else range(args.frames)
for i in frames:
    if args.arc >= 360:
        angle = 360 * i / args.frames
    else:
        angle = -args.arc / 2 + args.arc * i / (args.frames - 1)
    pivot.rotation_euler[2] = math.radians(angle)
    r.filepath = os.path.join(os.path.expanduser(args.out), f'{i:02d}.png')
    bpy.ops.render.render(write_still=True)
    print('HOTOVO', r.filepath, flush=True)
