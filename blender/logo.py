"""The Omani Monopoly logo: a game die that is also an Omani fort, in the red, white and green of the flag.
Run: blender -b -P blender/logo.py -- OUT_DIR [samples] [icon|maskable|mark]"""
import bpy, sys, math
from mathutils import Vector
OUT, *rest = sys.argv[sys.argv.index('--') + 1:]; SAMPLES = int(rest[0]) if rest else 128
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; C = bpy.context.collection

def mat(name, hexa, rough=.45, metal=0, coat=0):
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]; c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; return m
WHITE, RED, FLOOR, GREEN, GOLD = mat('white', '#fffaf0', .32, 0, .5), mat('red', '#c4101b', .35, 0, .3), mat('floor', '#c30f1c', .62), mat('green', '#06733a', .34, 0, .4), mat('gold', '#f3bd48', .3, .72)

def finish(o, m, bev=0, seg=5):
    o.data.materials.append(m)
    if bev: d = o.modifiers.new('b', 'BEVEL'); d.width = bev; d.segments = seg; d.limit_method = 'ANGLE'; d.angle_limit = math.radians(35)
    for p in o.data.polygons: p.use_smooth = True
    if bev: o.modifiers.new('n', 'WEIGHTED_NORMAL').keep_sharp = True
    return o
def box(x, y, z, w, d, h, m, bev=.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + h / 2)); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(scale=True); return finish(o, m, bev)
def slab(pts, depth, m, M, bev=.02):
    """A flat outline (u across, v up) pushed out by depth and placed with M."""
    n = len(pts); v = [(x, 0, y) for x, y in pts] + [(x, -depth, y) for x, y in pts]
    me = bpy.data.meshes.new('s'); me.from_pydata(v, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)])
    o = bpy.data.objects.new('s', me); C.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    o.matrix_world = M; return finish(o, m, bev)
def arch(w, h, n=28):
    """A pointed Omani arch: straight sides, then two arcs meeting at a point."""
    r = w * .62; cx = r - w / 2; top = math.sqrt(r * r - cx * cx); s = h - top; a = math.acos(cx / r)
    right = [(-cx + r * math.cos(a * k / n), s + r * math.sin(a * k / n)) for k in range(n + 1)]
    return [(-w / 2, 0), (w / 2, 0)] + right + [(-x, y) for x, y in reversed(right[:-1])]
from mathutils import Matrix
H = 1.0 # half the die
FRONT = lambda x=0, z=0, out=0: Matrix.Translation((x, -H - out, z))
RIGHT = lambda x=0, z=0, out=0: Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Translation((x, -H - out, z))

# the die
box(0, 0, 0, 2, 2, 2, WHITE, .17).modifiers['b'].segments = 10
# battlements: a stepped merlon on each side and a taller one on each corner
def merlon(x, y, turn):
    p = [(-.235, 0), (.235, 0), (.235, .17), (.15, .17), (.15, .31), (0, .43), (-.15, .31), (-.15, .17), (-.235, .17)]
    M = Matrix.Translation((x, y, 1.97)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation((0, .1, 0)); slab(p, .2, WHITE, M, .035)
E = .83
for q in range(4): merlon(*(Matrix.Rotation(q * math.pi / 2, 2) @ Vector((0, -E))), q * math.pi / 2)
for x in (-.76, .76):
    for y in (-.76, .76):
        box(x, y, 1.97, .4, .4, .2, WHITE, .045); box(x, y, 2.1, .25, .25, .22, WHITE, .04)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=.165, radius2=0, depth=.15, location=(x, y, 2.37), rotation=(0, 0, math.pi / 4)); finish(bpy.context.object, WHITE, .02)
box(0, 0, 1.97, 1.44, 1.44, .06, GOLD, .015)
# the door on the left face
slab(arch(1.18, 1.64), .07, GOLD, FRONT(0, .05, -.01), .025); slab(arch(.94, 1.47), .06, GREEN, FRONT(0, .05, .06), .02)
box(0, -H - .115, .05, .035, .03, 1.38, GOLD, .008)
for x in (-.25, .25):
    for z in (.32, .66, 1):
        k = [((.115 if i % 2 else .083) * math.cos(math.pi * i / 8), (.115 if i % 2 else .083) * math.sin(math.pi * i / 8)) for i in range(16)]; slab(k, .03, GOLD, FRONT(x, z, .115), .006)
# five pips on the right face
for x, z in ((-.5, .5), (.5, .5), (0, 1), (-.5, 1.5), (.5, 1.5)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.205, segments=48, ring_count=24); o = bpy.context.object; o.scale = (1, .22, 1); bpy.ops.object.transform_apply(scale=True); o.matrix_world = RIGHT(x, z, 0); finish(o, RED)
# the ground: red, with an eight-pointed star in gold
floor = box(0, 0, -.5, 60, 60, .5, FLOOR, 0); floor.visible_diffuse = False; FLOOR.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
def star(r, n=16): return [((r if i % 2 == 0 else r * .765) * math.cos(math.pi * i / 8 + math.pi / 8), (r if i % 2 == 0 else r * .765) * math.sin(math.pi * i / 8 + math.pi / 8)) for i in range(n)]
FLAT = lambda z: Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
base = [slab(star(2.12), .05, GOLD, FLAT(.05), .012), slab(star(2.0), .06, RED, FLAT(.06), .012)]
for o in base: o.visible_diffuse = False

def light(loc, size, watt, col=(1, 1, 1)):
    d = bpy.data.lights.new('l', 'AREA'); d.size = size; d.energy = watt; d.color = col; o = bpy.data.objects.new('l', d); C.objects.link(o); o.location = loc; o.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light((-5, -7, 8), 4, 760, (1, .97, .92)); light((8, -3, 4), 5, 120, (1, .96, .93)); light((1, 6, 9), 5, 300)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, .93, .88, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); C.objects.link(co); S.camera = co; cam.lens = 85
AIM = Vector((0, 0, 1.07)); DIR = Vector((.86, -1, .72)).normalized(); co.location = AIM + DIR * 17; co.rotation_euler = (-DIR).to_track_quat('-Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.view_settings.exposure = 0
def shot(name, sensor, size, clear=False):
    cam.sensor_width = sensor; S.render.film_transparent = clear; floor.visible_camera = not clear; S.render.resolution_x = S.render.resolution_y = size
    S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA' if clear else 'RGB'; S.render.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
for name, view, size in (('icon', 21.5, 1024), ('maskable', 27, 1024), ('mark', 23.5, 1024)):
    if len(rest) < 2 or name == rest[1]: shot(name, view, size, name == 'mark')
print('BUILT logo')
