"""VOLVYA MOBILE - geometry kernel and RenderWare / GTA writers.

Mesh  : polygon builder working in metres, Z up, per-material triangle lists.
Frame : right handed local frame (u, v, w) used to build facades in 2D.
Writers: DFF (RW 3.6.0.3), TXD (D3D9 DXT1/DXT5), COL1, IMG VER2, OBJ.
"""
import math, struct
from pathlib import Path
import numpy as np

RW_VER = 0x1803FFFF

# ---------------------------------------------------------------- materials
class Mat:
    """A texture plus tint. `tile` = metres covered by one texture repeat."""
    __slots__ = ("tex", "col", "tile", "txd", "night", "key")
    def __init__(self, tex, col=(255, 255, 255), tile=3.0, night=None, alpha=255):
        self.tex, self.col, self.tile, self.night = tex, tuple(col) + (alpha,), tile, night
        self.key = (tex, self.col, night)
    def tint(self, col):
        m = Mat(self.tex, col, self.tile, self.night); return m


class Frame:
    def __init__(self, o=(0, 0, 0), u=(1, 0, 0), v=(0, 1, 0), w=(0, 0, 1)):
        self.o, self.u, self.v, self.w = map(lambda a: np.array(a, float), (o, u, v, w))
    def p(self, u, v, w=0.0):
        o, a, b, c = self.o, self.u, self.v, self.w
        return (o[0]+a[0]*u+b[0]*v+c[0]*w, o[1]+a[1]*u+b[1]*v+c[1]*w, o[2]+a[2]*u+b[2]*v+c[2]*w)
    def sub(self, u, v, w=0.0):
        return Frame(self.p(u, v, w), self.u, self.v, self.w)

WORLD = Frame()

def wall_frame(x, y, z, facing):
    """Facade frame. facing S,E,N,W: u runs to the right as seen from outside."""
    n = {"S": (0, -1, 0), "E": (1, 0, 0), "N": (0, 1, 0), "W": (-1, 0, 0)}[facing]
    u = {"S": (1, 0, 0), "E": (0, 1, 0), "N": (-1, 0, 0), "W": (0, -1, 0)}[facing]
    return Frame((x, y, z), u, (0, 0, 1), n)


class Mesh:
    def __init__(self, name="", detail=1):
        self.name, self.detail = name, detail
        self.mats, self.idx, self.faces = [], {}, []   # faces[m] = [(pts, uvs)]
        self.col_boxes, self.col_tris = [], []          # collision
        self.smooth, self.macro = False, None   # terrain: shared normals, large scale tint
    def _m(self, mat):
        k = mat.key
        if k not in self.idx:
            self.idx[k] = len(self.mats); self.mats.append(mat); self.faces.append([])
        return self.idx[k]
    # -- primitives
    def quad(self, a, b, c, d, mat, uv=None):
        if uv is None:
            uv = self.planar((a, b, c, d), mat.tile)
        self.faces[self._m(mat)].append(((a, b, c, d), uv))
    def tri(self, a, b, c, mat, uv=None):
        if uv is None:
            uv = self.planar((a, b, c), mat.tile)
        self.faces[self._m(mat)].append(((a, b, c), uv))
    @staticmethod
    def planar(pts, t):
        """World aligned planar UVs so neighbouring faces tile continuously."""
        a, b, c = pts[0], pts[1], pts[2]
        ux, uy, uz = b[0]-a[0], b[1]-a[1], b[2]-a[2]
        vx, vy, vz = c[0]-a[0], c[1]-a[1], c[2]-a[2]
        nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
        ax, ay, az = abs(nx), abs(ny), abs(nz)
        if az >= ax and az >= ay: return [(p[0]/t, -p[1]/t) for p in pts]
        s = 1 if (ny < 0 if ay >= ax else nx > 0) else -1
        if ay >= ax: return [(s*p[0]/t, -p[2]/t) for p in pts]
        return [(s*p[1]/t, -p[2]/t) for p in pts]
    def fquad(self, F, u0, v0, u1, v1, w, mat, uv=None):
        self.quad(F.p(u0, v0, w), F.p(u1, v0, w), F.p(u1, v1, w), F.p(u0, v1, w), mat, uv)
    def fit(self, F, u0, v0, u1, v1, w, mat, r=(0, 0, 1, 1)):
        """Quad showing texture rectangle r (x0,y0,x1,y1; y down)."""
        self.fquad(F, u0, v0, u1, v1, w, mat, [(r[0], r[3]), (r[2], r[3]), (r[2], r[1]), (r[0], r[1])])
    def box(self, F, u0, v0, w0, u1, v1, w1, mat, skip="", top=None):
        """Axis box in frame F. skip: letters of f,b,l,r,t,d (front back left right top down)."""
        P = F.p
        if "f" not in skip: self.quad(P(u0,v0,w1), P(u1,v0,w1), P(u1,v1,w1), P(u0,v1,w1), mat if F is not WORLD else (top or mat))
        if "b" not in skip: self.quad(P(u1,v0,w0), P(u0,v0,w0), P(u0,v1,w0), P(u1,v1,w0), mat)
        if "r" not in skip: self.quad(P(u1,v0,w1), P(u1,v0,w0), P(u1,v1,w0), P(u1,v1,w1), mat)
        if "l" not in skip: self.quad(P(u0,v0,w0), P(u0,v0,w1), P(u0,v1,w1), P(u0,v1,w0), mat)
        if "t" not in skip: self.quad(P(u0,v1,w1), P(u1,v1,w1), P(u1,v1,w0), P(u0,v1,w0), mat if F is WORLD else (top or mat))
        if "d" not in skip: self.quad(P(u0,v0,w0), P(u1,v0,w0), P(u1,v0,w1), P(u0,v0,w1), mat)
    def block(self, x0, y0, z0, x1, y1, z1, mat, top=None, bottom=False, col=False):
        """World box; bottom omitted by default (sits on something)."""
        self.box(WORLD, x0, y0, z0, x1, y1, z1, mat, "" if bottom else "b", top)
        if col: self.col_boxes.append((x0, y0, z0, x1, y1, z1))
    def cyl(self, F, cu, cv, r0, r1, w0, w1, n, mat, cap=True, ry=1.0, bottom=False):
        ring = [(math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n)*ry) for i in range(n+1)]
        L, H = 2*math.pi*max(r0, r1)/mat.tile, (w1-w0)/mat.tile
        for i in range(n):
            a, b = ring[i], ring[i+1]
            q = (F.p(cu+a[0]*r0, cv+a[1]*r0, w0), F.p(cu+b[0]*r0, cv+b[1]*r0, w0),
                 F.p(cu+b[0]*r1, cv+b[1]*r1, w1), F.p(cu+a[0]*r1, cv+a[1]*r1, w1))
            u0, u1 = L*i/n, L*(i+1)/n
            if r1 < 1e-4: self.tri(q[0], q[1], q[2], mat, [(u0, H), (u1, H), (u0, 0)])
            else: self.quad(*q, mat, [(u0, H), (u1, H), (u1, 0), (u0, 0)])
        if cap and r1 > 1e-4:
            c = F.p(cu, cv, w1)
            for i in range(n):
                self.tri(c, F.p(cu+ring[i][0]*r1, cv+ring[i][1]*r1, w1), F.p(cu+ring[i+1][0]*r1, cv+ring[i+1][1]*r1, w1), mat)
        if bottom:
            c = F.p(cu, cv, w0)
            for i in range(n):
                self.tri(c, F.p(cu+ring[i+1][0]*r0, cv+ring[i+1][1]*r0, w0), F.p(cu+ring[i][0]*r0, cv+ring[i][1]*r0, w0), mat)
    def beam(self, a, b, r, mat, n=4):
        """Square / round bar between two points."""
        a, b = np.array(a, float), np.array(b, float)
        w = b-a; L = np.linalg.norm(w)
        if L < 1e-6: return
        w /= L
        h = np.array((0, 0, 1.0)) if abs(w[2]) < .9 else np.array((1.0, 0, 0))
        u = np.cross(h, w); u /= np.linalg.norm(u); v = np.cross(w, u)
        self.cyl(Frame(a, u, v, w), 0, 0, r, r, 0, L, n, mat, cap=False)
    def col(self, *b): self.col_boxes.append(b)
    # -- output helpers
    def count(self):
        return sum(len(p)-2 for f in self.faces for p, _ in f)
    def bounds(self):
        a = np.array([p for f in self.faces for q, _ in f for p in q])
        return a.min(0), a.max(0)
    def arrays(self):
        """Indexed vertices split by normal and uv, with baked day / night light."""
        verts, V, UV, N, MI, T, TM = {}, [], [], [], [], [], []
        for m, fl in enumerate(self.faces):
            for pts, uv in fl:
                a, b, c = pts[0], pts[1], pts[2]
                x1, y1, z1 = b[0]-a[0], b[1]-a[1], b[2]-a[2]
                x2, y2, z2 = c[0]-a[0], c[1]-a[1], c[2]-a[2]
                n = (y1*z2-z1*y2, z1*x2-x1*z2, x1*y2-y1*x2)
                l = math.sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])
                if l < 1e-9: continue
                n = (0, 0, 1) if self.smooth else (round(n[0]/l, 2), round(n[1]/l, 2), round(n[2]/l, 2))
                # shift uv close to zero, keeps float precision on big maps
                su, sv = math.floor(min(u[0] for u in uv)), math.floor(min(u[1] for u in uv))
                ix = []
                for p, t in zip(pts, uv):
                    k = (round(p[0], 3), round(p[1], 3), round(p[2], 3), round(t[0]-su, 3), round(t[1]-sv, 3), n, m)
                    i = verts.get(k)
                    if i is None:
                        i = verts[k] = len(V); V.append(k[:3]); UV.append(k[3:5]); N.append(n); MI.append(m)
                    ix.append(i)
                for j in range(1, len(ix)-1):
                    T.append((ix[0], ix[j], ix[j+1])); TM.append(m)
        V, UV, N = np.array(V, np.float32).reshape(-1, 3), np.array(UV, np.float32).reshape(-1, 2), np.array(N, np.float32).reshape(-1, 3)
        T = np.array(T, np.int64).reshape(-1, 3)
        if self.smooth:
            fn = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); _, inv = np.unique(np.round(V, 2), axis=0, return_inverse=True); inv = inv.reshape(-1); acc = np.zeros((inv.max()+1, 3))
            for k in range(3): np.add.at(acc, inv[T[:, k]], fn)
            N = (acc/(np.linalg.norm(acc, axis=1, keepdims=True)+1e-9))[inv].astype(np.float32)
        return V, UV, N, np.array(MI), T, np.array(TM)

SUN = np.array((-.42, -.62, .66)); SUN = SUN/np.linalg.norm(SUN)

def bake(V, N, MI, mats, ground=0.0):
    """Hemisphere + sun prelight with a soft contact darkening near the ground."""
    sky = .60+.22*N[:, 2]
    sun = .30*np.clip(N@SUN, 0, 1)
    ao = .74+.26*np.clip((V[:, 2]-ground)/3.5, 0, 1)
    ao = np.where(N[:, 2] > .5, np.maximum(ao, .93), ao)
    L = np.clip((sky+sun)*ao*1.10, 0, 1)
    day = np.stack([L*255, L*253, L*248], 1)
    nl = np.clip(.20+.10*np.clip(N[:, 2], 0, 1)+.12*np.exp(-np.clip(V[:, 2]-ground, 0, 99)/3.0), 0, 1)
    night = np.stack([nl*205, nl*215, nl*255], 1)
    for i, m in enumerate(mats):
        if m.night: night[MI == i] = m.night; 
    f = lambda a: np.concatenate([a.clip(0, 255).astype(np.uint8), np.full((len(a), 1), 255, np.uint8)], 1)
    return f(day), f(night)

# ---------------------------------------------------------------- DFF
def chunk(t, data): return struct.pack("<III", t, len(data), RW_VER)+data
def rwstr(s):
    b = s.encode()+b"\0"; b += b"\0"*(-len(b) % 4); return chunk(2, b)

def write_dff(mesh, path, arrays=None):
    V, UV, N, MI, T, TM = arrays if arrays is not None else mesh.arrays()
    nv, nt = len(V), len(T)
    if not 0 < nv < 65535: raise ValueError(f"{mesh.name}: {nv} vertices")
    day, night = bake(V, N, MI, mesh.mats, -1e4 if mesh.smooth else 0.0)
    if mesh.macro is not None: day[:, :3] = (day[:, :3]*mesh.macro(V)[:, None]).clip(0, 255)
    flags = 0x02 | 0x04 | 0x08 | 0x40          # positions, textured, prelit, modulate
    g = struct.pack("<IIII", flags | (1 << 16), nt, nv, 1)
    g += day.tobytes()+UV.astype("<f4").tobytes()
    t = np.zeros((nt, 4), "<u2"); t[:, 0], t[:, 1], t[:, 2], t[:, 3] = T[:, 1], T[:, 0], TM, T[:, 2]
    g += t.tobytes()
    lo, hi = V.min(0), V.max(0); c = (lo+hi)/2; r = float(np.linalg.norm(V-c, axis=1).max())
    g += struct.pack("<4fII", *c, r, 1, 0)+V.astype("<f4").tobytes()
    ml = struct.pack("<I", len(mesh.mats))+struct.pack("<i", -1)*len(mesh.mats)
    ml = chunk(1, ml)
    for m in mesh.mats:
        s = chunk(1, struct.pack("<I4BII3f", 0, *m.col, 0, 1, 1.0, 0.0, 1.0))
        tx = chunk(1, struct.pack("<HH", 0x1106, 0))+rwstr(m.tex)+rwstr("")+chunk(3, b"")
        ml += chunk(7, s+chunk(6, tx)+chunk(3, b""))
    bm = b""; used = 0
    for i in range(len(mesh.mats)):
        ii = T[TM == i].reshape(-1)
        if len(ii): bm += struct.pack("<II", len(ii), i)+ii.astype("<u4").tobytes(); used += 1
    bm = struct.pack("<III", 0, used, nt*3)+bm
    ext = chunk(0x50E, bm)+chunk(0x253F2F9, struct.pack("<I", 1)+night.tobytes())
    geo = chunk(0xF, chunk(1, g)+chunk(8, ml)+chunk(3, ext))
    fr = struct.pack("<I9f3fiI", 1, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, -1, 0)
    frl = chunk(0xE, chunk(1, fr)+chunk(3, chunk(0x253F2FE, mesh.name.encode())))
    gl = chunk(0x1A, chunk(1, struct.pack("<I", 1))+geo)
    at = chunk(0x14, chunk(1, struct.pack("<IIII", 0, 0, 5, 0))+chunk(3, b""))
    Path(path).write_bytes(chunk(0x10, chunk(1, struct.pack("<III", 1, 0, 0))+frl+gl+at+chunk(3, b"")))
    return dict(verts=nv, tris=nt, mats=len(mesh.mats), lo=lo.tolist(), hi=hi.tolist())

def read_dff(path):
    """Independent minimal reader, used by the preview and by the validator."""
    b = Path(path).read_bytes(); out = {}
    def walk(o, e):
        while o+12 <= e:
            t, s, v = struct.unpack_from("<III", b, o); yield t, o+12, o+12+s; o += 12+s
    top = next(walk(0, len(b))); assert top[0] == 0x10 and top[2] == len(b), "clump size"
    for t, o, e in walk(top[1], top[2]):
        if t != 0x1A: continue
        for t2, o2, e2 in walk(o, e):
            if t2 != 0xF: continue
            for t3, o3, e3 in walk(o2, e2):
                if t3 == 1:
                    fl, nt, nv, _ = struct.unpack_from("<IIII", b, o3); p = o3+16
                    out["day"] = np.frombuffer(b, np.uint8, nv*4, p).reshape(-1, 4); p += nv*4
                    out["uv"] = np.frombuffer(b, "<f4", nv*2, p).reshape(-1, 2); p += nv*8
                    q = np.frombuffer(b, "<u2", nt*4, p).reshape(-1, 4); p += nt*8+24
                    out["tri"], out["tm"] = q[:, [1, 0, 3]], q[:, 2]
                    out["v"] = np.frombuffer(b, "<f4", nv*3, p).reshape(-1, 3); assert p+nv*12 == e3
                if t3 == 8:
                    ms = []
                    for t4, o4, e4 in walk(o3, e3):
                        if t4 != 7: continue
                        col = tex = None
                        for t5, o5, e5 in walk(o4, e4):
                            if t5 == 1: col = tuple(b[o5+4:o5+8])
                            if t5 == 6: tex = [b[x:y] for k, x, y in walk(o5, e5) if k == 2][0].split(b"\0")[0].decode()
                        ms.append((tex, col))
                    out["mats"] = ms
    assert out["tri"].max() < len(out["v"]) and out["tm"].max() < len(out["mats"])
    return out

# ---------------------------------------------------------------- COL1
def write_col(recs):
    """recs: (name, boxes[(x0,y0,z0,x1,y1,z1[,surf])], verts, tris[(a,b,c,surf)], lo, hi)"""
    out = b""
    for name, boxes, V, T, lo, hi in recs:
        lo, hi = np.array(lo, float), np.array(hi, float); c = (lo+hi)/2
        d = struct.pack("<f3f3f3f", float(np.linalg.norm(hi-c)), *c, *lo, *hi)
        d += struct.pack("<II", 0, 0)+struct.pack("<I", len(boxes))
        for b in boxes: d += struct.pack("<6f4B", *b[:6], b[6] if len(b) > 6 else 0, 0, 0, 0)
        d += struct.pack("<I", len(V))+np.array(V, "<f4").tobytes()+struct.pack("<I", len(T))
        for t in T: d += struct.pack("<3I4B", t[0], t[1], t[2], t[3], 0, 0, 0)
        d = name.encode().ljust(22, b"\0")+b"\0\0"+d
        out += b"COLL"+struct.pack("<I", len(d))+d
    return out

# ---------------------------------------------------------------- TXD
def _blocks(a):
    h, w = a.shape[:2]
    return a.reshape(h//4, 4, w//4, 4, -1).swapaxes(1, 2).reshape(-1, 16, a.shape[2])

def _dxt_color(b):
    b = b.astype(np.float32); mean = b.mean(1, keepdims=True); d = b-mean
    cov = np.einsum("nij,nik->njk", d, d); ax = np.ones((len(b), 3), np.float32)
    for _ in range(5):
        ax = np.einsum("njk,nk->nj", cov, ax); ax /= np.linalg.norm(ax, axis=1, keepdims=True)+1e-6
    t = np.einsum("nij,nj->ni", d, ax)
    def pack(c):
        c = c.clip(0, 255); return ((c[:, 0]*31/255+.5).astype(np.uint32) << 11) | ((c[:, 1]*63/255+.5).astype(np.uint32) << 5) | (c[:, 2]*31/255+.5).astype(np.uint32)
    c0, c1 = pack(mean[:, 0]+ax*t.max(1)[:, None]), pack(mean[:, 0]+ax*t.min(1)[:, None])
    c0, c1 = np.maximum(c0, c1), np.minimum(c0, c1)
    un = lambda c: np.stack([(c >> 11)*255/31, ((c >> 5) & 63)*255/63, (c & 31)*255/31], 1)
    e0, e1 = un(c0), un(c1); pal = np.stack([e0, e1, (2*e0+e1)/3, (e0+2*e1)/3], 1)
    ix = ((b[:, :, None]-pal[:, None])**2).sum(3).argmin(2).astype(np.uint32)
    ix[c0 == c1] = 0
    bits = (ix << (2*np.arange(16, dtype=np.uint32))).sum(1).astype(np.uint32)
    r = np.zeros(len(b), [("a", "<u2"), ("b", "<u2"), ("i", "<u4")]); r["a"], r["b"], r["i"] = c0, c1, bits
    return r

def dxt(img):
    """img HxWx3 or x4 uint8 -> compressed bytes (DXT1 / DXT5)."""
    col = _dxt_color(_blocks(img[:, :, :3]))
    if img.shape[2] == 3: return col.tobytes()
    a = _blocks(img[:, :, 3:])[:, :, 0].astype(np.int32); hi, lo = a.max(1), a.min(1)
    pal = np.stack([hi, lo]+[((7-k)*hi+k*lo)//7 for k in range(1, 7)], 1)
    ix = np.abs(a[:, :, None]-pal[:, None]).argmin(2).astype(np.uint64); ix[hi == lo] = 0
    bits = (ix << (3*np.arange(16, dtype=np.uint64))).sum(1).astype(np.uint64)
    r = np.zeros(len(a), [("h", "u1"), ("l", "u1"), ("b", "V6"), ("c", "V8")]); r["h"], r["l"] = hi, lo
    r["b"] = bits.astype("<u8").view("V8").astype("V6"); r["c"] = col.view("V8")
    return r.tobytes()

def write_txd(texs, path):
    out = chunk(1, struct.pack("<HH", len(texs), 2))
    for name, img in texs.items():
        h, w, ch = img.shape; alpha = ch == 4; lv, im = [], img
        while True:
            lv.append(dxt(im))
            if min(im.shape[:2]) <= 4: break
            f = im.astype(np.float32); im = ((f[::2, ::2]+f[1::2, ::2]+f[::2, 1::2]+f[1::2, 1::2])/4).astype(np.uint8)
        d = struct.pack("<II", 9, 0x1106)+name.encode().ljust(32, b"\0")+b"\0"*32
        d += struct.pack("<I4sHHBBBB", 0x8300 if alpha else 0x8200, b"DXT5" if alpha else b"DXT1", w, h, 16, len(lv), 4, 9 if alpha else 8)
        for l in lv: d += struct.pack("<I", len(l))+l
        out += chunk(0x15, chunk(1, d)+chunk(3, b""))
    Path(path).write_bytes(chunk(0x16, out+chunk(3, b"")))

# ---------------------------------------------------------------- IMG VER2 / OBJ
def write_img(files, path):
    ent, off = [], (8+32*len(files)+2047)//2048
    for f in files:
        n = (f.stat().st_size+2047)//2048; ent.append((off, n, f)); off += n
    with open(path, "wb") as o:
        o.write(b"VER2"+struct.pack("<I", len(files)))
        for a, n, f in ent: o.write(struct.pack("<IHH24s", a, n, 0, f.name.encode()))
        for a, n, f in ent: o.write(b"\0"*(a*2048-o.tell())+f.read_bytes())
        o.write(b"\0"*(off*2048-o.tell()))

def write_obj(mesh, path, arrays=None):
    V, UV, N, MI, T, TM = arrays if arrays is not None else mesh.arrays()
    L = [f"mtllib {Path(path).stem}.mtl", f"o {mesh.name}"]
    L += ["v %.3f %.3f %.3f" % (a, c, -b) for a, b, c in V.tolist()]
    L += ["vt %.3f %.3f" % (u, 1-v) for u, v in UV.tolist()]
    L += ["vn %.2f %.2f %.2f" % (a, c, -b) for a, b, c in N.tolist()]
    for i, m in enumerate(mesh.mats):
        L.append(f"usemtl m{i}_{m.tex}")
        L += [f"f {a}/{a}/{a} {b}/{b}/{b} {c}/{c}/{c}" for a, b, c in (T[TM == i]+1).tolist()]
    Path(path).write_text("\n".join(L))
    Path(path).with_suffix(".mtl").write_text("\n".join(
        "newmtl m%d_%s\nKd %.3f %.3f %.3f\nmap_Kd ../textures/%s.png\nmap_Bump ../textures/%s_n.png\n" % (i, m.tex, *(c/255 for c in m.col[:3]), m.tex, m.tex)
        for i, m in enumerate(mesh.mats)))
