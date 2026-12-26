"""Shared modelling helpers for every Bilad asset. Axes: x right, y inward from the road, z up."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, noise
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "models")
random.seed(7); noise.seed_set(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
T, R, S = Matrix.Translation, Matrix.Rotation, Matrix.Diagonal
I = Matrix.Identity(4)

# ---------- materials: colour, metal, rough, procedural kind ----------
MATS = {
 "stone": ((.80,.69,.53), 0, .8, "stone"), "stone2": ((.88,.80,.67), 0, .75, "stone"),
 "marble": ((.80,.76,.69), 0, .35, "marble"), "recess": ((.20,.115,.06), 0, .8, None),
 "tile": ((.03,.17,.25), 0, .35, None), "gold": ((.95,.62,.20), 1, .28, None),
 "bronze": ((.72,.45,.17), 1, .42, None), "wood": ((.13,.045,.02), 0, .5, "wood"),
 "wood2": ((.30,.125,.05), 0, .45, "wood"), "brass": ((.86,.60,.26), 1, .32, None),
 "silver": ((.82,.82,.80), 1, .3, None), "mud": ((.56,.36,.21),0,.9,"stone"), "mud2": ((.68,.47,.29),0,.9,"stone"), "white": ((.86,.83,.76),0,.7,"plaster"), "cream": ((.84,.72,.53),0,.8,"plaster"),
 "sand": ((.80,.57,.33),0,1,"noise2"), "sandpath": ((.70,.53,.35),0,1,"noise2"), "rock": ((.27,.175,.115),0,1,"rock"), "rock2": ((.44,.31,.20),0,1,"rock"), "greyrock": ((.36,.28,.22),0,1,"rock"), "gravel": ((.40,.27,.17),0,1,"rock"), "rubble": ((.36,.24,.15),0,1,"rubble"), "dune": ((.72,.33,.12),0,1,"noise2"),
 "fort": ((.64,.43,.25),0,.9,"mud"), "peachfort": ((.70,.38,.20),0,.9,"mud"), "ochrefort": ((.66,.40,.18),0,.9,"stone"), "palefort": ((.68,.50,.34),0,.9,"mud"), "redmud": ((.52,.27,.16),0,.9,"mud"), "opera": ((.82,.75,.63),0,.7,"stone"), "schoolgrey": ((.16,.16,.17),0,.8,None), "craneblue": ((.05,.22,.50),0,.5,None), "hull": ((.03,.06,.14),0,.5,None), "tileblue": ((.03,.17,.36),0,.3,"tiles"), "goldpaint": ((.72,.42,.07),0,.45,None), "sandhouse": ((.74,.60,.44),0,.85,"plaster"), "pinkstone": ((.62,.36,.24),0,.8,"stone"), "camel": ((.62,.40,.22),0,.9,"noise"), "flower": ((.55,.03,.10),0,.9,"noise"), "sea": ((.018,.20,.27),0,.1,"noise2"), "blue": ((.05,.19,.48),0,.4,None), "teal": ((.03,.33,.34),0,.4,None),
 "red": ((.52,.05,.04),0,.6,None), "sail": ((.92,.84,.68),0,.8,None), "cloth": ((.40,.05,.06),0,.95,None), "black": ((.03,.025,.02),0,.6,None), "dark": ((.09,.05,.03),0,.8,None), "glass": ((.05,.13,.17),0,.1,None), "solar": ((.012,.035,.13),0,.2,None), "steel": ((.55,.57,.58),1,.4,None),
 "yellow": ((.85,.52,.05),0,.5,None), "orange": ((.80,.25,.04),0,.6,None), "leaf": ((.10,.22,.05),0,.9,"noise"), "road": ((.47,.36,.26),0,.7,"paver"), "curb": ((.80,.70,.54),0,.7,"stone"), "terr": ((.62,.42,.26),0,.9,"noise2"), "wgreen": ((.16,.36,.20),0,.6,None), "grass": ((.12,.21,.05), 0, .95, "noise"),
 "asphalt": ((.11,.11,.12),0,.9,"noise2"), "signpurple": ((.26,.02,.17),0,.6,None), "terracotta": ((.50,.15,.075),0,.7,"plaster"), "peach": ((.86,.40,.20),0,.7,None), "mallbrown": ((.24,.055,.032),0,.6,None), "skyglass": ((.16,.42,.56),0,.1,None), "gem": ((.42,.80,.95),0,.1,None), "sign": ((.95,.95,.93),0,.7,None), "signblue": ((.02,.20,.27),0,.3,None), "butter": ((.86,.66,.36),0,.8,"plaster"), "ochre": ((.86,.40,.03),0,.7,"plaster"), "maroon": ((.22,.02,.025),0,.6,None), "sandstone": ((.72,.48,.31),0,.8,"paver"), "saffron": ((.95,.28,.03),0,.8,None), "flag": ((.02,.25,.07),0,.8,None), "purewhite": ((.95,.95,.93),0,.7,None), "track": ((.55,.10,.08),0,.9,None), "pitch": ((.09,.33,.07),0,.95,"noise2"), "mosaic": ((.02,.20,.27),0,.3,None),
 "hedge": ((.05,.12,.03), 0, .95, "noise"), "slab": ((.86,.78,.64), 0, .4, "marble"),
}
NAMES = list(MATS); mats = {}
def make_mat(n):
    col, metal, rough, kind = MATS[n]
    m = bpy.data.materials.new(n); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N("ShaderNodeOutputMaterial"); em = N("ShaderNodeEmission"); L(em.outputs[0], out.inputs[0])
    ao = N("ShaderNodeAmbientOcclusion"); ao.samples = 24; ao.inputs["Distance"].default_value = .45
    ramp = N("ShaderNodeValToRGB"); L(ao.outputs["AO"], ramp.inputs[0])
    ramp.color_ramp.elements[0].color = (.26,.17,.13,1); ramp.color_ramp.elements[1].color = (1,1,1,1)
    ramp.color_ramp.elements[1].position = .9
    mul = N("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"
    rgb = N("ShaderNodeRGB"); rgb.outputs[0].default_value = (*col, 1); src = rgb.outputs[0]
    if kind:
        geo = N("ShaderNodeNewGeometry"); mp = N("ShaderNodeMapping"); L(geo.outputs["Position"], mp.inputs[0])
        if kind == "wood": mp.inputs["Scale"].default_value = (1.5, 1.5, 14)
        nz = N("ShaderNodeTexNoise"); L(mp.outputs[0], nz.inputs["Vector"])
        nz.inputs["Scale"].default_value = {"stone":9,"marble":3.5,"wood":5,"noise":22,"plaster":6,"noise2":5,"rock":7,"paver":6,"mud":4,"rubble":9,"tiles":30}[kind]
        nz.inputs["Detail"].default_value = 8
        r2 = N("ShaderNodeValToRGB"); L(nz.outputs[0], r2.inputs[0])
        lo = {"stone":.80,"marble":.86,"wood":.5,"noise":.55,"plaster":.88,"noise2":.82,"rock":.50,"paver":.8,"mud":.74,"rubble":.6,"tiles":.6}[kind]
        r2.color_ramp.elements[0].position=.32; r2.color_ramp.elements[1].position=.68
        r2.color_ramp.elements[0].color=(lo,lo*.98,lo*.94,1); r2.color_ramp.elements[1].color=(1.0,1.0,1.0,1)
        m2 = N("ShaderNodeVectorMath"); m2.operation="MULTIPLY"; L(src,m2.inputs[0]); L(r2.outputs[0],m2.inputs[1]); src=m2.outputs[0]
        if kind == "paver":
            br=N("ShaderNodeTexBrick"); L(geo.outputs["Position"],br.inputs["Vector"]); br.inputs["Scale"].default_value=7
            br.inputs["Color1"].default_value=(1,1,1,1); br.inputs["Color2"].default_value=(.80,.78,.74,1); br.inputs["Mortar"].default_value=(.5,.46,.42,1); br.inputs["Mortar Size"].default_value=.014
            m4=N("ShaderNodeVectorMath"); m4.operation="MULTIPLY"; L(src,m4.inputs[0]); L(br.outputs[0],m4.inputs[1]); src=m4.outputs[0]
        if kind in ("rubble","tiles"):   # dry stone, or small glazed tiles
            vo=N("ShaderNodeTexVoronoi"); vo.feature="DISTANCE_TO_EDGE"; ms=N("ShaderNodeMapping"); ms.inputs["Scale"].default_value=(1,1,1.9) if kind=="rubble" else (1,1,1); L(geo.outputs["Position"],ms.inputs[0]); L(ms.outputs[0],vo.inputs["Vector"]); vo.inputs["Scale"].default_value=24 if kind=="rubble" else 60
            mr=N("ShaderNodeMapRange"); L(vo.outputs["Distance"],mr.inputs[0]); mr.inputs[1].default_value=0; mr.inputs[2].default_value=.10; mr.inputs[3].default_value=.30 if kind=="rubble" else .7; mr.inputs[4].default_value=1.12
            m5=N("ShaderNodeVectorMath"); m5.operation="SCALE"; L(src,m5.inputs[0]); L(mr.outputs[0],m5.inputs["Scale"]); src=m5.outputs[0]
        if kind == "mud":     # rain streaks down old plaster
            ms=N("ShaderNodeMapping"); ms.inputs["Scale"].default_value=(16,16,1.6); L(geo.outputs["Position"],ms.inputs[0]); n5=N("ShaderNodeTexNoise"); n5.inputs["Detail"].default_value=5; n5.inputs["Scale"].default_value=1; L(ms.outputs[0],n5.inputs["Vector"])
            mr=N("ShaderNodeMapRange"); L(n5.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.65; mr.inputs[3].default_value=.84; mr.inputs[4].default_value=1.04
            m5=N("ShaderNodeVectorMath"); m5.operation="SCALE"; L(src,m5.inputs[0]); L(mr.outputs[0],m5.inputs["Scale"]); src=m5.outputs[0]
        if kind == "stone":   # masonry courses
            sep=N("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"],sep.inputs[0])
            fr=N("ShaderNodeMath"); fr.operation="PINGPONG"; L(sep.outputs[2],fr.inputs[0]); fr.inputs[1].default_value=.026
            lt=N("ShaderNodeMapRange"); L(fr.outputs[0],lt.inputs[0]); lt.inputs[1].default_value=0; lt.inputs[2].default_value=.005; lt.inputs[3].default_value=.86; lt.inputs[4].default_value=1
            m3=N("ShaderNodeVectorMath"); m3.operation="SCALE"; L(src,m3.inputs[0]); L(lt.outputs[0],m3.inputs["Scale"]); src=m3.outputs[0]
    L(src, mul.inputs[0]); L(ramp.outputs[0], mul.inputs[1]); L(mul.outputs[0], em.inputs[0])
    return m
for n in NAMES: mats[n] = make_mat(n)

# ---------- geometry accumulator ----------
class Build:
    def __init__(s): s.bm = bmesh.new()
    def take(s, src, M, mat, smooth=False):
        src.transform(M)
        if M.determinant() < 0: bmesh.ops.reverse_faces(src, faces=src.faces[:])
        for f in src.faces: f.material_index = NAMES.index(mat); f.smooth = smooth
        me = bpy.data.meshes.new("t"); src.to_mesh(me); src.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)
    def box(s, c, size, mat, M=I, bevel=0):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
        bmesh.ops.transform(b, matrix=T((c[0],c[1],c[2]+size[2]/2)) @ S((*size,1)), verts=b.verts)
        if bevel: bmesh.ops.bevel(b, geom=b.edges[:], offset=bevel, segments=2, affect='EDGES', profile=.6)
        s.take(b, M, mat)
    def lathe(s, prof, segs, mat, M=I, smooth=True, rot=0):
        b = bmesh.new(); rings=[]
        for r,z in prof:
            rings.append([b.verts.new((0,0,z))] if r<1e-5 else [b.verts.new((r*math.cos(rot+a*math.tau/segs), r*math.sin(rot+a*math.tau/segs), z)) for a in range(segs)])
        for A,B in zip(rings, rings[1:]):
            for i in range(segs):
                j=(i+1)%segs
                if len(A)==1 and len(B)==1: break
                if len(A)==1: b.faces.new((A[0],B[j],B[i]))
                elif len(B)==1: b.faces.new((A[i],A[j],B[0]))
                else: b.faces.new((A[i],A[j],B[j],B[i]))
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); s.take(b, M, mat, smooth)
    def shape(s, loops, depth, mat, M=I):
        """2D loops in (x,z); nested loops are holes; extruded along y, centred."""
        cu = bpy.data.curves.new("c","CURVE"); cu.dimensions="2D"; cu.fill_mode="BOTH"; cu.extrude=depth/2
        for lp in loops:
            sp=cu.splines.new("POLY"); sp.points.add(len(lp)-1); sp.use_cyclic_u=True
            for p,(x,z) in zip(sp.points,lp): p.co=(x,z,0,1)
        ob=bpy.data.objects.new("c",cu); scene.collection.objects.link(ob)
        dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        b=bmesh.new(); b.from_mesh(me); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
        bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=1e-4); bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        s.take(b, M @ R(math.pi/2,4,'X'), mat)
    def object(s, name):
        me=bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free()
        for n in NAMES: me.materials.append(mats[n])
        ob=bpy.data.objects.new(name,me); scene.collection.objects.link(ob); return ob

def arch(x, w, z0, spring, peak, n=7):
    """pointed arch outline"""
    h=w/2; rise=peak-spring; rad=(rise*rise+h*h)/(2*h); a1=math.asin(min(1,rise/rad)) if rad>=rise else math.pi/2
    if rad<h: a1=math.pi-a1
    right=[(x+h-rad+rad*math.cos(a1*i/n), spring+rad*math.sin(a1*i/n)) for i in range(n+1)]
    left=[(2*x-px,pz) for px,pz in reversed(right[:-1])]
    return [(x+h,z0)]+right+left+[(x-h,z0)]
def smooth_prof(p, n=5):
    out=[]
    for i in range(len(p)-1):
        a=p[max(i-1,0)];b=p[i];c=p[i+1];d=p[min(i+2,len(p)-1)]
        for k in range(n):
            t=k/n; out.append(tuple(max(0,.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3)) for j in (0,1)))
    return out+[p[-1]]
MERLON=[(-.95,0),(.95,0),(.95,.9),(.62,.9),(.62,1.7),(.3,1.7),(0,2.6),(-.3,1.7),(-.62,1.7),(-.62,.9),(-.95,.9)]


def plain(name,col,rough=.7,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value=(*col,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metal; return m
def mesh_obj(name,bm,ms):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in ms]
    ob=bpy.data.objects.new(name,me); scene.collection.objects.link(ob); return ob
def cycles():
    scene.render.engine="CYCLES"; scene.cycles.samples=10; scene.render.bake.margin=5
    try:
        pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="METAL"; pr.get_devices()
        for d in pr.devices: d.use=True
        scene.cycles.device="GPU"
    except Exception as e: print("CPU bake",e)
def bake(ob,res):
    for o in scene.objects: o.hide_render=o is not ob      # earlier models at the same spot must not shade this one
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0006); bpy.ops.object.mode_set(mode="OBJECT")
    img=bpy.data.images.new(ob.name+"_bake",res,res)
    for m in ob.data.materials:
        n=m.node_tree.nodes.new("ShaderNodeTexImage"); n.image=img; m.node_tree.nodes.active=n
    bpy.ops.object.bake(type="EMIT"); img.pack()
    uv=ob.data.uv_layers.active.data   # letters are finer than a texel, so they all read the middle of the largest face in their colour
    for nm in ("sign","signblue","signpurple"):
        fs=[p for p in ob.data.polygons if p.material_index==NAMES.index(nm)]
        if fs:
            big=max(fs,key=lambda p:p.area); c=sum((uv[l].uv for l in big.loop_indices),Vector((0,0)))/big.loop_total
            for p in fs:
                for l in p.loop_indices: uv[l].uv=c
    used=sorted({p.material_index for p in ob.data.polygons}); classes={}; new=[]; remap={}
    for u in used:
        _,metal,rough,_=MATS[NAMES[u]]; key=(metal,round(rough,1))
        if key not in classes:
            m=plain(f"{ob.name}_{'metal' if metal else 'matte'}_{key[1]}",(1,1,1),key[1],metal); t=m.node_tree.nodes.new("ShaderNodeTexImage"); t.image=img
            p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); m.node_tree.links.new(t.outputs[0],p.inputs["Base Color"]); classes[key]=len(new); new.append(m)
        remap[u]=classes[key]
    idx=[remap[p.material_index] for p in ob.data.polygons]; ob.data.materials.clear(); [ob.data.materials.append(m) for m in new]
    ob.data.polygons.foreach_set("material_index",idx); ob.data.update()

def export(name,obs,**kw):
    bpy.ops.object.select_all(action="DESELECT"); tris=0
    for o in obs:
        o.select_set(True)
        if o.type=="MESH": o.data.calc_loop_triangles(); tris+=len(o.data.loop_triangles)
    f=os.path.join(OUT,name+".glb"); os.makedirs(OUT,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=f,export_format="GLB",use_selection=True,export_image_format="WEBP",export_image_quality=84,export_yup=True,export_meshopt_compression_enable=True,export_apply=not kw.get("export_animations"),**kw)
    print("BUILT",name,tris,"tris",os.path.getsize(f)//1024,"KB")
