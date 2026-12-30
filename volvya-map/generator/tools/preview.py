"""Preview from the BUILT files (reads DFF back, places them from world.pkl)."""
import bpy, sys, math, pickle, numpy as np
from pathlib import Path
sys.path.insert(0, "."); from vm.core import read_dff
B = Path("build"); W = pickle.load(open(B/"world.pkl", "rb")); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; MT, ME = {}, {}
def mat(tex, col):
    k = (tex, col)
    if k in MT: return MT[k]
    m = bpy.data.materials.new(tex); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; b = n["Principled BSDF"]; t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str((B/f"source/textures/{tex}.png").resolve()), check_existing=True); x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; x.inputs[7].default_value = tuple((c/255)**2.2 for c in col[:3])+(1,); L.new(t.outputs[0], x.inputs[6]); L.new(x.outputs[2], b.inputs["Base Color"]); g = tex.startswith("glass") or tex == "water"; b.inputs["Roughness"].default_value = .12 if g else .82; b.inputs["Metallic"].default_value = .35 if g else 0
    if tex.startswith("t_"): L.new(t.outputs[1], b.inputs["Alpha"])
    MT[k] = m; return m
def mesh(n):
    if n not in ME:
        d = read_dff(B/f"sa/dff/{n}.dff"); m = bpy.data.meshes.new(n); m.from_pydata(d["v"].tolist(), [], d["tri"].tolist()); u = m.uv_layers.new(); ix = d["tri"].reshape(-1); uv = d["uv"][ix].copy(); uv[:, 1] = 1-uv[:, 1]; u.data.foreach_set("uv", uv.reshape(-1)); [m.materials.append(mat(*q)) for q in d["mats"]]; m.polygons.foreach_set("material_index", d["tm"].astype(np.int32)); m.update(); (n[4:5] == "t" and n[5:].isdigit()) and m.shade_smooth(); ME[n] = m
    return ME[n]
def obj(n, x, y, z, r=0): o = bpy.data.objects.new(n, mesh(n)); o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(r)); sc.collection.objects.link(o); return o
def clear(): [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == "MESH"]
def setup():
    sc.render.engine = "CYCLES"; sc.cycles.samples = 14; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 12; sc.render.threads_mode = "AUTO"; sc.render.use_persistent_data = True
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.50, .68, .92, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
    s = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); s.data.energy = 3.6; s.data.angle = .01; s.data.color = (1, .93, .82); s.rotation_euler = (math.radians(50), 0, math.radians(-34)); sc.collection.objects.link(s); c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.clip_end = 9000; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .55
def shot(name, loc, tgt, lens=28, res=(1120, 630)):
    from mathutils import Vector; c = sc.camera; c.location = loc; c.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lens; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = str((B/f"preview/{name}.png").resolve()); bpy.ops.render.render(write_still=True); print("shot", name, flush=True)
def area(x0, y0, x1, y1, far=0):
    clear(); D = 125
    for n, x, y, z, r, i, g in W["flat"]:
        if i: continue
        if n == "vlv_water" or n[:5] == "vlv_t" and n[5:].isdigit(): ok = x0-far-D < x < x1+far+D and y0-far-D < y < y1+far+D
        else: ok = x0 < x < x1 and y0 < y < y1
        if ok: obj(n, x, y, z, r)
setup(); todo = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["street"]
for t in todo:
    if t == "street": area(-1500, -1200, -1000, -700, 300); shot("street", (-1352, -1086, 17.2), (-1230, -960, 34), 22)
    if t == "city": area(-2050, -1700, -350, -250, 700); shot("city", (-880, -1820, 330), (-1330, -900, 20), 26)
    if t == "village": x, y = -330, 1090; area(x-450, y-300, x+500, y+400, 900); shot("village", (x-150, y-60, W["h"][int((y+3000)/12.5), int((x+3000)/12.5)]+22), (x+60, y+30, 18), 26)
    if t == "bridge": area(-300, -1500, 800, -800, 900); shot("bridge", (330, -1420, 62), (60, -1040, 12), 26)
    if t == "airport": area(-2000, 1250, -700, 1800, 900); shot("airport", (-1330, 1270, 60), (-1180, 1480, 20), 26)
    if t.startswith("obj:"): n = t[4:]; clear(); o = obj("vlv_"+n, 0, 0, 0); r = max(o.dimensions); obj("vlv_pad_com", 0, 0, -.2); shot("obj_"+n, (r*.55, -r*1.15, r*.55), (0, 0, o.dimensions.z*.4), 30, (900, 620))
    if t.startswith("int:"):
        n = t[4:]; clear(); o = obj("vlv_"+n, 0, 0, 0); m = o.data
        import bmesh; b = bmesh.new(); b.from_mesh(m); H = max(v.co.z for v in b.verts); bmesh.ops.delete(b, geom=[f for f in b.faces if min(v.co.z for v in f.verts) > H-.25 or max(v.co.y for v in f.verts) < -o.dimensions.y/2+.55 and f.calc_center_median().z > .3], context="FACES"); b.to_mesh(m); b.free(); d = o.dimensions; shot(n, (0, -d.y*1.05, d.x*.62), (0, -.5, 0), 26, (900, 620))
    if t.startswith("sheet:"):
        import json; cat = t[6:].split("+"); A = json.load(open(B/"catalogue.json"))["assets"]; clear(); x = y = 0; rowh = 0; wmax = float(sys.argv[-1]) if sys.argv[-1].replace(".", "").isdigit() else 330
        for n, a in A.items():
            if a["category"] not in cat or n.startswith(("rod_", "pad_")): continue
            s = a["size"]
            if x+s[0] > wmax: x = 0; y += rowh+10; rowh = 0
            lo, hi = W["bnd"][n]; obj("vlv_"+n, x-lo[0], y-lo[1], 0); x += s[0]+7; rowh = max(rowh, s[1]+hi[2]*.45)
        from mathutils import Vector; bpy.ops.mesh.primitive_plane_add(size=4000); bpy.context.object.data.materials.append(mat("concrete", (190, 192, 196))); c = sc.camera; c.data.type = "ORTHO"; H = y+rowh; c.data.ortho_scale = wmax*1.04; a = math.radians(40); vh = H*math.sin(a)+50*math.cos(a); c.rotation_euler = (math.radians(50), 0, 0); c.location = (wmax/2-3, H/2-900*math.cos(a), 900*math.sin(a)+14); sc.render.resolution_x = 1500; sc.render.resolution_y = int(1500*vh/(wmax*1.04)); sc.render.filepath = str((B/f"preview/sheet_{cat[0].split()[0].lower()}.png").resolve()); bpy.ops.render.render(write_still=True); c.data.type = "PERSP"
