"""Shared by every playing piece that is not a rigged sculpt: coloured mesh parts, export and the picker portrait.
Axes: front is -y (three.js +z), z up. Nodes named wheel* roll with the distance walked, spin* turn all the time."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
OUTP = os.path.join(OUT, "pieces"); os.makedirs(OUTP, exist_ok=True)
SLOTS = {"paint": (.0, .22), "matte": (0, .75), "shine": (1, .24), "glass": (0, .06), "glow": (0, .4)}
def slot(n):
    m = bpy.data.materials.get("pc_"+n)
    if m: return m
    m = plain("pc_"+n, (1,1,1), SLOTS[n][1], SLOTS[n][0]); nt = m.node_tree; p = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    v = nt.nodes.new("ShaderNodeVertexColor"); v.layer_name = "Col"; nt.links.new(v.outputs[0], p.inputs["Base Color"])
    if n == "paint": p.inputs["Coat Weight"].default_value = 1; p.inputs["Coat Roughness"].default_value = .04
    if n == "glow": nt.links.new(v.outputs[0], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = .7
    return m
def hexc(h): # sRGB hex to linear
    return tuple(((c/12.92) if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4)))
C_ = lambda c: hexc(c) if isinstance(c, str) else c
def chaikin(p, n=2):
    p = [np.array(q, float) for q in p]
    for _ in range(n): p = [r for a, b in zip(p, p[1:]+p[:1]) for r in (a*.75+b*.25, a*.25+b*.75)]
    return [tuple(q) for q in p]

class Part:
    """One node. add() takes any bmesh and gives its faces a material and a colour."""
    def __init__(s, name="body", at=(0,0,0)): s.name, s.at, s.V, s.F, s.K, s.SM = name, Vector(at), [], [], [], []
    def add(s, bm, mat, col, M=I, angle=35, both=False):
        for N in ((M, S((-1,1,1,1)) @ M) if both else (M,)):
            b = bm.copy(); b.transform(N)
            if N.determinant() < 0: bmesh.ops.reverse_faces(b, faces=b.faces[:])
            b.verts.index_update(); o = len(s.V); s.V += [v.co.copy() for v in b.verts]
            for f in b.faces: s.F.append([o+v.index for v in f.verts]); s.K.append((mat, C_(col)))
            b.free()
        bm.free(); return s
    def box(s, c, size, mat, col, bevel=.0, rot=None, seg=2, **k):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.transform(b, matrix=S((*size,1)), verts=b.verts)
        if bevel: bmesh.ops.bevel(b, geom=b.edges[:], offset=bevel, segments=seg, affect='EDGES', profile=.5)
        return s.add(b, mat, col, T(c) @ (rot or I), **k)
    def ball(s, c, r, mat, col, rot=None, u=20, v=12, **k):
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=u, v_segments=v, radius=1); r = r if isinstance(r, tuple) else (r,)*3
        return s.add(b, mat, col, T(c) @ (rot or I) @ S((*r,1)), **k)
    def lathe(s, prof, mat, col, M=I, n=28, **k):
        b = bmesh.new(); rings = [[b.verts.new((0,0,z))] if r < 1e-5 else [b.verts.new((r*math.cos(a*math.tau/n), r*math.sin(a*math.tau/n), z)) for a in range(n)] for r, z in prof]
        for A, B in zip(rings, rings[1:]):
            for i in range(n):
                j = (i+1) % n
                if len(A) == 1 and len(B) == 1: break
                b.faces.new((A[0],B[j],B[i]) if len(A) == 1 else (A[i],A[j],B[0]) if len(B) == 1 else (A[i],A[j],B[j],B[i]))
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); return s.add(b, mat, col, M, **k)
    def cyl(s, a, b, r, mat, col, r2=None, n=18, **k):
        a, b = Vector(a), Vector(b); d = b-a; r2 = r if r2 is None else r2
        return s.lathe([(0,0),(r,0),(r2,d.length),(0,d.length)], mat, col, T(a) @ d.to_track_quat('Z','Y').to_matrix().to_4x4(), n, **k)
    def tube(s, pts, radii, mat, col, n=8, caps=True, **k):
        b = bmesh.new(); pts = [Vector(p) for p in pts]; radii = radii if hasattr(radii, "__len__") else [radii]*len(pts); rr = []; up = None
        for i, p in enumerate(pts):
            d = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); x = (up if up is not None else (Vector((1,0,0)) if abs(d.x) < .9 else Vector((0,1,0)))); x = (x-d*x.dot(d)).normalized(); up = x; y = d.cross(x)
            rr.append([b.verts.new(p+(x*math.cos(a*math.tau/n)+y*math.sin(a*math.tau/n))*radii[i]) for a in range(n)])
        for A, B in zip(rr, rr[1:]):
            for i in range(n): b.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
        if caps: b.faces.new(rr[0][::-1]); b.faces.new(rr[-1])
        return s.add(b, mat, col, **k)
    def plate(s, poly, depth, mat, col, M=I, bevel=0, **k):
        """flat outline in (x,z), extruded along y and centred"""
        b = bmesh.new(); f = b.faces.new([b.verts.new((x,-depth/2,z)) for x, z in poly]); r = bmesh.ops.extrude_face_region(b, geom=[f]); bmesh.ops.translate(b, vec=(0,depth,0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        if bevel: bmesh.ops.bevel(b, geom=[e for e in b.edges if abs(e.verts[0].co.y-e.verts[1].co.y) < 1e-6], offset=bevel, segments=2, affect='EDGES', profile=.5)
        bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); return s.add(b, mat, col, M, **k)
    def object(s, scale=1, angle=38):
        me = bpy.data.meshes.new(s.name); me.from_pydata([(v-s.at)*scale for v in s.V], [], s.F); used = [n for n in SLOTS if any(k[0] == n for k in s.K)]
        for n in used: me.materials.append(slot(n))
        me.polygons.foreach_set("material_index", [used.index(k[0]) for k in s.K]); me.update(); at = me.color_attributes.new("Col","FLOAT_COLOR","CORNER"); cols = []
        for f, k in zip(me.polygons, s.K): cols += [*k[1],1]*len(f.vertices)
        at.data.foreach_set("color", cols); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5*scale)
        for f in bm.faces: f.smooth = True
        for e in bm.edges: e.smooth = e.calc_face_angle(3) < math.radians(angle)
        bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(s.name, me); scene.collection.objects.link(ob); ob.location = s.at*scale; return ob

# ---------- portraits ----------
def studio():
    scene.render.engine = "CYCLES"; scene.cycles.samples = 48; scene.cycles.use_denoising = True; scene.render.film_transparent = True; scene.render.resolution_x = scene.render.resolution_y = 256
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.get_devices()
        for d in pr.devices: d.use = True
        scene.cycles.device = "GPU"
    except Exception as e: print("CPU", e)
    scene.view_settings.view_transform = "Khronos PBR Neutral"
    w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = -1; nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements
    e[0].color = (.30,.22,.15,1); e[1].color = (.75,.88,1,1); a = e.new(.49); a.color = (.42,.34,.26,1); a = e.new(.52); a.color = (.95,.95,.95,1); bg.inputs[1].default_value = .75
    for loc, en, size in (((-2.2,-2.6,3.2),70,1.6),((2.8,-1.2,1.6),22,2.2),((.6,2.8,2.6),70,1.4)):
        l = bpy.data.lights.new("a","AREA"); l.energy = en; l.size = size; o = bpy.data.objects.new("a", l); scene.collection.objects.link(o); o.location = loc; o.visible_glossy = loc[0] < 0; o.rotation_euler = (Vector((0,0,.2))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(c); scene.camera = c; c.data.angle = math.radians(24); return c
_cam = None
def portrait(name, obs, yaw=36, pitch=14, crop=1, mid=None, out=None):
    """crop below 1 moves in on the top of the piece, for faces"""
    global _cam; _cam = _cam or studio(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = np.array([tuple(o.matrix_world @ v.co) for o in obs if o.type == "MESH" for v in o.evaluated_get(dg).data.vertices])
    for o in scene.objects: o.hide_render = o.type in ("MESH","ARMATURE") and o not in obs
    a, p = math.radians(yaw), math.radians(pitch); f = Vector((math.sin(a)*math.cos(p), -math.cos(a)*math.cos(p), math.sin(p))); q = f.to_track_quat('Z','Y'); m = np.array(q.to_matrix()); P = pts@m
    lo, hi = P.min(0), P.max(0); h = hi[:2]-lo[:2]; r = max(h)*crop/2*(.98 if crop == 1 else 1.0); c = (lo+hi)/2
    if crop < 1: c[1] = hi[1]-r*.94; top = P[P[:,1] > hi[1]-2*r]; c[0] = (top[:,0].min()+top[:,0].max())/2 if mid is None else mid
    w = Vector(m@c); _cam.location = w+f*((r/math.tan(_cam.data.angle/2))+(hi[2]-lo[2])/2*(1 if crop == 1 else .4)); _cam.rotation_euler = q.to_euler()
    ims = scene.render.image_settings; ims.file_format = "WEBP" if not out else "PNG"; ims.color_mode = "RGBA"; ims.quality = 88; scene.render.filepath = out or os.path.join(OUTP, name+".webp"); bpy.ops.render.render(write_still=True)
CHECK = os.environ.get("CHECK") # a folder for extra views while modelling
def ship(name, parts, scale=1, angle=38, **kw):
    obs = [p.object(scale, angle) for p in parts]; bpy.context.view_layer.update()
    global OUT; export(os.path.join("pieces", name), obs); portrait(name, obs, **kw)
    if CHECK: portrait(name, obs, yaw=36+150, pitch=20, out=os.path.join(CHECK, name+"-b.png"))
    for o in obs: bpy.data.objects.remove(o)
def wanted(n): i = sys.argv.index("--")+1 if "--" in sys.argv else len(sys.argv); a = sys.argv[i:]; return not a or n in a
