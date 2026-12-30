"""Architecture kit: facades with modelled openings, balconies, roofs, entrances.
Detail 2 = high-poly source, 1 = game mesh, 0 = LOD shell."""
import random
from .core import Mat, Frame, WORLD, wall_frame, Mesh
from .textures import sign, atlas

# ---- palette
WHITE = Mat("white", (240, 240, 236), 4); FRAMEW = Mat("white", (238, 238, 234), 2); FRAMED = Mat("metal", (62, 64, 68), 2); FRAMEB = Mat("planks", (150, 104, 66), 2)
METAL = Mat("metal", (178, 182, 186), 2); DARK = Mat("metal", (56, 58, 62), 2); RUST = Mat("metal", (150, 98, 70), 2); CONC = Mat("concrete", (214, 212, 206), 4); PLINTH = Mat("concrete", (140, 138, 134), 4)
BITUM = Mat("bitumen", (200, 200, 204), 6); SEAM_R = Mat("seam", (150, 66, 52), 4); SEAM_G = Mat("seam", (70, 104, 82), 4); SEAM_Z = Mat("seam", (170, 176, 182), 4); SEAM_B = Mat("seam", (72, 92, 120), 4)
RT = Mat("rtile", (168, 84, 60), 2.4); RTB = Mat("rtile", (108, 80, 66), 2.4); RTG = Mat("rtile", (92, 96, 100), 2.4)
ASPH = Mat("asphalt", (255, 255, 255), 6); PAVE = Mat("paving", (255, 255, 255), 4); GRASS = Mat("grass", (255, 255, 255), 9); RED = Mat("metal", (190, 44, 38), 2); BLUE = Mat("metal", (44, 88, 156), 2); YEL = Mat("metal", (226, 178, 48), 2); GREEN = Mat("metal", (60, 112, 70), 2); ORANGE = Mat("metal", (214, 104, 36), 2)
G_DAY = Mat("glass", (225, 235, 240), 4, (46, 56, 78)); G_CUR = Mat("glass_c", (255, 255, 255), 4, (52, 56, 70)); G_LIT = Mat("glass_c", (250, 248, 244), 4, (255, 206, 132)); G_SHOP = Mat("glass", (205, 215, 215), 4, (255, 232, 190)); G_COLD = Mat("glass", (215, 228, 236), 4, (196, 220, 255))
LAMP = Mat("white", (255, 250, 236), 2, (255, 236, 190)); STREET = Mat("street", (255, 255, 255), 1); STREETN = Mat("street", (254, 255, 255), 1, (235, 235, 235))
def P(*c): return Mat("plaster", c, 5)
def B(*c): return Mat("brick", c, 2.4)
def ST(*c): return Mat("stone", c, 3)
def TL(*c): return Mat("tile", c, 2.4)
def PN(*c, t=3.2): return Mat("panel", c, t)
def CR(*c): return Mat("corrug", c, 3)

def tr_(st): return bool(st.get("trim"))
def seed(m): return random.Random("v"+m.name)

# ---- wall openings
def opening(m, F, u0, v0, bw, fh, wall, W, H, sill):
    """Wall panel of one bay with a rectangular hole; returns hole rectangle."""
    a, b = u0+(bw-W)/2, u0+(bw+W)/2; c, d = v0+sill, v0+sill+H
    if sill > .01: m.fquad(F, u0, v0, u0+bw, c, 0, wall)
    if v0+fh-d > .01: m.fquad(F, u0, d, u0+bw, v0+fh, 0, wall)
    if a-u0 > .01: m.fquad(F, u0, c, a, d, 0, wall); m.fquad(F, b, c, u0+bw, d, 0, wall)
    return a, c, b, d

def reveal(m, F, r, dep, mat, sides=True):
    a, c, b, d = r; q = m.quad; p = F.p
    q(p(a, c, 0), p(b, c, 0), p(b, c, -dep), p(a, c, -dep), mat); q(p(a, d, -dep), p(b, d, -dep), p(b, d, 0), p(a, d, 0), mat)
    if sides: q(p(a, c, 0), p(a, c, -dep), p(a, d, -dep), p(a, d, 0), mat); q(p(b, c, -dep), p(b, c, 0), p(b, d, 0), p(b, d, -dep), mat)

def glaze(m, F, r, dep, st, rnd, leaves=2, transom=False, far=False):
    a, c, b, d = r; k = rnd.random(); g = st.get("glass") or (G_LIT if k < .30 else G_CUR if k < .72 else G_DAY); fr = st.get("frame", FRAMEW)
    m.fit(F, a, c, b, d, -dep, g)
    if far: return
    t = .05; w1 = -dep+.05
    if m.detail >= 2:
        for x in ((a, c, b, c+t), (a, d-t, b, d), (a, c+t, a+t, d-t), (b-t, c+t, b, d-t)): m.box(F, x[0], x[1], -dep, x[2], x[3], w1, fr, "b")
        m.box(F, b-(b-a)/leaves-.05, (c+d)/2-.06, w1, b-(b-a)/leaves-.025, (c+d)/2+.06, w1+.04, METAL, "b")   # handle
    for i in range(1, leaves):
        x = a+(b-a)*i/leaves
        if m.detail >= 2: m.box(F, x-t*.7, c, -dep, x+t*.7, d, w1+.01, fr, "btd")
        else: m.fquad(F, x-t, c, x+t, d, -dep+.02, fr)
    if transom:
        y = c+(d-c)*.72; m.fquad(F, a, y-t*.7, b, y+t*.7, -dep+.025, fr)

def c_window(m, F, u, v, bw, fh, st, rnd, floor=0, W=None, H=None, sill=None):
    W, H, sill = W or st["W"], H or st["H"], st["sill"] if sill is None else sill
    r = opening(m, F, u, v, bw, fh, st["wall"], W, H, sill); far = m.detail == 1 and floor > 4
    reveal(m, F, r, st["dep"], st.get("rev", WHITE), not far); glaze(m, F, r, st["dep"], st, rnd, st.get("leaves", 2), st.get("transom"), far)
    if not far: m.box(F, r[0]-.06, r[1]-.05, 0, r[2]+.06, r[1], .10, st.get("sillm", METAL), "bd" if m.detail > 1 else "bdlrt" if tr_(st) else "bdlr")
    tr = st.get("trim")
    if tr:
        t = st.get("tw", .16); q = .06
        for x in ((r[0]-t, r[3], r[2]+t, r[3]+t*1.3), (r[0]-t, r[1], r[0], r[3]), (r[2], r[1], r[2]+t, r[3])): m.box(F, x[0], x[1], 0, x[2], x[3], q, tr, "b" if m.detail > 1 else "bdlrt")
        if m.detail > 1: m.box(F, r[0]-t*1.5, r[3]+t*1.3, 0, r[2]+t*1.5, r[3]+t*1.8, q*2.4, tr, "b")
    if rnd.random() < st.get("ac", 0): ac_unit(m, F, r[2]+.05, r[1]-.75)

def ac_unit(m, F, u, v):
    m.box(F, u, v, .12, u+.8, v+.55, .42, WHITE, "b")
    if m.detail > 1:
        m.cyl(F, u+.32, v+.28, .2, .2, .42, .44, 14, DARK); m.box(F, u+.05, v-.05, 0, u+.1, v, .42, METAL, "b"); m.box(F, u+.7, v-.05, 0, u+.75, v, .42, METAL, "b"); m.beam(F.p(u+.75, v+.1, .1), F.p(u+.75, v-1.2, .03), .02, DARK, 4)

def rail_bars(m, F, u0, u1, v, h, w, mat, step=.14):
    m.box(F, u0, v+h-.05, w-.03, u1, v+h, w+.03, mat); m.box(F, u0, v+.08, w-.02, u1, v+.12, w+.02, mat, "" if m.detail > 1 else "bd")
    n = max(2, int((u1-u0)/(step if m.detail > 1 else .45)))
    for i in range(n+1):
        x = u0+(u1-u0)*i/n
        if m.detail > 1: m.box(F, x-.012, v+.1, w-.012, x+.012, v+h-.05, w+.012, mat, "td")
        else: m.fquad(F, x-.02, v+.1, x+.02, v+h-.05, w, mat); m.quad(F.p(x+.02, v+.1, w-.01), F.p(x-.02, v+.1, w-.01), F.p(x-.02, v+h-.05, w-.01), F.p(x+.02, v+h-.05, w-.01), mat)

def c_balcony(m, F, u, v, bw, fh, st, rnd, floor=0):
    kind = st.get("balc", "panel"); D = st.get("bd", 1.15); far = m.detail == 1 and floor > 4; r = opening(m, F, u, v, bw, fh, st["wall"], min(bw-.7, 2.3), fh-.55, .12)
    reveal(m, F, r, .1, st.get("rev", WHITE), not far); glaze(m, F, r, .1, st, rnd, 3, False, far)
    a, b = u+.18, u+bw-.18; pm = st.get("balcm", CONC)
    m.box(F, a, v-.12, 0, b, v+.04, D, CONC, "b"); T = .06
    if kind == "bars" and not far:
        rail_bars(m, F, a+.04, b-.04, v+.04, 1.05, D-.05, pm)
        for x, s in ((a+.04, 1), (b-.04, -1)): S = Frame(F.p(x, 0, 0), F.w if s < 0 else -F.w, F.v, F.u*-s if s > 0 else F.u); rail_bars(m, S, 0 if s < 0 else -D+.05, D-.05 if s < 0 else 0, v+.04, 1.05, 0, pm)
    else:
        g = Mat("glass", (190, 214, 220), 2, (60, 70, 90)) if kind == "glass" else pm
        m.box(F, a, v+.04, D-T, b, v+1.08, D, g, "d"); m.box(F, a, v+.04, 0, a+T, v+1.08, D-T, g, "bdf"); m.box(F, b-T, v+.04, 0, b, v+1.08, D-T, g, "bdf")
        if kind == "glass": m.box(F, a, v+1.06, D-T-.02, b, v+1.12, D+.02, METAL, "d")
    if kind == "closed" or (kind == "panel" and rnd.random() < st.get("closed", .45)):       # owner-glazed balcony
        top = v+fh-.14; q = (a+.02, v+1.08, b-.02, top); fr = rnd.choice((FRAMEW, FRAMEW, FRAMEB, FRAMEW)); m.fit(F, *q, D-.04, rnd.choice((G_DAY, G_CUR, G_LIT)))
        for x, s in ((a+.02, 0), (b-.02, 1)):
            S = Frame(F.p(x, 0, 0), F.w if s == 0 else -F.w, F.v, -F.u if s == 0 else F.u); m.fit(S, *((0, v+1.08, D-.04, top) if s == 0 else (-D+.04, v+1.08, 0, top)), 0, G_DAY)
        if not far:
            for i in range(5): x = a+.02+(b-a-.04)*i/4; m.fquad(F, x-.03, v+1.08, x+.03, top, D-.02, fr)
            m.fquad(F, a, top-.07, b, top, D-.015, fr)

def c_blank(m, F, u, v, bw, fh, st, rnd, floor=0): m.fquad(F, u, v, u+bw, v+fh, 0, st["wall"])

def c_shop(m, F, u, v, bw, fh, st, rnd, floor=0, door=False):
    fr = st.get("sframe", FRAMED); H = min(fh-.9, 3.2); r = opening(m, F, u, v, bw, fh, st.get("gwall", st["wall"]), bw-.5, H, 0 if door else .35); reveal(m, F, r, .22, fr); m.fit(F, *r, -.22, G_SHOP); a, c, b, d = r
    n = 2 if door else max(2, round((b-a)/1.6)); t = .045
    for i in range(1, n): x = a+(b-a)*i/n; m.box(F, x-t, c, -.22, x+t, d, -.14, fr, "btd")
    m.box(F, a, d-.75, -.22, b, d-.68, -.14, fr, "blr")
    if door:
        for s in (-1, 1): x = (a+b)/2+s*.12; m.box(F, x-.02, 1.0+v, -.14, x+.02, 1.5+v, -.08, METAL, "b")

def c_door(m, F, u, v, bw, fh, st, rnd, floor=0):
    """Residential stairwell entrance: steel door, canopy, steps, intercom, mailbox, lamp."""
    W, H = 1.5, 2.2; r = opening(m, F, u, v, bw, fh, st.get("gwall", st["wall"]), W, H, .02); reveal(m, F, r, .3, st.get("rev", WHITE)); a, c, b, d = r
    m.fquad(F, a, c, b, d, -.3, st.get("door", Mat("metal", (92, 64, 48), 2))); m.fquad(F, b-.45, c, b-.42, d, -.29, DARK); m.box(F, a+.9, c+1.0, -.3, a+.94, c+1.3, -.22, METAL, "b")
    m.box(F, a-.5, d+.3, 0, b+.5, d+.45, 1.5, st.get("canopy", CONC), "b"); m.box(F, a-.5, d+.45, 0, b+.5, d+.5, 1.55, SEAM_Z, "bd")
    m.box(F, a-.6, v-.6, 0, b+.6, v, 1.6, CONC, "bd"); m.box(F, a-.6, v-.6, 1.6, b+.6, v-.17, 1.95, CONC, "bd"); m.box(F, a-.6, v-.6, 1.95, b+.6, v-.34, 2.3, CONC, "bd")
    for x in (a-.42, b+.42): m.box(F, x-.05, v, 1.35, x+.05, d+.3, 1.45, METAL, "td")
    m.box(F, b+.2, v+1.3, 0, b+.38, v+1.6, .05, DARK, "b"); m.fquad(F, b+.23, v+1.45, b+.35, v+1.56, .055, G_COLD)       # intercom
    m.box(F, (a+b)/2-.12, d+.08, 0, (a+b)/2+.12, d+.2, .12, LAMP, "b")
    if m.detail > 1:
        m.box(F, a-.75, v+1.0, 0, a-.25, v+1.6, .16, BLUE, "b"); m.box(F, a-1.6, v+.7, 0, a-1.0, v+1.6, .2, METAL, "b")       # mailbox, electrical panel
        for i in range(7): m.box(F, a+.12+i*.2, c+.1, -.3, a+.15+i*.2, c+.8, -.285, DARK, "b")

def c_gate(m, F, u, v, bw, fh, st, rnd, floor=0):
    W, H = bw-.8, min(fh-.6, st.get("gateh", 4.2)); r = opening(m, F, u, v, bw, fh, st.get("gwall", st["wall"]), W, H, .02); reveal(m, F, r, .25, DARK); g = st.get("gatem", Mat("metal", (170, 176, 182), 3)); n = int(H/.55) if m.detail > 1 else int(H/1.0)
    for i in range(n):
        y0, y1 = r[1]+(r[3]-r[1])*i/n, r[1]+(r[3]-r[1])*(i+1)/n; m.fquad(F, r[0], y0, r[2], y1-.04, -.25, g); m.fquad(F, r[0], y1-.04, r[2], y1, -.255, DARK)
    for i in range(3): x = r[0]+W*(i+.5)/3; m.fquad(F, x-.3, v+H*.62, x+.3, v+H*.62+.3, -.24, G_DAY)
    for x in (r[0]-.2, r[2]+.05): m.box(F, x, v, 0, x+.15, v+1.0, .16, YEL, "bd")
    m.box(F, (r[0]+r[2])/2-.2, r[3]+.12, 0, (r[0]+r[2])/2+.2, r[3]+.25, .3, LAMP, "b")

CELLS = dict(w=c_window, b=c_balcony, x=c_blank, s=c_shop, d=c_door, g=c_gate, D=lambda *a: c_shop(*a, door=True))

def curtain(m, F, L, v0, floors, fh, st, rnd, bay=1.8):
    """Glass curtain wall: glass per panel, continuous mullions and spandrels."""
    n = max(1, round(L/bay)); w = L/n; H = floors*fh; g = st.get("cglass", G_DAY); fr = st.get("frame", FRAMED); sp = st.get("spandrel", st["wall"]); bh = st.get("sph", .7); step = 1 if m.detail > 1 else 2
    for f in range(floors):
        m.fquad(F, 0, v0+f*fh, L, v0+f*fh+bh, 0, sp)
        for i in range(0, n, step):
            j = min(n, i+step); m.fit(F, i*w, v0+f*fh+bh, j*w, v0+(f+1)*fh, -.03, G_LIT if rnd.random() < .16 else g)
        if m.detail > 1: m.box(F, 0, v0+f*fh+bh-.05, 0, L, v0+f*fh+bh, .06, fr, "b")
    for i in range(0, n+1, step if step < n else 1): m.box(F, i*w-.035, v0, -.03, i*w+.035, v0+H, st.get("fin", .10), fr, "btd")

def lod_wall(m, F, L, v0, floors, fh, st, nb):
    c = {"curtain": "cell_glass", "ind": "cell_ind"}.get(st.get("kind"), "cell_win"); k = st["wall"].col[:3]
    if st["wall"].tex == "brick": k = tuple(int(x*.93) for x in k)
    m.fquad(F, 0, v0, L, v0+floors*fh, 0, Mat(c, k, 4, (90, 86, 84)), [(0, floors/4), (nb/4, floors/4), (nb/4, 0), (0, 0)])

# ---- masses
BASE = dict(wall=P(220, 214, 200), W=1.5, H=1.5, sill=.85, dep=.16, bw=3.2, fh=2.9, gfh=None, pat=None, plinth=.5, ac=.04)
def style(**k): d = dict(BASE); d.update(k); return d

def mass(m, x0, y0, x1, y1, z, floors, st, sides="SENW", roof="flat", col=True, rnd=None, **rk):
    """One building volume. st['pat'](side, floor, bay, nbays) -> cell letter."""
    rnd = rnd or seed(m); fh = st["fh"]; g = st["gfh"] or fh; pl = st["plinth"] if z < .01 else 0; H = z+pl+(g+(floors-1)*fh); LX, LY = x1-x0, y1-y0
    if col: m.col(x0, y0, z, x1, y1, H+.3)
    for s in sides:
        F = {"S": wall_frame(x0, y0, z, "S"), "E": wall_frame(x1, y0, z, "E"), "N": wall_frame(x1, y1, z, "N"), "W": wall_frame(x0, y1, z, "W")}[s]; L = LX if s in "SN" else LY; nb = max(1, round(L/st["bw"])); bw = L/nb
        if m.detail == 0: lod_wall(m, F, L, 0, floors, (H-z)/floors, st, nb); continue
        if pl: m.box(F, 0, -.6, -.02, L, pl, .06, st.get("plm", PLINTH), "bdlr")
        for f in range(floors):
            v = pl+(0 if f == 0 else g+(f-1)*fh); h = g if f == 0 else fh; row = [st["pat"](s, f, b, nb) if st["pat"] else "w" for b in range(nb)]
            if "c" in row:
                if f == 0 or row[0] != "c" or st["pat"](s, f-1, 0, nb) != "c":
                    k = f
                    while k < floors and st["pat"](s, k, 0, nb) == "c": k += 1
                    if f == 0 and g != fh: curtain(m, F, L, v, 1, g, st, rnd); k > 1 and curtain(m, F, L, v+g, k-1, fh, st, rnd)
                    else: curtain(m, F, L, v, k-f, fh, st, rnd)
                continue
            b = 0
            while b < nb:
                c = row[b]; e = b+1
                if c == "x":
                    while e < nb and row[e] == "x": e += 1
                CELLS[c](m, F, b*bw, v, (e-b)*bw, h, {**st, **(st.get("gst") or {})} if f == 0 else st, rnd, f); b = e
            if st.get("belt") and f in st["belt"]: m.box(F, -.1, v-.12, 0, L+.1, v+.14, .14, st.get("beltm", WHITE), "b")
        if m.detail > 1 and st["wall"].tex == "panel":
            for b in range(1, nb): m.fquad(F, b*bw-.02, pl, b*bw+.02, H-z, .006, PLINTH)
        if st.get("quoin"):
            for u in (0, L-.55):
                for i in range(int((H-z)/.6)): m.box(F, u-(0 if u else .05), .05+i*.6, 0, u+(.55 if i % 2 else .38)+(.05 if u else 0), .05+i*.6+.52, .05, st["quoin"], "b" if m.detail > 1 else "btdl" if u else "btdr")
        if st.get("pipe", 1) and s in "SN" and L > 8:
            for u in (.25, L-.25):
                n = 8 if m.detail > 1 else 5; X = Frame(F.p(u, .15, .12), F.u, -F.w, F.v); m.cyl(X, 0, 0, .06, .06, 0, H-z-.2, n, st.get("pipem", METAL), cap=False)
    if roof: ROOFS[roof](m, x0, y0, x1, y1, H, st, rnd, **rk)
    return H

def r_flat(m, x0, y0, x1, y1, H, st, rnd, par=.7, lift=True, vents=True, **k):
    pm = st.get("parm", st["wall"]); t = .25; m.quad((x0, y0, H), (x1, y0, H), (x1, y1, H), (x0, y1, H), st.get("roofm", BITUM))
    if m.detail == 0:
        for F, L in ((wall_frame(x0, y0, H, "S"), x1-x0), (wall_frame(x1, y0, H, "E"), y1-y0), (wall_frame(x1, y1, H, "N"), x1-x0), (wall_frame(x0, y1, H, "W"), y1-y0)): m.fquad(F, 0, 0, L, par, 0, pm)
    else:
        for b in ((x0, y0, x1, y0+t), (x0, y1-t, x1, y1), (x0, y0+t, x0+t, y1-t), (x1-t, y0+t, x1, y1-t)): m.block(b[0], b[1], H, b[2], b[3], H+par, pm); m.block(b[0]-.05, b[1]-.05, H+par, b[2]+.05, b[3]+.05, H+par+.06, METAL)
        if st.get("cornice"):
            c, w = st["cornice"]; [m.block(x0-w*q, y0-w*q, H-.5+q*.3, x1+w*q, y1+w*q, H-.18+q*.3, c, bottom=True) for q in ((.45, .75, 1) if m.detail > 1 else (.6, 1))]
    LX, LY = x1-x0, y1-y0
    if lift and LX > 9 and LY > 8:
        n = max(1, int(LX/24)); 
        for i in range(n):
            cx, cy = x0+LX*(i+.5)/n, (y0+y1)/2+LY*.12; m.block(cx-2.2, cy-1.7, H, cx+2.2, cy+1.7, H+2.7, st["wall"], BITUM)
            if m.detail: m.block(cx-2.4, cy-1.9, H+2.7, cx+2.4, cy+1.9, H+2.85, CONC, bottom=True); m.fquad(wall_frame(cx-.5, cy-1.7, H, "S"), 0, 0, 1, 2.1, .02, DARK)
    if vents and m.detail and LX > 7 and LY > 6:
        for i in range(max(2, int(LX/7))):
            vx, vy = rnd.uniform(x0+1.5, x1-1.5), rnd.choice((y0+1.6, y1-1.9)); m.block(vx-.35, vy-.3, H, vx+.35, vy+.3, H+1.1, B(190, 110, 84)); m.block(vx-.45, vy-.4, H+1.2, vx+.45, vy+.4, H+1.26, METAL, bottom=True)
        if m.detail > 1:
            for i in range(int(LX/10)+1): vx = rnd.uniform(x0+2, x1-2); m.beam((vx, y0+3, H), (vx, y0+3, H+3), .03, METAL); [m.beam((vx-.6, y0+3, H+q), (vx+.6, y0+3, H+q), .015, METAL) for q in (2.2, 2.5, 2.8)]
        if st.get("hvac"):
            for i in range(st["hvac"]): vx = x0+LX*(i+.5)/st["hvac"]; vy = y0+LY*.32; m.block(vx-1.5, vy-1, H+.2, vx+1.5, vy+1, H+1.7, METAL); [m.cyl(WORLD, vx+q, vy, .55, .55, H+1.7, H+1.85, 12, DARK) for q in (-.7, .7)]

def r_gable(m, x0, y0, x1, y1, H, st, rnd, rise=None, ov=.5, axis="x", mat=None, chimney=True, dormer=0, **k):
    mat = mat or st.get("roofm", SEAM_R); W = (y1-y0) if axis == "x" else (x1-x0); rise = rise or W*.36; sl = rise/(W/2)
    if axis == "x": T = lambda a, b, z: (a, b, z); a0, a1, b0, b1 = x0, x1, y0, y1
    else: T = lambda a, b, z: (b, a, z); a0, a1, b0, b1 = y0, y1, x0, x1
    fl = axis != "x"; bm = (b0+b1)/2; top = H+rise; ez = H-ov*sl
    def q(*p, mt=mat): p = [T(*x) for x in p]; m.quad(*(p[::-1] if fl else p), mt)
    def t(*p, mt=mat): p = [T(*x) for x in p]; m.tri(*(p[::-1] if fl else p), mt)
    q((a0-ov, b0-ov, ez), (a1+ov, b0-ov, ez), (a1+ov, bm, top), (a0-ov, bm, top)); q((a1+ov, b1+ov, ez), (a0-ov, b1+ov, ez), (a0-ov, bm, top), (a1+ov, bm, top))
    gm = st.get("gablem", st["wall"]); t((a0, b1, H), (a0, b0, H), (a0, bm, top-.02), mt=gm); t((a1, b0, H), (a1, b1, H), (a1, bm, top-.02), mt=gm)
    if m.detail:
        th = .16; tr = st.get("trimr", WHITE)
        q((a1+ov, b0-ov, ez-th), (a0-ov, b0-ov, ez-th), (a0-ov, bm, top-th), (a1+ov, bm, top-th), mt=tr); q((a0-ov, b1+ov, ez-th), (a1+ov, b1+ov, ez-th), (a1+ov, bm, top-th), (a0-ov, bm, top-th), mt=tr)
        for a, s in ((a0-ov, 1), (a1+ov, -1)):
            for b, sg in ((b0-ov, 1), (b1+ov, -1)):
                p = [(a, b, ez), (a, b, ez-th), (a, bm, top-th), (a, bm, top)]; q(*(p if s*sg > 0 else p[::-1]), mt=tr)
        q((a0-ov, b0-ov, ez-th), (a1+ov, b0-ov, ez-th), (a1+ov, b0-ov, ez), (a0-ov, b0-ov, ez), mt=METAL); q((a1+ov, b1+ov, ez-th), (a0-ov, b1+ov, ez-th), (a0-ov, b1+ov, ez), (a1+ov, b1+ov, ez), mt=METAL)
        if chimney: cx, cy = a0+(a1-a0)*.3, bm+W*.14; X, Y, _ = T(cx, cy, 0); m.block(X-.35, Y-.35, H+rise*.3, X+.35, Y+.35, top+.9, B(178, 96, 72)); m.block(X-.45, Y-.45, top+.9, X+.45, Y+.45, top+1.02, CONC, bottom=True)
        for i in range(dormer if axis == "x" else 0):
            c = a0+(a1-a0)*(i+.5)/dormer; z0 = H+.35; yb = b0+(W/2)*.9; F = wall_frame(c-.9, b0+.55, z0, "S"); s2 = {**st, "wall": gm}; c_window(m, F, 0, 0, 1.8, 1.6, s2, rnd, 0, 1.1, 1.1, .25); D = b0+.55
            m.quad((c+.9, D, z0), (c+.9, yb, z0), (c+.9, yb, z0+1.6), (c+.9, D, z0+1.6), gm); m.quad((c-.9, yb, z0), (c-.9, D, z0), (c-.9, D, z0+1.6), (c-.9, yb, z0+1.6), gm)
            m.tri((c-.9, D, z0+1.6), (c+.9, D, z0+1.6), (c, D, z0+2.3), gm); m.quad((c-1.1, D-.25, z0+1.45), (c, D-.25, z0+2.35), (c, yb, z0+2.35), (c-1.1, yb, z0+1.45), mat); m.quad((c, D-.25, z0+2.35), (c+1.1, D-.25, z0+1.45), (c+1.1, yb, z0+1.45), (c, yb, z0+2.35), mat)

def r_hip(m, x0, y0, x1, y1, H, st, rnd, rise=None, ov=.5, mat=None, chimney=True, **k):
    mat = mat or st.get("roofm", RT); w = min(x1-x0, y1-y0)/2; rise = rise or w*.62; X0, Y0, X1, Y1 = x0-ov, y0-ov, x1+ov, y1+ov; z = H-.05; q = (w+ov); 
    if x1-x0 >= y1-y0: a, b = (X0+q, (Y0+Y1)/2, H+rise), (X1-q, (Y0+Y1)/2, H+rise)
    else: a, b = ((X0+X1)/2, Y0+q, H+rise), ((X0+X1)/2, Y1-q, H+rise)
    c = [(X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z)]
    if x1-x0 >= y1-y0: m.quad(c[0], c[1], b, a, mat); m.quad(c[2], c[3], a, b, mat); m.tri(c[1], c[2], b, mat); m.tri(c[3], c[0], a, mat)
    else: m.tri(c[0], c[1], a, mat); m.tri(c[2], c[3], b, mat); m.quad(c[1], c[2], b, a, mat); m.quad(c[3], c[0], a, b, mat)
    if m.detail:
        m.block(X0, Y0, z-.22, X1, Y1, z, WHITE, bottom=True)
        if chimney: cx, cy = x0+(x1-x0)*.35, (y0+y1)/2+w*.2; m.block(cx-.4, cy-.4, H, cx+.4, cy+.4, H+rise+.9, B(170, 92, 70)); m.block(cx-.5, cy-.5, H+rise+.9, cx+.5, cy+.5, H+rise+1.02, CONC, bottom=True)

def r_saw(m, x0, y0, x1, y1, H, st, rnd, n=4, rise=2.6, **k):
    w = (x1-x0)/n; mat = st.get("roofm", SEAM_Z)
    for i in range(n):
        a, b = x0+i*w, x0+(i+1)*w; m.quad((a, y0, H), (b, y0, H+rise), (b, y1, H+rise), (a, y1, H), mat); m.fit(wall_frame(b, y0, H, "E"), .3, .35, y1-y0-.3, rise-.25, .02, G_DAY); m.quad((b, y0, H), (b, y1, H), (b, y1, H+rise), (b, y0, H+rise), st["wall"]); m.tri((a, y0, H), (b, y0, H), (b, y0, H+rise), st["wall"]); m.tri((b, y1, H), (a, y1, H), (b, y1, H+rise), st["wall"])
        if m.detail: [m.fquad(wall_frame(b, y0, H, "E"), v-.04, .35, v+.04, rise-.25, .04, FRAMED) for v in [q*1.6 for q in range(1, int((y1-y0)/1.6))]]

def r_barrel(m, x0, y0, x1, y1, H, st, rnd, rise=None, n=14, **k):
    import math; mat = st.get("roofm", SEAM_Z); cx, r = (x0+x1)/2, (x1-x0)/2; rise = rise or r*.6; n = 8 if m.detail == 0 else n*m.detail; p = [(cx-r*math.cos(math.pi*i/n), H+rise*math.sin(math.pi*i/n)) for i in range(n+1)]
    for i in range(n):
        (a, za), (b, zb) = p[i], p[i+1]; m.quad((a, y0-.3, za), (b, y0-.3, zb), (b, y1+.3, zb), (a, y1+.3, za), mat, [(0, i*.4), (0, i*.4+.4), ((y1-y0)/4, i*.4+.4), ((y1-y0)/4, i*.4)]); m.tri((a, y0, za), (cx, y0, H), (b, y0, zb), st["wall"]); m.tri((b, y1, zb), (cx, y1, H), (a, y1, za), st["wall"])
def r_none(*a, **k): pass
ROOFS = dict(flat=r_flat, gable=r_gable, hip=r_hip, saw=r_saw, barrel=r_barrel, none=r_none)

# ---- applied parts
def board(m, brand, cx, y, z, w, facing="S", mount=True):
    """Illuminated brand box sign, proud of the facade on brackets."""
    t, r = sign(brand); h = w/8; n = {"S": (0, -1), "N": (0, 1), "E": (1, 0), "W": (-1, 0)}[facing]; F = wall_frame(cx-(w/2 if facing == "S" else -w/2 if facing == "N" else 0), y, z, facing) if facing in "SN" else wall_frame(cx, y+(-w/2 if facing == "E" else w/2), z, facing)
    m.fit(F, 0, 0, w, h, .28, Mat(t, (255, 255, 255), 1, (255, 255, 255)), r)
    if m.detail: m.box(F, -.05, -.05, .06, w+.05, h+.05, .27, DARK, "")
    if m.detail > 1 and mount: [m.box(F, w*q, h*.4, 0, w*q+.06, h*.4+.06, .1, METAL, "b") for q in (.1, .5, .9)]

def canopy(m, x0, y0, x1, z, mat, D=2.4, posts=False):
    m.block(x0, y0-D, z, x1, y0, z+.28, mat, bottom=True)
    if posts and m.detail:
        for x in (x0+.3, x1-.3): m.cyl(WORLD, x, y0-D+.3, .09, .09, 0, z, 8*m.detail, METAL, cap=False)

def portico(m, x0, x1, y, z0, H, D=4, n=6, col=CONC, ped=True, base=1.0):
    """Classical colonnade with entablature, pediment and stair."""
    k = 10 if m.detail == 1 else 22 if m.detail else 4
    for i in range(n):
        x = x0+.6+(x1-x0-1.2)*i/(n-1); m.cyl(WORLD, x, y-D+.7, .46, .38, z0+base, H, k, col, cap=False)
        if m.detail: m.block(x-.6, y-D+.1, z0+base, x+.6, y-D+1.3, z0+base+.25, col); m.block(x-.58, y-D+.12, H-.25, x+.58, y-D+1.28, H, col, bottom=True)
    m.block(x0-.2, y-D-.1, H, x1+.2, y, H+1.0, col, bottom=True); m.block(x0-.5, y-D-.4, H+1.0, x1+.5, y, H+1.25, WHITE, bottom=True)
    if ped:
        t = H+1.25+(x1-x0)*.14; c = (x0+x1)/2; Y = y-D-.1; m.tri((x0-.3, Y, H+1.25), (x1+.3, Y, H+1.25), (c, Y, t), col); m.quad((x0-.6, Y-.3, H+1.25), (c, Y-.3, t+.2), (c, y+2, t+.2), (x0-.6, y+2, H+1.25), SEAM_G); m.quad((c, Y-.3, t+.2), (x1+.6, Y-.3, H+1.25), (x1+.6, y+2, H+1.25), (c, y+2, t+.2), SEAM_G)
    m.block(x0-.2, y-D-.1, -.5, x1+.2, y, z0+base, CONC, col=True)
    s = max(3, round(base/.17))
    for i in range(s): m.block(x0+.5, y-D-.1-(i+1)*.34, -.5, x1-.5, y-D-.1-i*.34, z0+base*(1-(i+1)/(s+1)), CONC)
    m.col(x0+.5, y-D-.1-s*.34, 0, x1-.5, y-D-.1, z0+base*.5)

def fence(m, x0, y0, x1, y1, h=1.8, mat=DARK, kind="bars"):
    """Straight fence run between two points (axis aligned)."""
    import math; L = math.hypot(x1-x0, y1-y0); u = ((x1-x0)/L, (y1-y0)/L, 0); F = Frame((x0, y0, 0), u, (0, 0, 1), (u[1], -u[0], 0)); n = max(1, round(L/2.5))
    for i in range(n+1): m.box(F, L*i/n-.05, -.4, -.05, L*i/n+.05, h+.1, .05, mat, "d")
    if kind == "solid": m.box(F, 0, .05, -.03, L, h, .03, mat, "d")
    else: rail_bars(m, F, 0, L, 0, h, 0, mat, .16)
    m.col(min(x0, x1)-.1, min(y0, y1)-.1, 0, max(x0, x1)+.1, max(y0, y1)+.1, h)
