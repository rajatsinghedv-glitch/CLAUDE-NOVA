"""Open world assembly: terrain, river, highways, railway, three cities, villages,
airport, forests. Produces terrain / road meshes and a list of placements."""
import math, random
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from .core import Mat, Mesh, WORLD, wall_frame
from .textures import noise
from .arch import CONC, METAL
from .props import PITCH, PAD, RW
R = random.Random(2026); HALF, STEP, TILE = 3000, 12.5, 250
CITIES = {"volvya": dict(o=(-2000, -1600), n=(12, 10), z=14.0, title="Volvya (capital)"), "nordgrad": dict(o=(1000, 780), n=(8, 8), z=22.0, title="Nordgrad"), "polarsk": dict(o=(1000, -1960), n=(8, 7), z=10.0, title="Polarsk (industrial port city)")}
VILL = {"beryozovka": (-950, 480), "ozyornoye": (-330, 1090), "sosnovka": (640, -960), "luchki": (1270, -140), "kamenka": (1800, 180)}
AIR = (-2350, 1310, -650, 1760, 18.0)
ZONES = [(-2030, -1740, -400, -270, 14.0), (970, 750, 2180, 1850, 22.0), (970, -2075, 2070, -1020, 10.0), AIR]
def line(c, i, j): o = CITIES[c]["o"]; return o[0]+i*PITCH, o[1]+j*PITCH
def river_x(y): return 250+160*np.sin(np.asarray(y)/700.0)

# ---------------------------------------------------------------- terrain
def field(n, seed, s=1024): return noise(6, n, s, seed)
_A, _B, _C = field(6, 71), field(10, 72), field(24, 73)
def samp(a, x, y): i = (np.asarray(x)+HALF)/(2*HALF)*1023; j = (np.asarray(y)+HALF)/(2*HALF)*1023; i0, j0 = np.clip(i.astype(int), 0, 1022), np.clip(j.astype(int), 0, 1022); f, g = i-i0, j-j0; return (a[j0, i0]*(1-f)+a[j0, i0+1]*f)*(1-g)+(a[j0+1, i0]*(1-f)+a[j0+1, i0+1]*f)*g
def sm(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def natural(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); h = 5+samp(_A, x, y)*30+samp(_C, x, y)*5
    d = np.maximum(np.abs(x), np.abs(y)); rid = 1-np.abs(samp(_B, x, y)-.5)*2.6; h = h+sm((d-2350)/550)*(70+190*np.clip(rid, 0, 1))
    for cx, cy, r, a in ((-1900, 2300, 900, 170), (-1400, -2450, 800, 120), (500, 2450, 700, 110)): h = h+a*sm(1-np.hypot(x-cx, y-cy)/r)*np.clip(rid, .2, 1)
    zs = ZONES+[(vx-200, vy-75, vx+200, vy+75, None) for vx, vy in VILL.values()]
    for x0, y0, x1, y1, z in zs:
        if z is None: z = VZ[((x0+x1)/2, (y0+y1)/2)]
        q = np.hypot(np.maximum(np.maximum(x0-x, x-x1), 0), np.maximum(np.maximum(y0-y, y-y1), 0)); w = sm(1-q/(170 if x1-x0 > 500 else 70)); h = h*(1-w)+(z-1.0 if x1-x0 > 500 else z)*w
    q = np.hypot(x+900, y-2050) ; h = np.where(q < 330, h*sm((q-150)/180)+(-5)*(1-sm((q-150)/180)), h)     # lake
    q = np.abs(x-river_x(y)); w = sm((q-48)/105); return h*w+(-7)*(1-w)
VZ = {v: 0.0 for v in VILL.values()}
def _init():
    for v in VILL.values(): VZ[v] = 0.0
    z = {v: float(12+samp(_A, v[0], v[1])*16) for v in VILL.values()}; VZ.update(z)
_init()

# ---------------------------------------------------------------- paths
def curve(pts, step=10.0):
    p = np.array(pts, float); q = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); out = []
    for i in range(1, len(q)-2):
        for t in np.linspace(0, 1, 40, endpoint=False): a, b, c, d = q[i-1:i+3]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    out.append(p[-1]); out = np.array(out); s = np.r_[0, np.cumsum(np.hypot(*np.diff(out, axis=0).T))]; n = max(2, int(round(s[-1]/step))); u = np.linspace(0, s[-1], n+1); return np.stack([np.interp(u, s, out[:, 0]), np.interp(u, s, out[:, 1])], 1)
class Path:
    def __init__(s, name, kind, pts, z0, z1, w):
        s.name, s.kind, s.w = name, kind, w; s.xy = curve(pts); h = np.maximum(natural(s.xy[:, 0], s.xy[:, 1]), 9.5 if kind != "dirt" else 2); k = 25 if kind != "dirt" else 7; e = np.pad(h, k, mode="edge"); h = np.convolve(e, np.hanning(2*k+1)/np.hanning(2*k+1).sum(), "valid")
        n = len(h); d = np.arange(n)*10.0
        if z0 is not None: a = 1-sm(d/220); h = h*(1-a)+z0*a
        if z1 is not None: a = 1-sm((d[-1]-d)/220); h = h*(1-a)+z1*a
        s.z = h; t = np.gradient(s.xy, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); s.n = np.stack([-t[:, 1], t[:, 0]], 1); s.t = t
def build_paths():
    V, N, P_ = CITIES["volvya"]["z"], CITIES["nordgrad"]["z"], CITIES["polarsk"]["z"]; vx, vy = line("volvya", 12, 5); nx, ny = line("nordgrad", 0, 4); px, py = line("polarsk", 0, 4); qx, qy = line("polarsk", 4, 7); rx, ry = line("nordgrad", 4, 0); ax, ay = line("volvya", 6, 10)
    H = [Path("m1", "highway", [(vx+8, vy), (vx+90, vy), (-150, -1030), (400, -1230), (820, py), (px-8, py)], V, P_, 16), Path("m2", "highway", [(qx, qy+8), (qx, qy+110), (1580, -400), (1470, 200), (rx, ry-110), (rx, ry-8)], P_, N, 16),
         Path("m3", "highway", [(ax, ay+8), (ax, ay+100), (-1260, 300), (-1190, 900), (-1220, 1180), (-1220, 1318)], V, 18.0, 16), Path("m4", "highway", [(-1212, 1326), (-1080, 1326), (-600, 1290), (0, 1240), (500, 1290), (890, ny), (nx-8, ny)], 18.0, N, 16),
         Path("rail", "rail", [(-1960, -1679), (-1000, -1679), (-450, -1690), (-100, -1980), (350, -2110), (900, -2045), (1300, -2039), (1900, -2039), (2130, -1930), (2210, -1600), (2210, -500), (2200, 500), (2125, 800), (2119, 1000), (2119, 1800)], V-.1, N-.1, 5)]
    def near(p, x, y): i = np.hypot(p.xy[:, 0]-x, p.xy[:, 1]-y).argmin(); return p.xy[i], p.z[i], p.n[i]
    for (n, (x, y)), (h, side) in zip(VILL.items(), ((2, -1), (3, 1), (0, 1), (1, -1), (1, 1))):
        ex = x+side*190; c, z, nn = near(H[h], ex, y); s = 1 if np.dot(nn, np.array((ex, y))-c) > 0 else -1; a = c+nn*s*8; b = c+nn*s*40; H.append(Path("d_"+n, "dirt", [a, b, (ex, y), (x-side*195, y)], z, VZ[(x, y)]+.12, 7))
    # rail heights near stations follow the city level
    return H

class World:
    def __init__(s):
        s.paths = build_paths(); g = np.arange(-HALF, HALF+1, STEP); s.g = g; X, Y = np.meshgrid(g, g); h = natural(X, Y); s.bridge = {}
        for p in s.paths:
            nat = natural(p.xy[:, 0], p.xy[:, 1]); s.bridge[p.name] = (p.z-nat > 5.5) if p.kind != "dirt" else np.zeros(len(p.z), bool)
            keep = ~s.bridge[p.name]; tr = cKDTree(p.xy); d, i = tr.query(np.stack([X.ravel(), Y.ravel()], 1), distance_upper_bound=75); ok = np.isfinite(d); i = np.where(ok, i, 0); half = p.w/2+13; w = np.where(ok, 1-sm((d-half)/(70-half)), 0)*keep[i]; t = p.z[i]-.55
            for bi in (False, True):
                if bi: q = ok & ~keep[i] & (d < half); H = h.ravel(); H[q] = np.minimum(H[q], t[q]-3.5); h = H.reshape(X.shape)
                else: h = (h.ravel()*(1-w)+t*w).reshape(X.shape)
        for x0, y0, x1, y1, z in ZONES: M = (X > x0+10) & (X < x1-10) & (Y > y0+10) & (Y < y1-10); h[M] = np.minimum(h[M], z-1.0)
        gy, gx = np.gradient(h, STEP); s.slope = gaussian_filter(np.hypot(gx, gy), 2.2)
        s.h = h; s.X, s.Y = X, Y; s.trees = np.vstack([p.xy for p in s.paths]); s.tr = cKDTree(s.trees); s.inst = []; s.count = {}; s.meta = {}
    def height(s, x, y): i = np.clip((np.asarray(x)+HALF)/STEP, 0, len(s.g)-1.001); j = np.clip((np.asarray(y)+HALF)/STEP, 0, len(s.g)-1.001); a, b = i.astype(int), j.astype(int); f, g = i-a, j-b; h = s.h; return (h[b, a]*(1-f)+h[b, a+1]*f)*(1-g)+(h[b+1, a]*(1-f)+h[b+1, a+1]*f)*g
    def put(s, name, x, y, z, rot=0.0, reg="world", inter=0): s.inst.append((name, float(x), float(y), float(z), float(rot) % 360, reg, inter)); s.count[name] = s.count.get(name, 0)+1

    # -- terrain meshes
    def tile(s, ix, iy, lod=False):
        n = int(TILE/STEP); k = 4 if lod else 1; a, b = ix*n, iy*n; zc = float(np.round((s.h[b:b+n+1, a:a+n+1].min()+s.h[b:b+n+1, a:a+n+1].max())/2)); H = s.h[b:b+n+1:k, a:a+n+1:k]-zc; xs = s.g[a:a+n+1:k]-(-HALF+(ix+.5)*TILE); ys = s.g[b:b+n+1:k]-(-HALF+(iy+.5)*TILE); m = Mesh(("lod_" if lod else "vlv_")+f"t{ix:02d}{iy:02d}", 1); z0 = 0.0
        if lod: H = H-.8
        mats = {t: Mat(t, (255, 255, 255), sz) for t, sz in (("grass", 25), ("forest", 25), ("rock", 50), ("sand", 25), ("dirt", 25))}; cx, cy = -HALF+(ix+.5)*TILE, -HALF+(iy+.5)*TILE; col = []; V = [(float(x), float(y), float(H[j, i])) for j, y in enumerate(ys) for i, x in enumerate(xs)]; w = len(xs)
        m.smooth = True; m.macro = lambda v: .78+.42*samp(_C, v[:, 0]+cx, v[:, 1]+cy)*(.6+.8*samp(_B, v[:, 0]+cx, v[:, 1]+cy))
        fo = s.forest(cx+xs[:-1][None]+6, cy+ys[:-1][:, None]+6)
        for j in range(w-1):
            for i in range(w-1):
                q = [j*w+i, j*w+i+1, (j+1)*w+i+1, (j+1)*w+i]; p = [V[c] for c in q]; hs = [c[2] for c in p]; sl = s.slope[b+j*k, a+i*k]; t = "sand" if min(hs)+zc < 1.2 else "rock" if sl > .42 or max(hs)+zc > 165 else "forest" if fo[j, i] > .5 else "grass"
                m.quad(*p, mats[t]); su = {"grass": 2, "forest": 2, "rock": 0, "sand": 3, "dirt": 4}[t]; col += [(q[0], q[1], q[2], su), (q[0], q[2], q[3], su)]
        if lod:
            for e in ([(i, 0) for i in range(w)], [(w-1, i) for i in range(w)], [(w-1-i, w-1) for i in range(w)], [(0, w-1-i) for i in range(w)]):
                for (i, j), (c, d) in zip(e, e[1:]): p, q = V[j*w+i], V[d*w+c]; m.quad((p[0], p[1], p[2]-12), (q[0], q[1], q[2]-12), q, p, mats["grass"])
        return m, V, col, zc
    def forest(s, x, y): x, y = np.broadcast_arrays(x, y); f = samp(_B, x, y)*.6+samp(_C, x, y)*.4; return sm((f-.50)/.05)

    # -- swept roads
    def road_chunks(s, p, seg=10):
        out = []; n = len(p.xy)-1; k = 0; A = dict(highway="road4", rail="rail", dirt="dirt")[p.kind]
        top = Mat(A, (255, 255, 255), 16); sh = Mat("gravel", (230, 228, 222), 4); con = Mat("concrete", (206, 204, 198), 4)
        for c, i0 in enumerate(range(0, n, seg)):
            i1 = min(n, i0+seg); C = np.r_[p.xy[(i0+i1)//2], p.z[(i0+i1)//2]]; m = Mesh(f"vlv_{p.name[:12]}_{c:02d}", 1); V, T = [], []
            def P3(i, off, dz=0): q = p.xy[i]+p.n[i]*off; return (float(q[0]-C[0]), float(q[1]-C[1]), float(p.z[i]+dz-C[2]))
            hw = p.w/2; vt = {"highway": 16, "rail": 4.8, "dirt": 9}[p.kind]
            for i in range(i0, i1):
                br = s.bridge[p.name][i]; j = i+1; v0, v1 = (i-i0)*10/vt, (j-i0)*10/vt; m.quad(P3(i, -hw), P3(j, -hw), P3(j, hw), P3(i, hw), top, [(1, v0), (1, v1), (0, v1), (0, v0)] if p.kind != "dirt" else None); b = len(V)
                e = hw+(1.6 if p.kind != "dirt" else .3); V += [P3(i, -e, -.05), P3(j, -e, -.05), P3(j, e, -.05), P3(i, e, -.05)]; T += [(b, b+1, b+2, 1), (b, b+2, b+3, 1)]
                for sg in (-1, 1):
                    f = (lambda *q: q) if sg < 0 else (lambda *q: q[::-1]); mt = con if br else sh
                    m.quad(*f(P3(i, sg*e, -.06), P3(j, sg*e, -.06), P3(j, sg*hw), P3(i, sg*hw)), mt); lo = -1.6 if br else -2.2; o = e if br else e+2.6; m.quad(*f(P3(i, sg*o, lo), P3(j, sg*o, lo), P3(j, sg*e, -.06), P3(i, sg*e, -.06)), mt)
                    if br or p.kind == "highway" and i % 40 < 14:
                        for z0, z1 in ((.45, .62), (.8, .95)): m.quad(*f(P3(i, sg*(e-.25), z0), P3(j, sg*(e-.25), z0), P3(j, sg*(e-.25), z1), P3(i, sg*(e-.25), z1)), METAL); m.quad(*f(P3(j, sg*(e-.25), z0), P3(i, sg*(e-.25), z0), P3(i, sg*(e-.25), z1), P3(j, sg*(e-.25), z1)), METAL)
                        for d in (i,): a = P3(d, sg*(e-.2)); m.block(a[0]-.07, a[1]-.07, a[2]-.3, a[0]+.07, a[1]+.07, a[2]+1.0, METAL)
                        if br: b = len(V); V += [P3(i, sg*e, 0), P3(j, sg*e, 0), P3(j, sg*e, 1.1), P3(i, sg*e, 1.1)]; T += [(b, b+1, b+2, 0), (b, b+2, b+3, 0)]
                if br: m.quad(P3(i, e, -1.6), P3(j, e, -1.6), P3(j, -e, -1.6), P3(i, -e, -1.6), con)
                if br and i % 3 == 0 and p.kind != "dirt": s.put("rod_pier", *p.xy[i], p.z[i], math.degrees(math.atan2(p.t[i][1], p.t[i][0])), "roads")
            out.append((m, V, T, C))
        return out

# ---------------------------------------------------------------- city layout
RS = dict(sov=["res_k5a", "res_k5b", "res_k5c", "res_p9a", "res_p9b", "res_p9c", "res_dorm", "res_p12a"], high=["res_p12a", "res_p12b", "res_p16a", "res_p16b", "res_p9a", "res_brut1", "res_brut2"], stal=["res_stal1", "res_stal2", "res_stal3"], mod=["res_mod1", "res_mod2", "res_mod3", "res_lux1", "res_brk1", "res_brk2"], glass=["res_glass1", "res_glass2", "com_offc1", "com_offc2"], town=["res_town1", "res_town2", "hou_two1", "hou_two2", "hou_two3", "hou_brk1", "hou_brk2"], villa=["hou_vil1", "hou_vil2", "hou_mans1", "hou_two1"],
          shop=["com_super", "com_groc", "com_cloth", "com_elec", "com_furn", "com_rest", "com_caf", "com_bake", "com_fast", "com_pharm", "com_conv", "com_moto", "com_bank", "com_courier", "com_parts"], ind=["ind_steel", "ind_wareh", "ind_garag", "ind_maint", "ind_frght", "com_repair", "ind_cont", "ind_cont", "com_parts"])
PADS = dict(sov="pad_res", high="pad_res", stal="pad_res", mod="pad_res", glass="pad_com", town="pad_res", villa="pad_res", shop="pad_com", ind="pad_ind")
def layout(w, B, reg, lay, heroes):
    """lay = rows of zone letters (north row first); heroes = {(i,j): [names]}"""
    C = CITIES[reg]; nx, ny = C["n"]; z = C["z"]; Z = dict(S="sov", H="high", T="stal", M="mod", G="glass", W="town", V="villa", C="shop", I="ind", P="park", Q="square")
    for i in range(nx+1):
        for j in range(ny+1):
            x, y = line(reg, i, j); w.put("rod_cross", x, y, z, 0, reg)
            if i < nx: w.put("rod_city", x+PITCH/2, y, z, 0, reg)
            if j < ny: w.put("rod_city", x, y+PITCH/2, z, 90, reg)
            if (i+j) % 2 == 0: w.put("str_tlight", x+8.7, y+8.7, z+.15, 0, reg); w.put("str_tlight", x-8.7, y-8.7, z+.15, 180, reg)
            if i % 3 == 1 and j % 3 == 1: w.put("rod_round", x, y, z, 0, reg)
    bag = {}
    def pick(pool):
        if not bag.get(pool): bag[pool] = RS[pool][:]; R.shuffle(bag[pool])
        return bag[pool].pop()
    for j in range(ny):
        for i in range(nx):
            cx, cy = line(reg, i, j); cx += PITCH/2; cy += PITCH/2; k = Z[lay[ny-1-j][i]]; used = []; zz = z+.17; hero = heroes.get((i, j), [])
            def free(b, g=3.0): return all(b[2]+g <= u[0] or b[0]-g >= u[2] or b[3]+g <= u[1] or b[1]-g >= u[3] for u in used)
            def world(name, side, along, front=49.5):
                lo, hi = B[name]; rot = dict(S=0, E=90, N=180, W=270)[side]; dy = -front-lo[1]; a = (along-(lo[0]+hi[0])/2, dy); r = math.radians(rot); c, s_ = round(math.cos(r)), round(math.sin(r)); f = lambda x, y: (x*c-y*s_, x*s_+y*c); p = f(*a); q = [f(a[0]+u, a[1]+v) for u in (lo[0], hi[0]) for v in (lo[1], hi[1])]; return p, rot, (min(t[0] for t in q), min(t[1] for t in q), max(t[0] for t in q), max(t[1] for t in q))
            def tryput(name, side, along, front=49.5, g=3.0):
                p, rot, b = world(name, side, along, front)
                if max(-b[0], -b[1], b[2], b[3]) > 51.5 or not free(b, g): return False
                used.append(b); w.put(name, cx+p[0], cy+p[1], zz, rot, reg); return True
            def center(name, x=0, y=0, rot=0, pad_=0): lo, hi = B[name]; e = (max(-lo[0], hi[0]), max(-lo[1], hi[1])) if rot % 180 == 0 else (max(-lo[1], hi[1]), max(-lo[0], hi[0])); b = (x-e[0], y-e[1], x+e[0], y+e[1]); ok = free(b, 1); ok and (used.append(b), w.put(name, cx+x, cy+y, zz, rot, reg)); return ok
            sq = k == "square"; w.put("pad_park" if k == "park" else "pad_sqr" if sq else PADS[k], cx, cy, z, 0, reg)
            for q, h in enumerate(hero):
                for side in ("SNEW"[q % 4:]+"SNEW"[:q % 4]):
                    if tryput(h, side, 0): break
                else: w.meta.setdefault("skipped", []).append(h)
            if k == "park": center("lan_fount") if (i+j) % 2 else center("lan_statue"); [center("lan_flower", x, y) for x in (-18, 18) for y in (-6, 6)]; center("lan_play", 30, 28); center("lan_sport", -28, 32)
            elif sq: center("lan_statue") or None; [center("lan_flower", x, y) for x in (-14, 14) for y in (-14, 14)]; center("lan_fount", 0, -28)
            else:
                g = 7 if k in ("sov", "high", "mod") else 5
                for side in "SNEW":
                    a = -50.0; miss = 0
                    while a < 46 and miss < 9:
                        n = pick(k); lo, hi = B[n]; W_ = hi[0]-lo[0]
                        if tryput(n, side, a+W_/2, g=g): a += W_+g; miss = 0
                        else: a += 2.5; miss += 1
                if k in ("sov", "high", "mod", "stal"): center("lan_play", 0, 0) or center("lan_play", 12, 8); [center("str_dump", x, y, r) for x, y, r in ((-22, 0, 90), (22, 14, 0))]
                if k == "sov" and (i+j) % 3 == 0: center("lan_sport", 0, 0)
            # street furniture on the pavement ring
            for side, rot in (("S", 0), ("E", 90), ("N", 180), ("W", 270)):
                r = math.radians(rot); c, s_ = math.cos(r), math.sin(r); F = lambda x, y: (cx+x*c-y*s_, cy+x*s_+y*c)
                for t in (-42, -14, 14, 42): w.put("str_lamp1" if k != "glass" and k != "shop" else "str_lamp2", *F(t, -55.6), zz-.02, rot if k != "glass" and k != "shop" else rot, reg)
                sp = {"sov": "lan_birch", "high": "lan_poplar", "stal": "lan_maple", "mod": "lan_birch", "park": "lan_maple", "town": "lan_birch", "villa": "lan_pine", "square": "lan_spruce"}.get(k)
                for t in ((-49, -35, -28, -21, -7, 7, 21, 28, 35, 49) if sp else (-28, 0, 28)):
                    if R.random() < .72: w.put(sp or "lan_poplar", *F(t, -53.6), zz-.05, R.uniform(0, 360), reg)
                w.put("str_bench", *F(-3.5, -52.6), zz, rot, reg); w.put("str_bin", *F(-5.2, -52.8), zz, 0, reg); w.put("str_signped", *F(54.6, -55.9), zz, rot, reg)
                x = R.random()
                if x < .30: w.put("str_bus", *F(20, -54.2), zz, rot, reg); w.put("str_signbus", *F(24, -55.8), zz, rot, reg)
                elif x < .42: w.put("str_kiosk", *F(-21, -53), zz, rot, reg)
                elif x < .52: w.put("str_info", *F(10, -53.6), zz, rot, reg)
                elif x < .62: w.put("str_digi", *F(-10, -55), zz, rot, reg)
                elif x < .68: w.put("str_clock", *F(47, -55), zz, rot, reg)
                elif x < .76: w.put("str_phone", *F(34, -53), zz, rot, reg)
                elif x < .84: w.put("str_bike", *F(-36, -53), zz, rot, reg)
                if k in ("shop", "glass"): [w.put("str_meter", *F(t, -56.2), zz, rot, reg) for t in (-24, 0, 24)]; [w.put("str_bolla", *F(52+t, -56), zz, 0, reg) for t in (0, 1.6)]; w.put("str_signprk", *F(-30, -56), zz, rot, reg)
                if R.random() < .3: w.put("str_cabin", *F(-46, -52.4), zz, rot, reg)
                if R.random() < .3: w.put("str_hydr", *F(45, -56), zz, rot, reg)
            for _ in range(26 if k == "park" else 0 if k in ("shop", "glass", "ind", "square") else 12):
                x, y = R.uniform(-49, 49), R.uniform(-49, 49)
                if min(abs(x), abs(y)) > 3 and free((x-1.5, y-1.5, x+1.5, y+1.5), 1): w.put(R.choice(("lan_birch", "lan_spruce", "lan_maple", "lan_bush", "lan_bush", "lan_pine")), cx+x, cy+y, zz-.05, R.uniform(0, 360), reg)
            if k == "park": [w.put("str_lamp3", cx+x, cy+y, zz, 0, reg) for x in (-35, -12, 12, 35) for y in (-2.4, 2.4)]; [w.put("str_bench", cx+x, cy+2.6, zz, 0, reg) for x in (-30, -22, 22, 30)]

LV = ["WWVVPSSHHSWW", "WWSSSSSHHSSW", "SSSTTMMSSHHS", "SPTTTCCMMSSI", "SSTCGGGCMMPI", "SSTCGQGCMSII", "HSTTCCCTMSII", "HHSSPTTMMSII", "WHSSSSMMSSII", "WWSSHHSSPSII"]
LN = ["WWVVPSSW", "WSSHHSSW", "SSMMTTSS", "SPMCCTHS", "SMGCQCHS", "SMMCGSSI", "WSSMMSII", "WWSSPSII"]
LP = ["WSSPSSWW", "SSHHSSSW", "SCCMMSSI", "IICQCSPI", "IIISSHII", "IIIIIIII", "IIIIIIII"]
HV = {(5, 4): ["gov_city"], (4, 4): ["com_plaza"], (6, 4): ["gov_region"], (5, 5): ["com_plaza"], (4, 5): ["com_hotel"], (3, 5): ["com_mall"], (5, 6): ["gov_court", "gov_museum"], (6, 6): ["com_cinema", "gov_libr"], (3, 4): ["com_bank", "gov_serv", "tra_metro"], (7, 4): ["gov_polhq"], (4, 3): ["com_market", "tra_metro"], (2, 6): ["gov_dk"], (3, 7): ["gov_univ"], (2, 2): ["gov_hosp", "gov_ambul"], (8, 2): ["gov_school"], (1, 5): ["gov_school", "gov_polst"], (8, 6): ["gov_fire", "gov_clinic"], (7, 5): ["tra_park", "com_autoa"], (11, 6): ["tra_fuel", "com_autob"], (0, 4): ["tra_fuel", "com_pharm"], (10, 1): ["ind_auto"], (11, 1): ["ind_heavy"], (10, 3): ["ind_distr"], (11, 3): ["ind_food"], (5, 0): ["tra_bus"], (11, 4): ["ind_subst", "tra_depot"], (10, 4): ["tra_insp", "gov_drive"], (6, 0): ["gov_barrk"], (7, 1): ["gov_emerc"], (6, 5): ["com_offc2"], (7, 0): ["gov_dk"]}
HN = {(4, 3): ["gov_city"], (3, 3): ["com_mall"], (5, 3): ["com_hotel"], (4, 4): ["gov_court", "com_bank"], (3, 4): ["com_cinema", "com_cloth"], (5, 5): ["gov_polhq"], (1, 1): ["gov_hosp"], (2, 5): ["gov_school"], (6, 4): ["gov_fire"], (0, 3): ["tra_fuel", "com_fast"], (6, 1): ["ind_distr"], (7, 1): ["ind_wareh", "ind_garag"], (7, 0): ["tra_depot"], (2, 2): ["gov_libr", "gov_clinic"], (3, 1): ["tra_bus"], (6, 3): ["gov_univ"]}
HP = {(3, 3): ["gov_city"], (1, 4): ["com_hyper"], (2, 4): ["com_market", "com_furn"], (4, 3): ["gov_polst", "gov_serv"], (5, 5): ["gov_hosp"], (0, 0): ["ind_heavy"], (1, 0): ["ind_auto"], (2, 0): ["ind_food"], (3, 0): ["ind_crane", "ind_cont"], (4, 0): ["tra_bus"], (5, 0): ["ind_distr"], (6, 0): ["ind_frght", "ind_crane"], (0, 1): ["ind_subst", "ind_steel"], (7, 1): ["ind_heavy"], (0, 3): ["tra_fuel", "tra_insp"], (4, 1): ["ind_garag", "ind_maint"], (5, 2): ["gov_fire"], (4, 4): ["gov_school"], (7, 4): ["com_repair", "ind_steel"], (2, 1): ["ind_wareh", "ind_crane"]}

def populate(w, B):
    layout(w, B, "volvya", LV, HV); layout(w, B, "nordgrad", LN, HN); layout(w, B, "polarsk", LP, HP)
    w.put("tra_rail", -1220, -1660, 13.9, 180, "rail"); w.put("tra_rail", 1520, -2020, 9.9, 180, "rail"); w.put("tra_rail", 2100, 1300, 21.9, 270, "rail")
    for x, y, z, r, L in ((-1220, -1637, 13.95, 0, 1), (1520, -1997, 9.95, 0, 1), (2077, 1300, 21.95, 90, 1)): w.put("rod_apron" if 0 else "pad_sqr", *((x, y) if 0 else (x, y)), z-.2, 0, "rail") if 0 else None
    # airport
    z = 18.0; [w.put("rod_runwy", -2150+i*200, 1690, z, 0, "airport") for i in range(8)]; [w.put("rod_apron", x, 1545, z, 0, "airport") for x in (-1800, -1600, -1400, -1200, -1000, -800)]; [w.put("rod_apron", x, 1445, z, 0, "airport") for x in (-1500, -1300, -1100, -900)]
    w.put("tra_air", -1220, 1440, z+.13, 0, "airport"); w.put("tra_tower", -1080, 1450, z+.13, 0, "airport"); [w.put("tra_hangar", x, 1560, z+.13, 180, "airport") for x in (-1870, -1800, -1730)]; w.put("tra_park", -1370, 1430, z+.13, 0, "airport"); w.put("rod_city", -1220+65, 1326, z, 0, "airport"); w.put("rod_city", -1220-65, 1326, z, 0, "airport"); w.put("rod_cross", -1220, 1326, z, 0, "airport"); w.put("gov_milhq", -960, 1440, z+.13, 0, "airport"); w.put("gov_barrk", -880, 1440, z+.13, 0, "airport"); [w.put("str_lamp2", x, 1380, z, 0, "airport") for x in range(-1400, -1000, 40)]
    w.put("rod_apron", -1220, 1385, z-.02, 0, "airport")
    # villages
    for n, (x, y) in VILL.items():
        zv = VZ[(x, y)]; H_ = ["hou_izba1", "hou_izba2", "hou_izba3", "hou_ruin1", "hou_dach1", "hou_dach2", "hou_izba1", "hou_brk1", "hou_izba2"]; q = 0
        for sd in (-1, 1):
            for i in range(12): u = x-165+i*30; w.put(H_[(q*5+sd) % 9], u, y+sd*17, zv-.05, 180 if sd < 0 else 0, "villages"); q += 1; [w.put("lan_fence", u-9+d, y+sd*7.5, zv, 0, "villages") for d in (0, 13)]; w.put(R.choice(("lan_birch", "lan_maple", "lan_bush")), u+R.uniform(9, 13), y+sd*R.uniform(16, 30), zv-.1, R.uniform(0, 360), "villages")
        w.put("com_groc", x+191, y+18, zv, 0, "villages"); [w.put("str_lamp1", x-160+i*55, y-5.4, zv, 180, "villages") for i in range(7)]; w.put("str_power", x-150, y+45, zv-.2, 0, "villages"); w.put("lan_play", x+60, y+45, zv, 0, "villages")
    # highway equipment
    for p in w.paths[:4]:
        n = len(p.xy); 
        for i in range(6, n-6, 4): a = math.degrees(math.atan2(p.t[i][1], p.t[i][0])); sd = 1 if i % 8 else -1; q = p.xy[i]+p.n[i]*sd*9.2; w.put("str_lamp1", *q, p.z[i]-.05, a+(0 if sd > 0 else 180), "roads")
        for i in range(12, n-12, 30):
            if not w.bridge[p.name][i]: a = math.degrees(math.atan2(p.t[i][1], p.t[i][0])); q = p.xy[i]-p.n[i]*17; w.put("str_billb", *q, w.height(*q), a+75, "roads"); q = p.xy[i+3]-p.n[i+3]*9.4; w.put("str_sign60", *q, p.z[i+3], a-90, "roads"); w.put("str_guard", *(p.xy[i+5]-p.n[i+5]*9.6), p.z[i+5], a, "roads")
        i = n//2
    p = w.paths[1]; i = int(len(p.xy)*.30); w.put("tra_toll", *p.xy[i], p.z[i], math.degrees(math.atan2(p.t[i][1], p.t[i][0]))+90, "roads"); [w.put("str_jersey", *(p.xy[i+7]+p.t[i+7]*q), p.z[i+7], math.degrees(math.atan2(p.t[i+7][1], p.t[i+7][0])), "roads") for q in (-8, -4, 0, 4, 8)]; w.put("str_signno", *(p.xy[i+6]+p.n[i+6]*9.4), p.z[i+6], math.degrees(math.atan2(p.t[i+6][1], p.t[i+6][0]))+90, "roads")
    c = CITIES["volvya"]; w.put("tra_foot", *(np.array(line("volvya", 6, 4))+(0, 40)), c["z"]+.17, 0, "volvya"); w.put("tra_foot", *(np.array(line("nordgrad", 4, 2))+(0, 40)), 22.17, 0, "nordgrad"); w.put("gov_prison", 1780, -640, float(w.height(1780, -640))+.2, 0, "world"); w.put("ind_guard", 1520+11, -930, float(w.paths[1].z[12]), 90, "roads")
    # forests, rocks, reeds
    r = np.random.default_rng(9); X = r.uniform(-HALF+20, HALF-20, (60000, 2)); H = w.height(X[:, 0], X[:, 1]); f = w.forest(X[:, 0], X[:, 1]); d, _ = w.tr.query(X); sl = np.hypot(w.height(X[:, 0]+8, X[:, 1])-H, w.height(X[:, 0], X[:, 1]+8)-H)/8; ok = (H > 2) & (d > 24) & (sl < .6) & (H < 170) & (r.random(len(X)) < .02+.42*f)
    for x0, y0, x1, y1, _ in ZONES: ok &= ~((X[:, 0] > x0-12) & (X[:, 0] < x1+12) & (X[:, 1] > y0-12) & (X[:, 1] < y1+12))
    for x, y in VILL.values(): ok &= ~((abs(X[:, 0]-x) < 210) & (abs(X[:, 1]-y) < 55))
    ok &= np.hypot(X[:, 0]-1780, X[:, 1]+640) > 60
    for (x, y), h in zip(X[ok], H[ok]): t = R.random(); w.put("lan_spruce" if (h > 45 and t < .85) or t < .42 else "lan_pine" if t < .66 else "lan_birch" if t < .9 else "lan_bush", x, y, h-.15, R.uniform(0, 360), "nature")
    k = (sl > .45) & (H > 3) & (d > 20) & (r.random(len(X)) < .07); [w.put(R.choice(("lan_rock1", "lan_rock2")), x, y, h-.3, R.uniform(0, 360), "nature") for (x, y), h in zip(X[k], H[k])]
    k = (H > .1) & (H < 1.6) & (r.random(len(X)) < .5); [w.put("lan_reed", x, y, h-.1, 0, "nature") for (x, y), h in zip(X[k], H[k])]
    # interiors live far above the map
    for i, n in enumerate(("int_police", "int_bank", "int_hosp", "int_shop", "int_flat", "int_admin", "int_auto", "int_rail")): w.put(n, -2800+i*120, 2800, 1000, 0, "interiors", i+1)
