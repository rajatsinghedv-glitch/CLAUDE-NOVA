"""python3 build.py [first_id]  ->  build/{sa,vc}/..., build/source, catalogue"""
import json, shutil, sys, time, collections, math, pickle
from pathlib import Path
import numpy as np
from PIL import Image
from vm import core, textures, catalog, props, interiors, world
from vm.core import *
ID0 = int(sys.argv[1]) if len(sys.argv) > 1 else 21000; OUT = Path("build"); t0 = time.time(); log = lambda *a: print(f"[{time.time()-t0:5.0f}s]", *a, flush=True)
shutil.rmtree(OUT, ignore_errors=True); [(OUT/d).mkdir(parents=True) for d in ("sa/dff", "sa/col", "sa/maps", "vc/maps", "vc/col", "source/obj")]
for g, t in textures.build(OUT/"source/textures").items(): write_txd(t, OUT/f"sa/dff/{g}.txd")
log("textures"); A = catalog.A; nid = ID0; IDE, COLS, REC, BND = [], [], {}, {}
def add(name, txd, dist, flags, grp):
    global nid; assert len(name) <= 19 and nid < 30000; IDE.append((nid, name, txd, dist, flags, grp)); nid += 1; return nid-1
SOLID = {"INFRASTRUCTURE"}
for n, a in A.items():
    txd = a.get("txd", "vlv_walls"); fl = 4 if a.get("alpha") else 0; m = catalog.make(n, 1); arr = m.arrays(); info = write_dff(m, OUT/f"sa/dff/{m.name}.dff", arr); BND[n] = (info["lo"], info["hi"]); i = add(m.name, txd, a["dist"], fl, a["cat"])
    COLS.append((a["cat"], (m.name, [b+(a.get("surf", 0),) for b in m.col_boxes], [], [], info["lo"], info["hi"]))); r = REC[n] = dict(id=i, model=m.name, txd=txd, dist=a["dist"], tris=info["tris"], verts=info["verts"], size=[round(h-l, 1) for l, h in zip(info["lo"], info["hi"])], mats=sorted({q.tex for q in m.mats}), boxes=len(m.col_boxes), lod=None)
    hi = catalog.make(n, 2); r["high_tris"] = hi.count(); write_obj(hi, OUT/f"source/obj/{n}_high.obj"); write_obj(m, OUT/f"source/obj/{n}_game.obj", arr)
    if a["cat"] in ("RESIDENTIAL", "HOUSES", "COMMERCIAL", "GOVERNMENT AND PUBLIC", "INDUSTRIAL", "TRANSPORT") and info["tris"] > 500:
        l = catalog.make(n, 0); q = write_dff(l, OUT/f"sa/dff/{l.name}.dff"); r["lod"] = add(l.name, txd, 1400 if info["hi"][2] > 40 else 900, 0, "LOD"); r["lod_tris"] = q["tris"]
log(len(A), "assets"); W = world.World(); N = int(2*world.HALF/world.TILE); land = {"grass", "forest", "rock", "sand", "dirt"}; TER = []
for ix in range(N):
    for iy in range(N):
        pos = (-world.HALF+(ix+.5)*world.TILE, -world.HALF+(iy+.5)*world.TILE, 0); m, V, T, zc = W.tile(ix, iy); pos = pos[:2]+(zc,); q = write_dff(m, OUT/f"sa/dff/{m.name}.dff"); add(m.name, "vlv_land", 299, 0, "TERRAIN"); COLS.append(("TERRAIN", (m.name, [], V, T, q["lo"], q["hi"]))); l, _, _, _ = W.tile(ix, iy, True); write_dff(l, OUT/f"sa/dff/{l.name}.dff"); add(l.name, "vlv_land", 3000, 0, "TERRAIN"); TER.append((m.name, l.name, pos))
RO = []
for p in W.paths:
    for m, V, T, C in W.road_chunks(p): q = write_dff(m, OUT/f"sa/dff/{m.name}.dff"); add(m.name, "vlv_land", 299, 0, "ROADS"); COLS.append(("ROADS", (m.name, [], V, T, q["lo"], q["hi"]))); RO.append((m.name, C))
m = Mesh("vlv_water", 1); m.quad((-125, -125, 0), (125, -125, 0), (125, 125, 0), (-125, 125, 0), Mat("water", (255, 255, 255), 20)); write_dff(m, OUT/"sa/dff/vlv_water.dff"); add("vlv_water", "vlv_land", 1500, 4, "TERRAIN"); COLS.append(("TERRAIN", ("vlv_water", [], [], [], (-125, -125, 0), (125, 125, 0))))
n = int(world.TILE/world.STEP); wet = [(ix, iy) for ix in range(N) for iy in range(N) if W.h[iy*n:iy*n+n+1, ix*n:ix*n+n+1].min() < 0]
log("terrain", len(TER), "roads", len(RO)); world.populate(W, {k: ((v[0][0], v[0][1]), (v[1][0], v[1][1])) for k, v in BND.items()})
idof = {e[1]: e[0] for e in IDE}; txt = collections.defaultdict(list); vtx = collections.defaultdict(list); flat = []; f = lambda v: ("%.4f" % v).rstrip("0").rstrip(".") if v else "0"
def inst(reg, name, x, y, z, rot, inter=0, lod=None):
    """SA keeps lod index per line; quaternion is stored conjugated in both games."""
    h = math.radians(rot)/2; q = (0, 0, -math.sin(h) or 0, math.cos(h)); L = txt[reg]; idx = -1
    if lod: idx = len(L); L.append(f"{idof[lod]}, {lod}, {inter}, {f(x)}, {f(y)}, {f(z)}, 0, 0, {q[2]:.6f}, {q[3]:.6f}, -1"); vtx[reg].append(f"{idof[lod]}, {lod}, {inter}, {f(x)}, {f(y)}, {f(z)}, 1, 1, 1, 0, 0, {q[2]:.6f}, {q[3]:.6f}")
    L.append(f"{idof[name]}, {name}, {inter}, {f(x)}, {f(y)}, {f(z)}, 0, 0, {q[2]:.6f}, {q[3]:.6f}, {idx}"); ax = (0, 0, q[2]) if abs(q[2]) > 1e-6 else (0, 0, 1); vtx[reg].append(f"{idof[name]}, {name}, {inter}, {f(x)}, {f(y)}, {f(z)}, 1, 1, 1, 0, 0, {ax[2]:.6f}, {q[3]:.6f}"); flat.append((name, x, y, z, rot, inter, reg))
for a, b, p in TER: inst("terrain", a, *p, 0, 0, b)
for a, c in RO: inst("roads", a, *c, 0)
for ix, iy in wet: inst("terrain", "vlv_water", -world.HALF+(ix+.5)*world.TILE, -world.HALF+(iy+.5)*world.TILE, 0, 0)
for name, x, y, z, rot, reg, inter in W.inst: inst(reg, "vlv_"+name, x, y, z, rot, inter, "lod_"+name if REC[name]["lod"] else None)
for reg in txt:
    for g, d in (("sa", txt), ("vc", vtx)): tail = "cull\nend\n" if g == "sa" else ""; (OUT/f"{g}/maps/vlv_{reg}.ipl").write_text("# VOLVYA MOBILE\ninst\n"+"\n".join(d[reg])+"\nend\n"+tail)
gr = collections.defaultdict(list); [gr["land" if e[5] in ("TERRAIN", "ROADS") else "objects"].append(e) for e in IDE]
for g, es in gr.items(): (OUT/f"sa/maps/vlv_{g}.ide").write_text("objs\n"+"\n".join(f"{i}, {n}, {t}, {d}, {fl}" for i, n, t, d, fl, _ in es)+"\nend\n"); (OUT/f"vc/maps/vlv_{g}.ide").write_text("objs\n"+"\n".join(f"{i}, {n}, {t}, 1, {d}, {fl}" for i, n, t, d, fl, _ in es)+"\nend\n")
cg = collections.defaultdict(list); [cg["land" if c in ("TERRAIN", "ROADS") else "obj"].append(r) for c, r in COLS]
for g, rs in cg.items():
    for k in range(0, len(rs), 150): (OUT/f"sa/col/vlv_{g}{k//150}.col").write_bytes(write_col(rs[k:k+150]))
(OUT/"sa/water_volvya.dat").write_text("processed\n"+"\n".join("    ".join(f"{x} {y} 0 0 0 0.3 0.2" for x, y in ((X, Y), (X+250, Y), (X, Y+250), (X+250, Y+250)))+"  1" for X, Y in ((-world.HALF+ix*world.TILE, -world.HALF+iy*world.TILE) for ix, iy in wet))+"\n")
cols = sorted((OUT/"sa/col").glob("*.col")); regs = list(txt)
files = sorted((OUT/"sa/dff").glob("*")); write_img(files+cols, OUT/"sa/volvya.img"); write_img(files, OUT/"vc/volvya.img"); [shutil.copy(c, OUT/"vc/col") for c in cols]
(OUT/"sa/gta_dat_lines.txt").write_text("IMG DATA\\MAPS\\VOLVYA\\VOLVYA.IMG\n"+"".join(f"IDE DATA\\MAPS\\VOLVYA\\VLV_{g.upper()}.IDE\n" for g in gr)+"".join(f"IPL DATA\\MAPS\\VOLVYA\\VLV_{r.upper()}.IPL\n" for r in regs))
(OUT/"vc/gta_vc_dat_lines.txt").write_text("CDIMAGE MODELS\\VOLVYA.IMG\n"+"".join(f"IDE DATA\\MAPS\\VOLVYA\\VLV_{g.upper()}.IDE\n" for g in gr)+"".join(f"COLFILE 0 DATA\\MAPS\\VOLVYA\\{c.name.upper()}\n" for c in cols)+"".join(f"IPL DATA\\MAPS\\VOLVYA\\VLV_{r.upper()}.IPL\n" for r in regs))
pickle.dump(dict(h=W.h, flat=flat, bnd=BND, paths=[(p.name, p.kind, p.xy, p.w) for p in W.paths]), open(OUT/"world.pkl", "wb"))
for n, r in REC.items(): r.update(name=A[n]["title"], category=A[n]["cat"], keywords=A[n]["kw"], placed=W.count.get(n, 0))
st = dict(first_id=ID0, last_id=nid-1, assets=len(A), models=len(IDE), placements=sum(len(v) for v in txt.values()), regions={k: len(v) for k, v in txt.items()}, game_tris=sum(r["tris"] for r in REC.values()), high_tris=sum(r["high_tris"] for r in REC.values()), unplaced=[n for n in A if not W.count.get(n)], skipped=W.meta.get("skipped", []))
json.dump(dict(stats=st, assets=REC), open(OUT/"catalogue.json", "w"), indent=1, ensure_ascii=False); log(json.dumps(st, ensure_ascii=False))
