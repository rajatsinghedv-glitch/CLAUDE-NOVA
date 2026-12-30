"""Consistency checks on the built pack (IDE / IPL / IMG / COL / clearance)."""
import struct, sys, pickle, json, re
from pathlib import Path
import numpy as np
B = Path("build"); err = []; say = lambda k, v: print(f"{k:46s} {v}")
for g, nc in (("sa", 11), ("vc", 13)):
    ide = {}; txds = set()
    for f in (B/g/"maps").glob("*.ide"):
        for l in f.read_text().split("\n"):
            p = [q.strip() for q in l.split(",")]
            if len(p) > 3: err += [f"dup id {l}"]*(int(p[0]) in ide); ide[int(p[0])] = p[1]; txds.add(p[2]); err += [f"name {p[1]}"]*(len(p[1]) > 19)
    b = open(B/g/"volvya.img", "rb"); assert b.read(4) == b"VER2"; n = struct.unpack("<I", b.read(4))[0]; ent = [struct.unpack("<IHH24s", b.read(32)) for _ in range(n)]; names = {e[3].split(b"\0")[0].decode().lower() for e in ent}; size = (B/g/"volvya.img").stat().st_size
    err += [f"{g} img overrun"]*any((e[0]+e[1])*2048 > size for e in ent); err += [f"missing dff {m}" for m in ide.values() if m+".dff" not in names]; err += [f"missing txd {t}" for t in txds if t+".txd" not in names]; used = set(); c = 0
    for f in (B/g/"maps").glob("*.ipl"):
        L = [l for l in f.read_text().split("\n") if l.count(",") > 5]
        for i, l in enumerate(L):
            p = [q.strip() for q in l.split(",")]; c += 1; used.add(p[1]); err += [f"cols {l}"]*(len(p) != nc or len(l) > 250); err += [f"ref {l}"]*(ide.get(int(p[0])) != p[1]); q = float(p[-2 if g == "sa" else -1])**2+float(p[-3 if g == "sa" else -2])**2
            if g == "sa": err += [f"quat {l}"]*(abs(q-1) > 1e-3); k = int(p[-1]); err += [f"lod {l}"]*(k >= 0 and not L[k].split(",")[1].strip().startswith("lod_"))
    say(f"{g}: models / placements / unused models", (len(ide), c, len(set(ide.values())-used)))
seen = 0; tri = 0
for f in (B/"sa/col").glob("*.col"):
    d = f.read_bytes(); o = 0
    while o < len(d):
        assert d[o:o+4] == b"COLL"; s = struct.unpack_from("<I", d, o+4)[0]; nm = d[o+8:o+30].split(b"\0")[0].decode(); e = o+8+s; p = o+32+40; err += [f"col {nm} size {s}"]*(s > 54000); ns, nl, nb = struct.unpack_from("<III", d, p); p += 12+nb*28; nv = struct.unpack_from("<I", d, p)[0]; v = np.frombuffer(d, "<f4", nv*3, p+4).reshape(-1, 3); p += 4+nv*12; nt = struct.unpack_from("<I", d, p)[0]; t = np.frombuffer(d, "<u4", nt*4, p+4).reshape(-1, 4)[:, :3]; p += 4+nt*16; err += [f"col end {nm}"]*(p != e); err += [f"col range {nm}"]*bool(nv > 0 and np.abs(v).max() > 255); err += [f"col idx {nm}"]*bool(nt > 0 and t.max() >= nv); err += [f"col model {nm}"]*(nm not in set(ide.values())); seen += 1; tri += nt; o = e
say("collision models / triangles", (seen, tri))
W = pickle.load(open(B/"world.pkl", "rb")); h = W["h"]; H = lambda x, y: h[int(round((y+3000)/12.5)), int(round((x+3000)/12.5))]
from scipy.interpolate import RegularGridInterpolator as G
g = np.arange(-3000, 3001, 12.5); I = G((g, g), h); poke = 0; n = 0
from vm import world
for p in world.build_paths():
    if p.kind == "dirt": continue
    for off in np.linspace(-p.w/2, p.w/2, 5): q = p.xy+p.n*off; z = I(np.stack([q[:, 1], q[:, 0]], 1)); poke += int((z > p.z+.02).sum()); n += len(z)
say("terrain above road surface (samples)", f"{poke} of {n}"); err += ["terrain pokes through road"]*(poke > 0)
# overlapping buildings
A = json.load(open(B/"catalogue.json"))["assets"]; R = []
for n, x, y, z, r, i, reg in W["flat"]:
    k = n[4:]
    if i or k not in A or A[k]["category"] in ("STREET", "LANDSCAPE", "INFRASTRUCTURE", "INTERIOR"): continue
    lo, hi = W["bnd"][k]; c = [(a, b) for a in (lo[0], hi[0]) for b in (lo[1], hi[1])]; t = np.radians(r); q = np.array([(x+a*np.cos(t)-b*np.sin(t), y+a*np.sin(t)+b*np.cos(t)) for a, b in c]); R.append((*q.min(0), *q.max(0), k))
R.sort(); ov = []
for i, a in enumerate(R):
    for b in R[i+1:]:
        if b[0] > a[2]-.5: break
        if a[1] < b[3]-.5 and b[1] < a[3]-.5: ov.append((a[4], b[4], round(a[0]), round(a[1])))
say("buildings / overlapping footprints", (len(R), len(ov))); ov and print(ov[:12]); err += ["overlap"]*len([o for o in ov if "tra_toll" not in o and "tra_foot" not in o])
print("ERRORS:", len(err)); print("\n".join(err[:20]))
