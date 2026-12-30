"""Asset catalogue: every entry is an own design (massing, bays, palette, brand)."""
import math
from .core import Mat, Mesh, WORLD, wall_frame, Frame
from .arch import *
A = {}       # name -> dict(cat, title, fn, kw, dist)
def asset(name, cat, title, kw="", dist=220, **meta):
    def d(fn): A[name] = dict(name=name, cat=cat, title=title, fn=fn, kw=kw, dist=dist, **meta); return fn
    return d
def make(name, detail=1):
    m = Mesh(("lod_" if detail == 0 else "vlv_")+name, detail); m.name = name; A[name]["fn"](m); m.name = ("lod_" if detail == 0 else "vlv_")+name; return m
def row(name, cat, title, kw, fn, **meta): asset(name, cat, title, kw, **meta)(fn)

# ============================================================ RESIDENTIAL
def resid(floors, LX, LY, ent, bays, kw_roof="flat", **s):
    """Slab block: ent = entrances, bays(bay, nb) = balcony bays."""
    def fn(m):
        n = max(1, round(LX/s.get("bw", 3.2))); doors = {int((i+.5)*n/ent) for i in range(ent)}
        def pat(side, f, b, nb):
            if side in "EW": return "x" if s.get("blind", 1) and b != nb//2 else "w"
            if side == "N" and f == 0 and b in doors: return "d"
            if side == "S" and f > 0 and bays(b, nb): return "b"
            return "w"
        st = style(pat=pat, **{k: v for k, v in s.items() if k not in ("blind", "rk")}); mass(m, -LX/2, -LY/2, LX/2, LY/2, 0, floors, st, roof=kw_roof, **s.get("rk", {}))
    return fn
K = "Soviet residential blocks; Russian residential architecture"
R = "RESIDENTIAL"
row("res_k5a", R, "Five-storey Khrushchyovka, cream panel", K+"; khrushchyovka facade", resid(5, 51.2, 12, 4, lambda b, n: b % 4 in (0, 3), wall=PN(226, 214, 186), balcm=Mat("corrug", (120, 156, 170), 2)))
row("res_k5b", R, "Five-storey Khrushchyovka, silicate brick", K+"; brick khrushchyovka", resid(5, 41.6, 12, 3, lambda b, n: b % 4 == 1, wall=B(216, 206, 194), balcm=Mat("corrug", (172, 96, 74), 2), kw_roof="gable", roofm=SEAM_Z, rk=dict(rise=2.6)))
row("res_k5c", R, "Five-storey Khrushchyovka, renovated two-tone", K+"; renovated five-storey", resid(5, 38.4, 13, 3, lambda b, n: b % 3 == 1, wall=P(232, 190, 128), balcm=P(246, 240, 226), balc="closed", belt=(1,), trim=WHITE))
row("res_p9a", R, "Nine-storey panel slab, blue seams", K+"; nine-storey panel apartment", resid(9, 57.6, 12.8, 4, lambda b, n: b % 5 in (1, 3), wall=PN(206, 214, 218), balcm=PN(108, 146, 178)))
row("res_p9b", R, "Nine-storey panel slab, ochre end walls", K+"; panel housing series", resid(9, 38.4, 12.8, 2, lambda b, n: b % 4 in (1, 2), wall=PN(222, 206, 172), balcm=PN(196, 128, 72), blind=1))
row("res_p9c", R, "Nine-storey brick block with loggia columns", K+"; brick nine-storey", resid(9, 44.8, 14, 3, lambda b, n: b % 3 == 0, wall=B(188, 118, 92), balcm=PN(232, 228, 218), belt=(1, 8)))
row("res_p12a", R, "Twelve-storey panel block, green balconies", K+"; twelve-storey panel", resid(12, 38.4, 14, 2, lambda b, n: b % 4 in (0, 3), wall=PN(224, 224, 216), balcm=PN(112, 156, 118)))
row("res_p12b", R, "Twelve-storey single-section tower, terracotta", K+"; point tower", resid(12, 25.6, 19.2, 1, lambda b, n: b in (0, 1, n-1), wall=PN(208, 142, 112), balcm=PN(240, 232, 216), blind=0))
def p16(c1, c2):
    def fn(m):
        pat = lambda s, f, b, nb: "d" if s == "N" and f == 0 and b == nb//2 else "b" if f and b in (0, nb-1) and s in "SN" else "w"
        for i, (x0, x1, y, f) in enumerate(((-16, 0, -8, 16), (0, 16, -11, 14))): mass(m, x0, y, x1, y+19.2, 0, f, style(wall=c1 if i else c2, balcm=c2 if i else c1, pat=pat))
    return fn
row("res_p16a", R, "Sixteen-storey stepped tower, white and rust", K+"; sixteen-storey residential tower", p16(PN(234, 230, 222), PN(182, 100, 72)))
row("res_p16b", R, "Sixteen-storey stepped tower, grey and teal", K+"; sixteen-storey residential tower", p16(PN(198, 202, 204), PN(74, 126, 134)))
@asset("res_brut1", R, "Brutalist complex on pilotis", "Soviet brutalist architecture")
def _(m):
    c = Mat("concrete", (206, 198, 184), 5); pat = lambda s, f, b, nb: "x" if s in "EW" else "b" if (f+b) % 2 else "w"
    H = 4.6
    for x in range(-28, 29, 8):
        for y in (-5.4, 5.4): m.quad((x-.9, y-.5, 0), (x+.9, y-.5, 0), (x+1.7, y-.8, H), (x-1.7, y-.8, H), c); m.quad((x+.9, y+.5, 0), (x-.9, y+.5, 0), (x-1.7, y+.8, H), (x+1.7, y+.8, H), c); m.quad((x+.9, y-.5, 0), (x+.9, y+.5, 0), (x+1.7, y+.8, H), (x+1.7, y-.8, H), c); m.quad((x-.9, y+.5, 0), (x-.9, y-.5, 0), (x-1.7, y-.8, H), (x-1.7, y+.8, H), c); m.col(x-1.2, y-.6, 0, x+1.2, y+.6, H)
    m.block(-31, -7.5, H, 31, 7.5, H+.9, c, bottom=True); mass(m, -30, -7, 30, 7, H+.9, 9, style(wall=c, bw=4, fh=3, W=2.4, H=1.6, dep=.45, rev=c, balcm=c, bd=1.5, closed=.12, pat=pat, pipe=0, frame=FRAMED), parm=c)
    for x in (-14, 14): mass(m, x-3, -4, x+3, 4, 0, 2, style(wall=c, bw=3, fh=2.4, gfh=3.0, pat=lambda s, f, b, n: "d" if f == 0 and s == "N" and b == 0 else "x", pipe=0), roof=None)
@asset("res_brut2", R, "Brutalist terraced tower with corner cores", "Soviet brutalist architecture")
def _(m):
    c = Mat("concrete", (188, 184, 176), 5); s = style(wall=c, bw=3.6, fh=3, W=2.0, H=1.7, dep=.5, rev=c, balcm=c, bd=1.4, closed=.1, pipe=0, frame=FRAMED, pat=lambda s, f, b, n: "d" if f == 0 and s == "N" and b == n//2 else "b" if f and b % 2 == f//3 % 2 else "w")
    mass(m, -14.4, -9, 14.4, 9, 0, 14, s)
    for x, y in ((-16.9, -11.4), (14.0, 8.6)): m.block(x, y, 0, x+2.9, y+2.8, 48, c, BITUM, col=True); m.detail and [m.fquad(wall_frame(x+1.0, y, z, "S"), 0, 0, .9, 1.2, .02, G_LIT) for z in range(3, 45, 6)]
def court(shape, wall, trim, floors, roof, title_door="N", **s):
    """Perimeter courtyard block (stalinka): L / U / O plan."""
    def fn(m):
        pat = lambda sd, f, b, nb: "D" if f == 0 and sd == "S" and b % 5 == 2 else "s" if f == 0 and sd == "S" and s.get("shops") else "d" if f == 0 and sd == "N" and b % 5 == 2 else "b" if f in (1, 3) and b % 5 == 2 and sd in "SE" else "w"
        st = style(wall=wall, trim=trim, pat=pat, fh=3.3, gfh=4.2, bw=3.4, W=1.4, H=1.9, sill=.75, balc="bars", balcm=DARK, belt=(1, floors-1), beltm=trim, cornice=(trim, .7), quoin=trim, leaves=2, transom=True, gst=dict(wall=ST(214, 200, 176)), roofm=SEAM_G, **{k: v for k, v in s.items() if k != "shops"})
        W, D = 44.2, 13.6; mass(m, -W/2, -D/2-9, W/2, D/2-9, 0, floors, st, roof=roof, rise=3.6)
        if shape in "LUO": mass(m, W/2-D, D/2-9, W/2, D/2+18.2-9+6, 0, floors-1, st, "ENW", roof=roof, rise=3.6, axis="y")
        if shape in "UO": mass(m, -W/2, D/2-9, -W/2+D, D/2+18.2-9+6, 0, floors-1, st, "ENW", roof=roof, rise=3.6, axis="y")
    return fn
row("res_stal1", R, "Stalinist courtyard block, L plan, yellow stucco", "Saint Petersburg historical architecture; Soviet courtyard apartment blocks", court("L", P(232, 196, 122), WHITE, 5, "hip", shops=1))
row("res_stal2", R, "Stalinist courtyard block, U plan, terracotta", "Saint Petersburg historical architecture; Soviet courtyard apartment blocks", court("U", P(206, 128, 98), P(244, 232, 208), 6, "hip", shops=1))
row("res_stal3", R, "Historic green stucco apartment house", "Saint Petersburg historical architecture", court("L", P(150, 184, 164), WHITE, 4, "gable"))
def tower(LX, LY, floors, gl, sp, crown, fr=FRAMED, podium=None, steps=((1, 1),), fin=.12, brand=None):
    def fn(m):
        pat = lambda s, f, b, n: "c"; z = 0
        if podium: st = style(kind="curtain", wall=podium, spandrel=podium, cglass=G_SHOP, fh=4.5, gfh=5, pat=pat, plinth=.2, pipe=0, frame=fr, roofm=PAVE); z = mass(m, -LX/2-5, -LY/2-4, LX/2+5, LY/2+4, 0, 2, st, lift=False, vents=False)
        done = 0
        for i, (k, share) in enumerate(steps):
            n = round(floors*share)-done; done += n; ox = LX/2*k; oy = LY/2*k
            z = mass(m, -ox, -oy, ox, oy, z, n, style(kind="curtain", wall=sp, spandrel=sp, cglass=gl, fh=3.5, gfh=4.5 if z == 0 else 3.5, pat=pat, plinth=0, pipe=0, frame=fr, fin=fin, hvac=2), lift=i == len(steps)-1)
        if crown == "spire": m.block(-3, -3, z, 3, 3, z+6, sp); m.cyl(WORLD, 0, 0, 1.2, .02, z+6, z+26, 8*max(1, m.detail), METAL)
        if crown == "fins":
            for x in range(int(-LX/2*steps[-1][0])+1, int(LX/2*steps[-1][0]), 3): m.block(x-.1, -LY/2*steps[-1][0], z, x+.1, LY/2*steps[-1][0], z+4.2, fr)
        if crown == "helipad": m.cyl(WORLD, 0, 0, 7, 7, z+3.2, z+3.6, 12*max(1, m.detail), CONC, bottom=True); m.cyl(WORLD, 0, 0, 1.2, 1.2, z, z+3.2, 8, CONC, cap=False)
        if brand: board(m, brand, 0, -LY/2-4 if podium else -LY/2, 5.1 if podium else 4.0, min(LX*.7, 18)); board(m, brand, 0, -LY/2*steps[-1][0], z-2.6, LX*steps[-1][0]*.8)
        canopy(m, -4, -LY/2-(4 if podium else 0), 4, 3.6, fr, 3, True)
    return fn
row("res_glass1", R, "Glass residential tower, 24 floors, stepped crown", "Moscow modern apartment complexes; glass residential towers", tower(25.2, 25.2, 24, Mat("glass", (178, 206, 220), 4, (46, 60, 84)), WHITE, "fins", steps=((1, .7), (.8, 1))), dist=290)
row("res_glass2", R, "Bronze glass residential tower, 20 floors", "Moscow modern apartment complexes", tower(28.8, 21.6, 20, Mat("glass", (214, 186, 150), 4, (70, 56, 44)), P(98, 80, 66), "helipad", podium=ST(208, 196, 178)), dist=290)
def lux(c1, c2, f1, f2, balc="glass", **s):
    """Contemporary complex: two offset volumes in contrasting cladding above retail."""
    def fn(m):
        pat = lambda sd, f, b, n: ("D" if b % 4 == 1 else "s") if f == 0 and sd == "S" else "d" if f == 0 and sd == "N" and b % 5 == 2 else "b" if f and sd in "SN" and b % 3 == 1 else "w"
        k = dict(bw=3.3, fh=3.1, gfh=4.3, W=2.0, H=2.2, sill=.3, dep=.2, balc=balc, balcm=DARK, frame=FRAMED, rev=DARK, pipe=0, bd=1.5, closed=0, pat=pat, gwall=ST(120, 116, 112), **s)
        mass(m, -23.1, -8, 0, 8, 0, f1, style(wall=c1, **k)); mass(m, 0, -10, 19.8, 6, 0, f2, style(wall=c2, **k)); m.detail and canopy(m, -23.1, -8, 0, 4.1, DARK, 1.6)
    return fn
row("res_mod1", R, "Contemporary complex, white and graphite", "Contemporary Russian housing; Moscow modern apartment complexes", lux(P(240, 240, 236), TL(84, 88, 94), 12, 9))
row("res_mod2", R, "Contemporary complex, brick and timber tone", "Contemporary Russian housing; brick apartment buildings", lux(B(158, 88, 68), Mat("planks", (206, 158, 108), 3), 8, 11, "bars"))
row("res_mod3", R, "Contemporary complex, mustard and pearl", "Contemporary Russian housing", lux(TL(224, 176, 74), P(228, 230, 230), 16, 7))
row("res_lux1", R, "Luxury limestone residence with arches of glass", "Luxury apartment complexes", lux(ST(238, 228, 208), ST(206, 190, 164), 7, 6, trim=ST(250, 244, 230)))
row("res_brk1", R, "Brick apartment building with hipped roof", "Brick apartment buildings", resid(6, 36, 14, 2, lambda b, n: b % 4 == 1, kw_roof="hip", bw=3.6, wall=B(196, 104, 78), trim=P(240, 230, 212), balc="bars", balcm=DARK, H=1.7, roofm=RTB, fh=3.1, blind=0))
row("res_brk2", R, "Loft-style brick building, large grid windows", "Brick apartment buildings", resid(7, 33.6, 15, 1, lambda b, n: b in (0, n-1), bw=4.2, wall=B(140, 82, 66), W=2.9, H=2.1, leaves=4, transom=True, frame=FRAMED, rev=B(140, 82, 66), balc="bars", balcm=DARK, fh=3.4, blind=0, belt=(1, 6), beltm=CONC))
def terrace(cols, roofm):
    def fn(m):
        n = len(cols); w = 7
        for i, c in enumerate(cols):
            x = (i-n/2)*w; y = -.6 if i % 2 else 0; st = style(wall=c, bw=3.5, fh=2.9, W=1.6, H=1.6, roofm=roofm, trim=WHITE, pat=lambda s, f, b, k: "D" if s == "S" and f == 0 and b == 0 else "w" if s in "SN" else "x"); mass(m, x, -5.5+y, x+w, 5.5+y, 0, 2, st, "SN" if 0 < i < n-1 else "SNW" if i == 0 else "SNE", roof="gable", axis="y", rise=3.2, ov=.15, chimney=i % 2 == 0)
            canopy(m, x+.3, -5.5+y, x+3.2, 2.9, DARK, 1.2)
            if m.detail: fence(m, x+.2, -9.5, x+w-.2, -9.5, .9, WHITE)
    return fn
row("res_town1", R, "Townhouse terrace, five colours", "Premium gated communities; multi-building residential compounds", terrace([P(226, 206, 170), P(178, 196, 202), P(222, 160, 130), P(238, 236, 228), P(170, 188, 158)], RTB))
row("res_town2", R, "Townhouse terrace, brick and white", "Premium gated communities", terrace([B(182, 98, 76), P(242, 240, 234), B(210, 178, 146), P(242, 240, 234)], RTG))
row("res_dorm", R, "Workers' dormitory, four storeys", K, resid(4, 32, 13, 1, lambda b, n: False, wall=P(202, 192, 170), W=1.3, blind=0, belt=(1,), rk={}))

# ============================================================ HOUSES
HO = "HOUSES"
def izba(LX, LY, wall, trim, roofm, porch=True, broken=False, mez=False):
    """Village log house with carved window surrounds, porch and stove chimney."""
    def fn(m):
        st = style(wall=wall, trim=trim, frame=WHITE, rev=trim, bw=LX/round(LX/2.6), fh=2.8, W=.95, H=1.25, sill=.95, plinth=.7, roofm=roofm, gablem=Mat("planks", wall.col[:3] if wall.tex == "planks" else (214, 176, 130), 2.4), tw=.2, pipe=0, ac=0, trimr=trim, glass=Mat("metal", (40, 40, 42), 2) if broken else None, pat=lambda s, f, b, n: "x" if s == "E" and b != 1 else "w")
        H = mass(m, -LX/2, -LY/2, LX/2, LY/2, 0, 1, st, roof="gable", rise=LX*.36, axis="y", chimney=not broken)
        if m.detail and wall.tex == "logs":
            for x in (-LX/2, LX/2):
                for y in (-LY/2, LY/2):
                    for i in range(9): m.beam((x-.28 if x < 0 else x, y, .85+i*.3), (x if x < 0 else x+.28, y, .85+i*.3), .13, wall, 6*m.detail)
        if mez and m.detail: F = wall_frame(-.55, -LY/2, H+.6, "S"); c_window(m, F, 0, 0, 1.1, 1.3, {**st, "wall": st["gablem"]}, seed(m), 0, .7, .9, .2)
        if porch:
            X = LX/2; m.block(X, -1.2, -.4, X+2.4, 1.6, .7, Mat("planks", (160, 128, 96), 2), col=True); [m.block(X+2.4+.32*i, -.9, -.4, X+2.72+.32*i, .9, .5-.2*i, Mat("planks", (160, 128, 96), 2)) for i in range(3)]
            for y in (-1.1, 1.5): m.block(X+2.2, y-.07, .7, X+2.34, y+.07, 2.9, trim)
            m.quad((X, -1.5, 3.5), (X+2.8, -1.5, 2.8), (X+2.8, 1.9, 2.8), (X, 1.9, 3.5), roofm); m.quad((X+2.8, -1.5, 2.74), (X, -1.5, 3.44), (X, 1.9, 3.44), (X+2.8, 1.9, 2.74), trim); m.box(wall_frame(X, -.5, .7, "E"), 0, 0, 0, .95, 2.0, .06, Mat("planks", (112, 70, 44), 1.4), "bd")
            if m.detail: rail_bars(m, wall_frame(X+2.3, -1.1, .7, "E"), 0, .2, 0, .9, 0, trim); rail_bars(m, wall_frame(X, -1.15, .7, "S"), 0, 2.3, 0, .9, 0, trim)
        if broken and m.detail:
            for i in range(4): F = wall_frame(-LX/2+.6+i*1.9, -LY/2, 1.7, "S"); m.box(F, 0, .3*(i % 2), .02, 1.4, .3*(i % 2)+.18, .06, Mat("planks", (128, 116, 100), 2), "b")
            m.quad((-2, -1, H+1.9), (1.0, -1.4, H+2.6), (1.4, 1.2, H+2.5), (-2.4, 1, H+1.8), Mat("metal", (38, 36, 34), 2))
    return fn
V = "Russian village wooden houses; Russian suburban houses"
row("hou_izba1", HO, "Log izba with blue carved frames", V, izba(7.8, 9, Mat("logs", (206, 190, 168), 2.4), Mat("white", (96, 146, 190), 2), SEAM_Z, mez=True), dist=180)
row("hou_izba2", HO, "Green plank village house", V, izba(8.4, 10, Mat("planks", (118, 158, 112), 2.2), WHITE, SEAM_R, mez=True), dist=180)
row("hou_izba3", HO, "Weathered log house", V, izba(6.6, 8, Mat("logs", (150, 138, 126), 2.4), Mat("white", (208, 200, 184), 2), RTG), dist=180)
row("hou_ruin1", HO, "Abandoned rural house, boarded up", "Abandoned rural homes", izba(7.2, 8.4, Mat("logs", (116, 106, 98), 2.4), Mat("planks", (120, 110, 98), 2), Mat("seam", (126, 84, 62), 4), porch=False, broken=True), dist=180)
def cottage(LX, LY, fl, wall, roofm, roof="gable", trim=WHITE, garage=False, dormer=0, bay=False, **s):
    def fn(m):
        st = style(wall=wall, trim=trim, roofm=roofm, bw=3, fh=2.9, W=1.3, H=1.45, plinth=.45, ac=.03, tw=.12, plm=ST(150, 140, 130), pat=lambda sd, f, b, n: "D" if sd == "S" and f == 0 and b == n//2 else "b" if s.get("balcony") and sd == "S" and f == 1 and b == n//2 else "w" if (b+f) % 3 or sd == "S" else "x", balc="bars", balcm=DARK)
        mass(m, -LX/2, -LY/2, LX/2, LY/2, 0, fl, st, roof=roof, dormer=dormer); canopy(m, -1.8, -LY/2, 1.8, 2.95, roofm, 1.7, True); m.block(-1.8, -LY/2-1.9, -.3, 1.8, -LY/2, .42, CONC, col=True)
        if garage: mass(m, LX/2, -LY/2+1, LX/2+5.2, LY/2-1.5, 0, 1, style(wall=wall, bw=5.2, fh=3.0, plinth=.05, roofm=roofm, pat=lambda sd, f, b, n: "g" if sd == "S" else "x", gateh=2.4), "SEN", roof="gable", axis="y", rise=1.8, chimney=False)
        if bay: mass(m, -LX/2+.6, -LY/2-1.4, -LX/2+3.8, -LY/2, 0, fl, style(wall=wall, trim=trim, bw=3.2, fh=2.9, plinth=.45, pat=lambda sd, f, b, n: "w" if sd == "S" else "x", W=2.2), "SEW", roof="hip", rise=1.2, chimney=False, mat=roofm)
    return fn
U = "Russian suburban houses; brick family houses"
row("hou_brk1", HO, "Brick family house with garage", U, cottage(9, 9, 1, B(196, 112, 84), RTB, garage=True), dist=180)
row("hou_brk2", HO, "Yellow brick house with dormers", U, cottage(12, 9, 1, B(226, 194, 140), RT, dormer=2), dist=180)
row("hou_two1", HO, "Two-storey suburban house, white stucco", U, cottage(9, 10, 2, P(240, 236, 226), RTB, garage=True, bay=True), dist=180)
row("hou_two2", HO, "Two-storey suburban house, green roof", U, cottage(12, 9, 2, P(236, 216, 176), SEAM_G, balcony=True), dist=180)
row("hou_two3", HO, "Two-storey brick house, hipped roof", U, cottage(9, 9, 2, B(170, 92, 70), RTG, "hip", garage=True), dist=180)
row("hou_dach1", HO, "Small dacha, painted planks", "Small countryside cottages", cottage(6, 6, 1, Mat("planks", (232, 206, 128), 2), SEAM_B, dormer=1), dist=180)
row("hou_dach2", HO, "A-frame dacha", "Small countryside cottages", lambda m: (mass(m, -3.4, -4, 3.4, 4, 0, 1, style(wall=Mat("planks", (170, 112, 74), 2), bw=3.4, fh=.6, plinth=.4, pat=lambda *a: "x", roofm=RTG, gablem=Mat("planks", (170, 112, 74), 2), pipe=0), roof="gable", axis="y", rise=6, ov=.6, chimney=False), m.fit(wall_frame(-1.5, -4, 1.0, "S"), 0, 0, 3, 2.3, .03, G_LIT), m.detail and [m.box(wall_frame(-1.5, -4, 1.0, "S"), x, 0, 0, x+.08, 2.3, .07, WHITE, "b") for x in (0, .96, 1.96, 2.92)], m.block(-3, -6.5, -.3, 3, -4, .4, Mat("planks", (160, 128, 96), 2), col=True)), dist=180)
def villa(c1, c2):
    def fn(m):
        s = dict(fh=3.3, bw=4, W=3.0, H=2.5, sill=.2, dep=.3, frame=FRAMED, rev=DARK, pipe=0, balc="glass", bd=1.8, leaves=3, closed=0, plinth=.3)
        mass(m, -9, -5, 7, 5, 0, 1, style(wall=c1, pat=lambda sd, f, b, n: "D" if sd == "S" and b == 1 else "w" if sd in "SN" else "x", roofm=PAVE, **s), lift=False, vents=False, par=.4); mass(m, -5, -6.5, 9, 4, 3.6, 1, style(wall=c2, pat=lambda sd, f, b, n: "b" if sd == "S" and b == 0 else "w" if sd != "W" else "x", **s), lift=False, vents=False, par=.4)
        m.quad((9, -6.5, 3.6), (7, -6.5, 3.6), (7, 4, 3.6), (9, 4, 3.6), WHITE); [m.block(8.6, y-.1, 0, 8.8, y+.1, 3.6, DARK, col=True) for y in (-6.2, 3.6)]; m.quad((-5, -5, 3.6), (9, -5, 3.6), (9, -6.5, 3.6), (-5, -6.5, 3.6), WHITE)
        m.block(-9, -14, -.4, 3, -8, .12, PAVE); m.quad((-8, -13, .14), (2, -13, .14), (2, -9, .14), (-8, -9, .14), Mat("tile", (90, 190, 214), 2.4, (60, 150, 190)))
    return fn
row("hou_vil1", HO, "Modern villa, white over timber, pool", "Modern villas", villa(Mat("planks", (186, 132, 88), 2.4), P(244, 244, 242)), dist=200)
row("hou_vil2", HO, "Modern villa, slate over stone, pool", "Modern villas", villa(ST(206, 194, 172), TL(78, 82, 88)), dist=200)
@asset("hou_mans1", HO, "Luxury mansion with portico and wings", "Luxury mansions")
def _(m):
    st = style(wall=P(240, 224, 190), trim=WHITE, quoin=WHITE, bw=3.5, fh=3.8, W=1.4, H=2.3, sill=.7, transom=True, belt=(1,), roofm=RTG, balc="bars", balcm=DARK, plinth=1.0, cornice=(WHITE, .5), pat=lambda s, f, b, n: "D" if s == "S" and f == 0 and b == n//2 and n == 5 else "w")
    mass(m, -8.75, -7, 8.75, 7, 0, 2, st, roof="hip"); [mass(m, x, -5, x+10.5, 6, 0, 2, st, "SEN" if x > 0 else "SWN", roof="hip", rise=3) for x in (-19.25, 8.75)]; portico(m, -6, 6, -7, 0, 8.4, 3.6, 4, P(250, 248, 242))

# ============================================================ COMMERCIAL
C = "COMMERCIAL"; CK = "Russian commercial architecture; "
def shop(brand, LX, LY, fl, wall, accent, roof="flat", upper="w", form="", bw=4, **s):
    """Street retail building; `form` picks the storefront architecture."""
    def fn(m):
        pat = lambda sd, f, b, n: ("D" if b == n//2 else "s") if f == 0 and sd == "S" else ("s" if sd in "EW" and b == 0 and not s.get("blindside") else "x") if f == 0 else upper if sd == "S" else "x" if (b+f) % 2 else ("w" if upper in "xc" else upper)
        st = style(wall=wall, bw=bw, fh=s.get("fh", 3.4), gfh=s.get("gfh", 4.4), W=s.get("W", 2.0), H=s.get("H", 1.9), sill=.7, plinth=.15, frame=FRAMED, rev=accent, sframe=s.get("sframe", FRAMED), pat=pat, hvac=0 if form == "wing" else s.get("hvac", 1), roofm=s.get("roofm", BITUM), pipe=0, spandrel=accent, **s.get("st", {}))
        H = mass(m, -LX/2, -LY/2, LX/2, LY/2, 0, fl, st, roof=roof, lift=False, par=s.get("par", .9), **s.get("rk", {})); z = s.get("gfh", 4.4); y = -LY/2; w = min(LX*.72, s.get("sw", 14)); sz = z-.75 if fl > 1 else H-(.15 if roof == "flat" else .9)
        if form == "awning":
            n = max(2, round(LX/3))
            for i in range(n): a, b = -LX/2+LX*i/n+.15, -LX/2+LX*(i+1)/n-.15; c = accent if i % 2 else WHITE; m.quad((a, y-1.5, 2.9), (b, y-1.5, 2.9), (b, y-.05, 3.6), (a, y-.05, 3.6), c); m.quad((a, y-1.5, 2.65), (b, y-1.5, 2.65), (b, y-1.5, 2.9), (a, y-1.5, 2.9), c)
        elif form == "portal": m.block(-4, y-1.6, 0, -3.2, y, H+1.6, accent); m.block(3.2, y-1.6, 0, 4, y, H+1.6, accent); m.block(-4, y-1.6, H+1.6, 4, y, H+2.4, accent, bottom=True); y -= 1.3; sz = H-.2; w = min(w, 6.3)
        elif form == "wing": m.quad((-LX/2-1, y-3, H+1.8), (LX/2+1, y-3, H+.6), (LX/2+1, LY/2, H+.3), (-LX/2-1, LY/2, H+1.5), accent); m.quad((LX/2+1, y-3, H+.4), (-LX/2-1, y-3, H+1.6), (-LX/2-1, LY/2, H+1.3), (LX/2+1, LY/2, H+.1), WHITE); m.quad((-LX/2-1, y-3, H+1.6), (LX/2+1, y-3, H+.4), (LX/2+1, y-3, H+.6), (-LX/2-1, y-3, H+1.8), DARK); [m.block(x-.12, y-2.5, 0, x+.12, y-2.26, H+.4, METAL) for x in (-LX/2+.5, LX/2-.5)]; sz = H-1.2
        elif form == "tower": m.block(LX/2-3.4, y-.8, 0, LX/2+.2, y+3, H+5, accent, BITUM); board(m, brand, LX/2-1.6, y-.8, H+3.4, 3.4); y -= 0
        elif form == "band": m.block(-LX/2-.3, y-.5, z-1.0 if fl > 1 else H-.4, LX/2+.3, y, (z-1.0 if fl > 1 else H-.4)+w/8+.7, accent, bottom=True); y -= .5; sz = (z-1.0 if fl > 1 else H-.4)+.35
        elif form == "arch":
            for i in range(3): x = (i-1)*LX/3.4; m.cyl(wall_frame(x, y, 0, "S"), 0, 3.4, 1.9, 1.9, 0, .25, 10*max(1, m.detail), accent)
            sz = H+.1; 
        board(m, brand, 0 if form != "tower" else -1.6, y, sz, w); 
        if m.detail: m.block(LX/2-2.2, LY/2, 0, LX/2-.8, LY/2+1.4, 1.5, GREEN); m.block(-LX/2+1, -LY/2-1.0, -.3, LX/2-1, -LY/2, .13, PAVE)
    return fn
SH = [("com_super", "Supermarket Polar Market", "supermarket", ("POLAR MARKET", 28, 20, 1, CR(206, 218, 228), BLUE, "flat", "x", "band"), dict(gfh=5.4, hvac=3)),
 ("com_hyper", "Hypermarket Nordmart", "hypermarket exterior", ("NORDMART", 60, 36, 1, CR(232, 230, 224), RED, "flat", "x", "portal", 5), dict(gfh=8, hvac=5, blindside=1, sw=20)),
 ("com_groc", "Grocery store", "grocery stores", ("ПРОДУКТЫ", 12, 10, 1, B(206, 150, 112), GREEN, "gable", "x", "awning"), dict(roofm=SEAM_G, rk=dict(rise=2.4))),
 ("com_cloth", "Urban Fashion boutique", "clothing stores", ("URBAN FASHION", 14, 14, 2, TL(52, 52, 56), Mat("metal", (196, 164, 116), 2), "flat", "c", "portal"), {}),
 ("com_elec", "Volt Electronics", "electronics shops", ("VOLT ELECTRONICS", 22, 16, 2, TL(60, 62, 66), YEL, "flat", "c", "tower"), dict(hvac=2)),
 ("com_furn", "Furniture house", "furniture stores", ("МЕБЕЛЬ УЮТ", 26, 18, 2, B(182, 126, 92), Mat("planks", (150, 98, 62), 2), "flat", "w", "band"), dict(W=3, H=2.1)),
 ("com_rest", "Canteen No.7, retro", "restaurants", ("СТОЛОВАЯ №7", 16, 12, 1, P(238, 224, 190), P(170, 58, 44), "hip", "x", "arch"), dict(gfh=4.8, roofm=SEAM_R)),
 ("com_caf", "Coffee kiosk-cafe", "coffee shops", ("КОФЕ ТОЧКА", 8, 7, 1, Mat("planks", (112, 76, 54), 2), Mat("metal", (230, 178, 110), 2), "flat", "x", "wing"), dict(gfh=3.6, hvac=1)),
 ("com_bake", "Bakery Kolos", "bakeries", ("ПЕКАРНЯ КОЛОС", 12, 9, 2, P(240, 212, 160), P(148, 86, 48), "gable", "w", "awning"), dict(roofm=RT, st=dict(trim=WHITE))),
 ("com_fast", "Burger Dvor with drive-through", "fast-food restaurants", ("БУРГЕР ДВОР", 16, 11, 1, TL(236, 230, 216), RED, "flat", "x", "tower"), dict(gfh=4.6, hvac=2)),
 ("com_pharm", "Pharmacy Zdrav", "pharmacies", ("АПТЕКА ЗДРАВ", 10, 9, 2, P(242, 244, 240), GREEN, "flat", "w", "band"), {}),
 ("com_conv", "Corner convenience store", "convenience stores", ("ПРОДУКТЫ", 9, 8, 1, PN(216, 210, 196), ORANGE, "flat", "x", "band"), dict(gfh=3.7)),
 ("com_parts", "Tyres and wheels shop", "vehicle parts stores", ("ШИНЫ И ДИСКИ", 20, 12, 1, CR(70, 74, 80), YEL, "flat", "x", "band"), dict(gfh=5)),
 ("com_moto", "Motorcycle dealership", "motorcycle dealerships", ("МОТО СТАН", 18, 14, 2, B(96, 90, 88), ORANGE, "flat", "c", "portal"), {}),
 ("com_autoa", "Volvya Motors showroom", "Russian car dealership architecture", ("VOLVYA MOTORS", 36, 22, 2, TL(40, 42, 46), Mat("metal", (214, 170, 72), 2), "flat", "c", "wing"), dict(gfh=5.5, hvac=3)),
 ("com_autob", "Northline Auto showroom", "Russian car dealership architecture", ("NORTHLINE AUTO", 32, 20, 1, CR(224, 230, 236), BLUE, "barrel", "x", "portal"), dict(gfh=6, st=dict(roofm=None) if 0 else {}, roofm=SEAM_B, rk=dict(rise=3.2))),
 ("com_bank", "Volvya Bank branch", "banks", ("VOLVYA BANK", 20, 15, 3, ST(222, 214, 198), Mat("metal", (52, 122, 90), 2), "flat", "w", "portal"), dict(H=2.1, st=dict(trim=ST(240, 234, 220)))),
 ("com_courier", "Polar Express parcel office", "convenience stores", ("POLAR EXPRESS", 12, 10, 1, CR(236, 232, 226), ORANGE, "flat", "x", "wing"), dict(gfh=4))]
for n, t, k, a, kw in SH: row(n, C, t, CK+k, shop(*a, **kw))
@asset("com_mall", C, "Shopping mall Severny, atrium and drum entrance", "Russian shopping mall exterior", dist=290)
def _(m):
    pat = lambda s, f, b, n: "c" if s == "S" and f else ("D" if b % 5 == 2 else "s") if f == 0 and s in "SE" else "x"
    st = style(wall=TL(214, 218, 222), kind="curtain", spandrel=BLUE, bw=5, fh=5, gfh=6, pat=pat, plinth=.15, pipe=0, hvac=8, frame=FRAMED); H = mass(m, -45, -24, 45, 28, 0, 3, st, lift=False)
    k = 14*max(1, m.detail); m.cyl(WORLD, 0, -24, 11, 11, 0, H+4, k, Mat("glass", (190, 214, 226), 8, (190, 200, 210))); m.cyl(WORLD, 0, -24, 12, 12, H+4, H+5, k, DARK, bottom=True); m.cyl(WORLD, 0, -24, 11.6, 11.6, 5, 6, k, BLUE, bottom=True); m.col(-8, -34, 0, 8, -24, H+4)
    if m.detail: [m.beam((11.05*math.cos(a), -24+11.05*math.sin(a), 0), (11.05*math.cos(a), -24+11.05*math.sin(a), H+4), .09, FRAMED) for a in [math.pi+math.pi*i/14 for i in range(15)]]; [m.block(x-.6, -26, 7, x+.6, -24, H+2, c, bottom=True) for x, c in ((-40, ORANGE), (-34, YEL), (34, RED), (40, GREEN))]
    board(m, "ТЦ СЕВЕРНЫЙ", 0, -36.1, H+.4, 20); board(m, "NORDMART", -27, -24, 6.2, 12); board(m, "КИНО АВРОРА", 27, -24, 6.2, 12); board(m, "VOLT ELECTRONICS", 45, 0, 6.2, 12, "E")
@asset("com_cinema", C, "Cinema Aurora, late-Soviet modernist", CK+"cinemas; Soviet brutalist architecture")
def _(m):
    st = style(wall=TL(214, 204, 188), kind="curtain", spandrel=CONC, bw=4, fh=5, gfh=5, pat=lambda s, f, b, n: "c" if s == "S" else "x", plinth=.6, pipe=0, hvac=3, fin=.7, frame=CONC); H = mass(m, -18, -11, 18, 13, 0, 2, st, lift=False, par=1.6); m.block(-19.5, -14.5, H-.6, 19.5, -11, H+1.6, CONC, bottom=True); board(m, "КИНО АВРОРА", 0, -14.5, H-.45, 15); [m.block(x-.35, -14.2, 0, x+.35, -13.5, H-.6, CONC, col=True) for x in range(-18, 19, 6)]
    m.block(-19.5, -15.5, -.4, 19.5, -11, .55, ST(180, 176, 170), col=True); m.detail and [(m.block(x-1.5, -11.75, 1.2, x+1.5, -11.7, 4.0, DARK, bottom=True), m.fit(wall_frame(x-1.4, -11.78, 1.3, "S"), 0, 0, 2.8, 2.6, 0, STREETN, atlas(6+i % 4))) for i, x in enumerate((-15, -9, 9, 15))]
@asset("com_hotel", C, "Northstar Hotel, 12 floors with sail wall", CK+"hotels", dist=290)
def _(m):
    p = lambda s, f, b, n: ("D" if b == n//2 else "s") if f == 0 and s == "S" else "x" if s in "EW" else "w"; mass(m, -20, -7, 20, 8, 0, 12, style(wall=P(236, 226, 208), bw=4, fh=3.2, gfh=5, W=2.6, H=2.0, pat=p, pipe=0, frame=FRAMED, belt=(1, 11), beltm=DARK, ac=0)); m.block(-3.2, -8.4, 0, 3.2, -7, 45, Mat("tile", (66, 52, 92), 2.4), col=True)
    st, r = sign("NORTHSTAR HOTEL"); F = wall_frame(-1.4, -8.45, 12, "S"); m.quad(F.p(2.8, 0), F.p(2.8, 22.4), F.p(0, 22.4), F.p(0, 0), Mat(st, (255, 255, 255), 1, (255, 255, 255)), [(r[0], r[3]), (r[2], r[3]), (r[2], r[1]), (r[0], r[1])]); canopy(m, -7, -8.4, 7, 4.2, DARK, 5, True); board(m, "NORTHSTAR HOTEL", 0, -13.4, 4.4, 9)
row("com_plaza", C, "Volvya Business Plaza, 30 floors", "Russian business centres; office towers", tower(32.4, 28.8, 30, Mat("glass", (160, 190, 210), 4, (40, 54, 80)), P(90, 100, 110), "spire", podium=ST(120, 124, 128), steps=((1, .5), (.84, .8), (.62, 1)), brand="VOLVYA BUSINESS PLAZA"), dist=299)
row("com_offc1", C, "Office tower, 16 floors, green glass", "Russian business centres; office towers", tower(27, 21.6, 16, Mat("glass", (160, 206, 180), 4, (44, 70, 60)), WHITE, "fins", brand="VOLVYA BANK"), dist=290)
row("com_offc2", C, "Business centre, nine floors, ribbon windows", "Russian business centres", lambda m: (mass(m, -18, -8, 18, 8, 0, 9, style(wall=TL(200, 204, 208), bw=6, fh=3.5, gfh=4.5, W=5.6, H=1.9, sill=.8, leaves=5, frame=FRAMED, rev=DARK, hvac=3, pipe=0, ac=0, pat=lambda s, f, b, n: ("D" if b == n//2 else "s") if f == 0 and s == "S" else "w")), board(m, "МОИ УСЛУГИ", 0, -8, 3.7, 8)), dist=290)
@asset("com_market", C, "Covered local market hall and stalls", CK+"local markets; shopping arcades")
def _(m):
    mass(m, -16, -10, 16, 12, 0, 1, style(wall=B(200, 132, 98), bw=4, fh=6, W=2.6, H=3.2, sill=1.2, leaves=3, transom=True, plinth=.3, roofm=SEAM_G, pat=lambda s, f, b, n: "D" if s == "S" and b in (3, 4) else "w"), roof="barrel", rise=6); board(m, "РЫНОК", 0, -10.3, 6.4, 10)
    for i in range(6): x = -15+i*6; c = (RED, YEL, GREEN, BLUE, ORANGE, RED)[i]; m.block(x-2, -16.5, 0, x+2, -15, .95, Mat("planks", (170, 130, 90), 2), col=True); [m.block(x+a-.04, y-.04, 0, x+a+.04, y+.04, 2.5, METAL) for a in (-2, 2) for y in (-17, -14)]; m.quad((x-2.3, -17.3, 2.3), (x+2.3, -17.3, 2.3), (x+2.3, -13.7, 2.9), (x-2.3, -13.7, 2.9), c); m.quad((x+2.3, -17.3, 2.28), (x-2.3, -17.3, 2.28), (x-2.3, -13.7, 2.88), (x+2.3, -13.7, 2.88), c)
@asset("com_repair", C, "Vehicle repair centre", CK+"repair centres; vehicle repair workshops")
def _(m): H = mass(m, -14, -7, 14, 7, 0, 1, style(wall=CR(208, 212, 216), bw=5.6, fh=6, plinth=.1, hvac=1, pat=lambda s, f, b, n: "g" if s == "S" and b else "s" if s == "S" else "x"), lift=False); m.block(-14.2, -7.3, H-1.2, 14.2, -7, H+.5, BLUE, bottom=True); board(m, "ШИНЫ И ДИСКИ", 0, -7.3, H-.95, 10)

# ============================================================ PUBLIC
G = "GOVERNMENT AND PUBLIC"; GK = "Russian municipal government buildings; "
def civic(brand, LX, LY, fl, wall, trim, front="portico", roof="hip", roofm=SEAM_G, wings=0, col=None, **s):
    """Institution: main block, optional wings, chosen entrance architecture."""
    def fn(m):
        st = style(wall=wall, trim=trim, bw=s.get("bw", 3.6), fh=s.get("fh", 3.6), gfh=s.get("gfh"), W=s.get("W", 1.6), H=s.get("H", 2.0), sill=.8, plinth=1.0 if front == "portico" else .4, belt=(1,), beltm=trim or WHITE, roofm=roofm if roof != "flat" else BITUM, transom=True, ac=.05, hvac=s.get("hvac"), pat=s.get("pat") or (lambda sd, f, b, n: "D" if sd == "S" and f == 0 and b == n//2 else "w"), **({"cornice": (trim, .6)} if trim and roof == "flat" and s.get("corn", 1) else {}), **s.get("st", {}))
        H = mass(m, -LX/2, -LY/2, LX/2, LY/2, 0, fl, st, roof=roof, **s.get("rk", {}))
        for sx in ((-1, 1) if wings else ()): x = sx*(LX/2+wings/2); mass(m, x-wings/2, -LY/2-4, x+wings/2, LY/2+2, 0, max(1, fl-1), st, "SENW", roof=roof, rise=2.6, **s.get("rk", {}))
        y = -LY/2
        if front == "portico": portico(m, -8, 8, y, 0, H-.6 if fl < 4 else 11.4, 4.5, 6, col or P(248, 244, 234), base=1.0); board(m, brand, 0, y-4.6, (H-.6 if fl < 4 else 11.4)+.02, 7.6)
        elif front == "canopy": canopy(m, -6, y, 6, 3.7, col or DARK, 4, True); board(m, brand, 0, y-3.75, 4.0, 9)
        elif front == "slab": m.block(-LX/2+1, y-1.2, H-1.6, LX/2-1, y, H+.4, col or CONC, bottom=True); [m.block(x-.2, y-1.2, 0, x+.2, y, H-1.6, col or CONC) for x in [-LX/2+1.2+i*(LX-2.4)/6 for i in range(7)]]; board(m, brand, 0, y-1.2, H-1.45, 11)
        elif front == "plate": board(m, brand, 0, y, (s.get("gfh") or 3.6)+.0, 9); canopy(m, -3, y, 3, 3.0, col or DARK, 2)
        if s.get("flag") and m.detail: m.beam((0, 0, H), (0, 0, H+9), .06, METAL, 6); [m.quad((.06, 0, H+8.9-i*.55), (.06, 0, H+8.35-i*.55), (2.6, 0, H+8.35-i*.55), (2.6, 0, H+8.9-i*.55), c) or m.quad((2.6, 0.01, H+8.9-i*.55), (2.6, .01, H+8.35-i*.55), (.06, .01, H+8.35-i*.55), (.06, .01, H+8.9-i*.55), c) for i, c in enumerate((WHITE, Mat("metal", (40, 120, 96), 2), WHITE))]
        if s.get("extra"): s["extra"](m, H, y)
    return fn
def clock(m, H, y):
    m.block(-3, -3, H, 3, 3, H+12, P(238, 226, 200), SEAM_G); m.cyl(WORLD, 0, 0, 3.2, .05, H+12, H+21, 8, SEAM_G); [m.fit(wall_frame(*p, H+8, f), 0, 0, 3.4, 3.4, .06, STREETN, atlas(5)) for f, p in (("S", (-1.7, -3)), ("N", (1.7, 3)), ("E", (3, -1.7)), ("W", (-3, 1.7)))]
def garage_row(m, H, y): mass(m, 14.5, y, 32.5, -y, 0, 1, style(wall=B(188, 70, 58), bw=6, fh=5.6, plinth=.05, gatem=RED, gwall=B(188, 70, 58), pat=lambda s, f, b, n: "g" if s == "S" else "x"), "SEN", lift=False); m.block(-14.5, y+1, 0, -10.5, y+5, 20, B(188, 70, 58), SEAM_R, col=True); m.detail and [m.box(wall_frame(-13.4, y+1, 16, "S"), 0, 0, 0, 1.8, 2.4, .05, DARK, "b")]
GV = [("gov_city", "City administration headquarters", "city administration", ("АДМИНИСТРАЦИЯ", 46.8, 18, 5, P(236, 214, 164), WHITE), dict(wings=14.4, flag=1, extra=clock)),
 ("gov_region", "Regional government building", "regional government", ("АДМИНИСТРАЦИЯ", 54, 18, 9, ST(224, 214, 196), ST(240, 234, 222), "slab", "flat"), dict(flag=1, col=ST(206, 196, 178), fh=3.5, hvac=3, gfh=5)),
 ("gov_polhq", "Police headquarters", "Russian police department architecture", ("ПОЛИЦИЯ", 43.2, 16, 6, P(214, 220, 226), WHITE, "canopy", "flat"), dict(wings=10.8, flag=1, col=BLUE, hvac=2)),
 ("gov_polst", "District police station", "Russian police department architecture", ("ПОЛИЦИЯ", 21.6, 12, 2, B(212, 186, 158), P(60, 92, 150), "canopy", "flat"), dict(col=BLUE, corn=0)),
 ("gov_court", "Court of justice", "court buildings", ("СУД", 32.4, 18, 3, ST(228, 220, 202), WHITE), dict(roofm=SEAM_Z, flag=1, st=dict(quoin=ST(246, 240, 226)))),
 ("gov_fire", "Fire station with drill tower", "fire stations", ("ПОЖАРНАЯ ЧАСТЬ", 21, 14, 2, B(200, 86, 70), WHITE, "plate", "flat"), dict(extra=garage_row, bw=3.5, col=RED)),
 ("gov_hosp", "City hospital, seven floors", "Russian urban hospital architecture", ("БОЛЬНИЦА", 57.6, 16, 7, PN(238, 240, 238), None, "canopy", "flat"), dict(wings=14.4, bw=3.6, fh=3.4, W=2.3, hvac=4, col=RED, rk=dict(), st=dict(parm=TL(96, 170, 150)))),
 ("gov_clinic", "Nova Medical clinic", "medical clinics", ("NOVA MEDICAL", 25.2, 14, 3, P(244, 246, 244), TL(40, 158, 112), "canopy", "flat"), dict(W=2.4, col=GREEN, hvac=1)),
 ("gov_ambul", "Ambulance station", "ambulance stations", ("СКОРАЯ ПОМОЩЬ", 28, 12, 1, P(240, 240, 236), RED, "plate", "flat"), dict(bw=5.6, gfh=4.6, W=2.4, col=RED, pat=lambda s, f, b, n: ("D" if b == 0 else "g") if s == "S" else "w")),
 ("gov_school", "School No.12", "schools", ("ШКОЛА №12", 50.4, 14, 3, B(228, 200, 158), WHITE, "canopy", "flat"), dict(wings=14.4, W=2.6, H=2.0, col=BLUE)),
 ("gov_univ", "University main building", "Russian university campuses", ("УНИВЕРСИТЕТ", 54, 20, 4, P(224, 178, 120), WHITE), dict(wings=18, H=2.2, extra=clock, roofm=SEAM_R)),
 ("gov_libr", "Public library", "libraries", ("БИБЛИОТЕКА", 28.8, 16, 3, ST(200, 184, 160), CONC, "slab", "flat"), dict(W=1.2, H=2.6, fh=4)),
 ("gov_museum", "Museum of the Volvya region", "museums", ("МУЗЕЙ", 36, 18, 2, P(202, 92, 78), WHITE), dict(fh=5, H=2.9, roofm=SEAM_Z, st=dict(quoin=WHITE))),
 ("gov_dk", "House of culture", "community centres", ("ДОМ КУЛЬТУРЫ", 32.4, 24, 2, P(228, 210, 180), P(250, 246, 236)), dict(fh=5.4, H=3, W=1.8, roofm=SEAM_R)),
 ("gov_drive", "Driving school", "driving schools", ("АВТОШКОЛА", 18, 11, 2, PN(210, 220, 230), None, "canopy", "flat"), dict(col=BLUE)),
 ("gov_serv", "Public service centre", "public service centres; passport offices", ("МОИ УСЛУГИ", 28.8, 16, 2, TL(226, 220, 212), None, "slab", "flat"), dict(col=ORANGE, bw=4.8, W=4, H=2.4, hvac=2)),
 ("gov_milhq", "Military administration", "military administration buildings", ("ВОЕННАЯ ЧАСТЬ", 36, 14, 3, P(166, 174, 134), P(232, 228, 206), "canopy"), dict(flag=1, col=GREEN)),
 ("gov_barrk", "Military barracks", "military barracks", ("ВОЕННАЯ ЧАСТЬ", 46.8, 13, 2, B(190, 160, 128), P(120, 134, 92), "plate", "gable"), dict(rk=dict(rise=3), roofm=SEAM_G)),
 ("gov_emerc", "Emergency service centre", "emergency service centres", ("ПОЖАРНАЯ ЧАСТЬ", 30, 14, 3, PN(222, 226, 230), P(214, 104, 36), "slab", "flat"), dict(col=ORANGE, bw=5, gfh=5.4, corn=0, pat=lambda s, f, b, n: "g" if s == "S" and f == 0 else "w"))]
for n, t, k, a, kw in GV: row(n, G, t, GK+k, civic(*a, **kw), dist=260)
@asset("gov_prison", G, "Prison compound with wall and towers", GK+"prisons", dist=290)
def _(m):
    c = Mat("concrete", (190, 186, 178), 4); s = style(wall=B(176, 120, 100), bw=3, fh=3.2, W=.9, H=.9, sill=1.5, glass=Mat("metal", (52, 56, 60), 1), ac=0, pat=lambda sd, f, b, n: "d" if sd == "N" and f == 0 and b == n//2 else "w"); mass(m, -28, -14, 28, -2, 0, 4, s); mass(m, -8, -2, 8, 22, 0, 3, s, "ENW")
    for b in ((-42, -32, 42, -31.5), (-42, 31.5, 42, 32), (-42, -31.5, -41.5, 31.5), (41.5, -31.5, 42, 31.5)): m.block(b[0], b[1], 0, b[2], b[3], 5, c, col=True)
    for x in (-41, 41):
        for y in (-31, 31): m.block(x-1.2, y-1.2, 0, x+1.2, y+1.2, 7, c, col=True); m.block(x-1.8, y-1.8, 7, x+1.8, y+1.8, 7.3, DARK, bottom=True); m.block(x-1.5, y-1.5, 7.3, x+1.5, y+1.5, 9.4, G_COLD); m.block(x-2, y-2, 9.4, x+2, y+2, 9.7, SEAM_G, bottom=True)
    if m.detail: [m.beam((-42, y, 5+q), (42, y, 5+q), .02, METAL) for y in (-31.75, 31.75) for q in (.25, .5)]; m.box(wall_frame(-3, -32, 0, "S"), 0, 0, 0, 6, 4.2, .1, GREEN, "bd")

# ============================================================ INDUSTRIAL
I = "INDUSTRIAL"; IK = "Russian industrial factories; Russian industrial warehouses; "
def indust(brand, LX, LY, H, wall, roof="flat", gates=(1,), win="w", extra=None, **s):
    def fn(m):
        st = style(kind="ind", wall=wall, bw=s.get("bw", 6), fh=H, W=s.get("W", 3.6), H=min(H*.4, 2.8), sill=H*.42, leaves=4, transom=True, frame=FRAMED, plinth=.3, plm=B(160, 96, 76), roofm=s.get("roofm", SEAM_Z if roof != "flat" else BITUM), hvac=s.get("hvac"), pat=lambda sd, f, b, n: "g" if sd == "S" and b in gates else win if sd != "W" or b % 2 else "x", ac=0)
        Z = mass(m, -LX/2, -LY/2, LX/2, LY/2, 0, 1, st, roof=roof, lift=False, chimney=False, **s.get("rk", {})); board(m, brand, s.get("sx", 0), -LY/2, Z-(1.9 if roof == "flat" else 1.9), min(12, LX*.5))
        if m.detail: [m.box(wall_frame(-LX/2, -LY/2, 0, "S"), x-.12, 0, 0, x+.12, Z, .14, DARK, "bd") for x in [i*LX/round(LX/6) for i in range(round(LX/6)+1)]]
        if extra: extra(m, LX, LY, Z)
    return fn
def stack(m, x, y, H, r=1.6):
    k = 10 if m.detail < 2 else 24; m.cyl(WORLD, x, y, r, r*.62, 0, H, k, B(186, 104, 80)); [m.cyl(WORLD, x, y, r*(1-.38*q)*1.03, r*(1-.38*(q+.06))*1.03, H*q, H*(q+.06), k, c, cap=False) for q, c in ((.70, WHITE), (.76, RED), (.82, WHITE), (.88, RED), (.94, WHITE))]; m.col(x-r, y-r, 0, x+r, y+r, H)
def pipes(m, a, b, z, n=3):
    for i in range(n): m.beam((a[0], a[1]+i*.6, z), (b[0], b[1]+i*.6, z), .2, (METAL, YEL, RUST)[i % 3], 6*max(1, m.detail))
    [m.block(x-.15, a[1]-.3, 0, x+.15, a[1]+n*.6-.3, z-.2, DARK) for x in range(int(min(a[0], b[0])), int(max(a[0], b[0])), 6)]
def x_heavy(m, LX, LY, Z): stack(m, LX/2+4, 6, 48, 2.2); stack(m, LX/2+4, -4, 40, 1.8); pipes(m, (-LX/2, LY/2+1), (LX/2+4, LY/2+1), 5.5); mass(m, -LX/2-12, -LY/2, -LX/2, 0, 0, 4, style(wall=B(196, 130, 100), bw=3, belt=(1,), pat=lambda s, f, b, n: "D" if s == "S" and f == 0 and b == 1 else "w"), "SNW")
def x_dock(m, LX, LY, Z):
    m.block(-LX/2+2, -LY/2-3, -.4, LX/2-2, -LY/2, 1.1, CONC, col=True); canopy(m, -LX/2+2, -LY/2, LX/2-2, 4.9, SEAM_Z, 3.6)
    for x in range(int(-LX/2)+4, int(LX/2)-3, 3): m.detail and m.block(x-.2, -LY/2-3.15, .3, x+.2, -LY/2-3, .9, DARK, bottom=True)
def x_silo(m, LX, LY, Z):
    for i in range(4): x = LX/2+3; y = -LY/2+3+i*5.4; m.cyl(WORLD, x, y, 2.4, 2.4, 0, 14, 12*max(1, m.detail), METAL); m.cyl(WORLD, x, y, 2.5, .3, 14, 16, 12*max(1, m.detail), SEAM_Z); m.col(x-2, y-2, 0, x+2, y+2, 14)
    m.beam((LX/2+3, -LY/2+2, 16.3), (LX/2+3, LY/2+2, 16.3), .4, YEL)
def x_paint(m, LX, LY, Z): mass(m, -9, -LY/2-7, 9, -LY/2, 0, 3, style(kind="curtain", wall=TL(70, 76, 84), bw=3, fh=3.5, plinth=.1, pat=lambda *a: "c", spandrel=TL(70, 76, 84), pipe=0), "SEW"); board(m, "VOLVYA MOTORS", 0, -LY/2-7, 9.2, 12)
IN = [("ind_heavy", "Heavy manufacturing plant Volmash", "heavy manufacturing", ("ЗАВОД ВОЛМАШ", 60, 36, 11, B(178, 112, 88), "saw", (2, 7)), dict(extra=x_heavy, rk=dict(n=6, rise=3.2), sx=0)),
 ("ind_auto", "Automobile assembly plant", "automobile factories", ("VOLVYA MOTORS", 78, 40, 10, CR(226, 230, 234), "flat", (1, 11)), dict(hvac=8, extra=x_paint, sx=-24)),
 ("ind_food", "Bread factory with silos", "food-processing factories", ("ХЛЕБОЗАВОД", 42, 22, 8, TL(236, 224, 196), "flat", (1, 5)), dict(extra=x_silo, hvac=3)),
 ("ind_steel", "Steel workshop", "steel workshops", ("ЗАВОД ВОЛМАШ", 36, 18, 9, CR(150, 116, 98), "gable", (1, 4)), dict(roofm=Mat("seam", (150, 108, 88), 4), rk=dict(rise=4))),
 ("ind_wareh", "Large warehouse 24", "Russian industrial warehouses", ("СКЛАД 24", 48, 24, 8, CR(208, 214, 220), "gable", (1, 3, 5)), dict(extra=x_dock, rk=dict(rise=3), win="x")),
 ("ind_distr", "Distribution centre", "distribution centres", ("POLAR EXPRESS", 72, 36, 9, CR(238, 238, 236), "flat", (1, 2, 4, 5, 7, 8, 10)), dict(extra=x_dock, hvac=6, win="x")),
 ("ind_frght", "Freight terminal", "freight terminals; railway freight depots", ("ТЕРМИНАЛ КАРГО", 54, 20, 8, B(200, 170, 140), "barrel", (1, 3, 5, 7)), dict(rk=dict(rise=5), extra=x_dock)),
 ("ind_garag", "Industrial garage block", "industrial garages", ("ТЕХОСМОТР", 36, 14, 6, PN(200, 196, 186, t=6), "flat", (0, 1, 2, 3, 4, 5)), dict(win="x")),
 ("ind_maint", "Maintenance depot", "maintenance facilities", ("СКЛАД 24", 30, 16, 7, CR(118, 142, 126), "gable", (1, 3)), dict(rk=dict(rise=3), roofm=SEAM_G))]
for n, t, k, a, kw in IN: row(n, I, t, IK+k, indust(*a, **kw), dist=280)
@asset("ind_subst", I, "Power substation", IK+"power substations")
def _(m):
    m.block(-15, -10, -.3, 15, 10, .06, Mat("gravel", (255, 255, 255), 4)); mass(m, -14, 4, -4, 9, 0, 1, style(wall=B(206, 196, 180), bw=3.3, fh=3.6, W=.9, H=.9, sill=1.8), lift=False)
    for x in (-8, 0, 8):
        m.block(x-1.8, -5, .1, x+1.8, -2, 2.8, Mat("metal", (132, 146, 140), 2), col=True)
        for i in range(-3, 4): m.block(x+i*.5-.05, -5.7, .5, x+i*.5+.05, -5, 2.5, METAL)
        for i in (-1, 0, 1): [m.cyl(WORLD, x+i, -3.5, .1+.08*(q % 2), .1+.08*(q % 2), 2.8+q*.16, 2.96+q*.16, 8, Mat("tile", (128, 72, 52), 1)) for q in range(7)]
    for x in (-13, 13): m.beam((x, 0, 0), (x, 0, 9), .18, METAL); 
    m.beam((-13, 0, 8.6), (13, 0, 8.6), .16, METAL); [m.beam((x, 0, 8.6), (x, -3.5, 3.9), .02, DARK) for x in (-8, 0, 8)]
    for a, b in (((-15, -10), (15, -10)), ((15, -10), (15, 10)), ((-15, 10), (15, 10)), ((-15, -10), (-15, 10))): fence(m, *a, *b, 2.2, METAL)
@asset("ind_cont", I, "Container stack, mixed colours", IK+"container yards; cargo facilities", dist=180)
def _(m):
    r = seed(m)
    for i in range(3):
        for z in range(r.choice((1, 2, 3))):
            for j in range(2):
                c = CR(*r.choice(((176, 62, 48), (44, 96, 140), (70, 122, 84), (212, 150, 52), (150, 154, 158)))); x, y, h = (j-.5)*12.8-6.1, (i-1)*2.9-1.22, z*2.6; m.block(x, y, h, x+12.2, y+2.44, h+2.59, c, col=True)
                if m.detail: F = wall_frame(x+12.2, y, h, "E"); [m.box(F, u, .1, 0, u+.05, 2.5, .06, METAL, "b") for u in (.4, .9, 1.5, 2.0)]
@asset("ind_crane", I, "Gantry container crane", IK+"cargo facilities")
def _(m):
    for x in (-14, 14):
        for y in (-4, 4): m.beam((x, y, 0), (x, y*.5, 14), .45, YEL); m.col(x-.6, y-.6, 0, x+.6, y+.6, 6)
        m.beam((x, -4, 1), (x, 4, 1), .4, YEL); m.beam((x, -2.9, 7), (x, 2.9, 7), .25, YEL)
    for y in (-2, 2): m.beam((-22, y, 14.4), (22, y, 14.4), .6, YEL)
    m.block(2, -2.8, 14.9, 6, 2.8, 16.8, RED); m.block(3, -1, 11.6, 5, 1, 13.6, G_COLD); m.block(1, -1.2, 6.0, 7, 1.2, 6.4, DARK, bottom=True); [m.beam((x, y, 6.4), (x, y, 14), .04, DARK) for x in (1.5, 6.5) for y in (-1, 1)]
@asset("ind_guard", I, "Security booth with barrier", IK+"security booths", dist=150)
def _(m): mass(m, -1.5, -1.5, 1.5, 1.5, 0, 1, style(wall=PN(224, 226, 222), bw=3, fh=2.8, W=2.2, H=1.3, plinth=.1, pipe=0), lift=False, vents=False, par=.25); m.block(2.4, -.2, 0, 2.8, .2, 1.1, RED, col=True); [m.block(2.8+i*.8, -.05, .95, 3.6+i*.8, .05, 1.07, WHITE if i % 2 else RED, bottom=True) for i in range(8)]

# ============================================================ TRANSPORT
T_ = "TRANSPORT"; TK = "Russian public transportation terminals; "
@asset("tra_air", T_, "Volvya international airport terminal", TK+"international airport terminal", dist=299)
def _(m):
    st = style(kind="curtain", wall=TL(222, 226, 230), spandrel=WHITE, bw=6, fh=6, gfh=7, plinth=.15, pat=lambda s, f, b, n: ("D" if b % 4 == 2 else "s") if f == 0 and s == "S" else "c" if f else "s" if s == "N" else "x", pipe=0, frame=FRAMED); H = mass(m, -66, -16, 66, 18, 0, 2, st, roof=None)
    n = 11
    for i in range(n):   # folded wave roof
        a, b, c = -70+i*140/n, -70+(i+.5)*140/n, -70+(i+1)*140/n; h, t = H+.4, H+5.2
        m.quad((a, -26, h), (b, -26, t), (b, 21, t-1.5), (a, 21, h-.2), SEAM_Z); m.quad((b, -26, t), (c, -26, h), (c, 21, h-.2), (b, 21, t-1.5), SEAM_Z); m.quad((b, -26, t-.3), (a, -26, h-.3), (a, 21, h-.5), (b, 21, t-1.8), WHITE); m.quad((c, -26, h-.3), (b, -26, t-.3), (b, 21, t-1.8), (c, 21, h-.5), WHITE); m.tri((a, -16, H), (c, -16, H), (b, -16, t-.6), G_DAY); m.tri((c, 18, H), (a, 18, H), (b, 18, t-1.7), G_DAY)
        if i: m.beam((a, -24, 0), (a, -24, h), .35, WHITE, 8*max(1, m.detail)); m.col(a-.35, -24.35, 0, a+.35, -23.65, h)
    board(m, "АЭРОПОРТ ВОЛВЯ", 0, -26, H+1.2, 24)
    for x in (-40, 0, 40): m.block(x-1.8, 18, 4.6, x+1.8, 34, 7.6, CR(214, 220, 226), bottom=True); m.cyl(WORLD, x, 34, 2.4, 2.4, 4.4, 7.8, 12, WHITE, bottom=True); m.cyl(WORLD, x, 32, .5, .5, 0, 4.4, 8, METAL, cap=False)
@asset("tra_tower", T_, "Airport control tower", TK+"airport control towers", dist=299)
def _(m):
    k = 12*max(1, m.detail); m.cyl(WORLD, 0, 0, 3.4, 2.6, 0, 30, k, CONC); m.cyl(WORLD, 0, 0, 2.6, 6, 30, 33, k, WHITE, bottom=True); m.cyl(WORLD, 0, 0, 5.2, 6.2, 33, 36.6, k, G_COLD); m.cyl(WORLD, 0, 0, 6.8, 6.4, 36.6, 37.4, k, DARK, bottom=True); m.beam((0, 0, 37), (0, 0, 46), .1, RED); m.col(-2.8, -2.8, 0, 2.8, 2.8, 37); m.detail and [m.beam((5.25*math.cos(a), 5.25*math.sin(a), 33), (6.25*math.cos(a), 6.25*math.sin(a), 36.6), .06, FRAMED) for a in [2*math.pi*i/12 for i in range(12)]]; mass(m, -9, 2.5, 9, 11, 0, 2, style(wall=PN(222, 226, 230), bw=3), lift=False)
@asset("tra_hangar", T_, "Aircraft hangar", TK+"hangars", dist=290)
def _(m):
    mass(m, -20, -18, 20, 18, 0, 1, style(kind="ind", wall=CR(196, 206, 214), bw=8, fh=7, W=4, H=1.2, sill=4.6, plinth=.1, pat=lambda s, f, b, n: "x" if s == "S" else "w", roofm=SEAM_B), roof="barrel", rise=8); F = wall_frame(-16, -18, 0, "S"); [m.box(F, i*4, 0, .05+.1*(i % 2), i*4+3.95, 6.9, .15+.1*(i % 2), Mat("metal", (214, 220, 226), 3), "bd") for i in range(8)]; m.detail and [m.fquad(F, i*4+.8, 4.4, i*4+3.2, 5.4, .27, G_COLD) for i in range(8)]
@asset("tra_rail", T_, "Central railway station with clock hall", "Russian railway station architecture", dist=290)
def _(m):
    st = style(wall=P(224, 164, 120), trim=WHITE, quoin=WHITE, bw=4, fh=5, W=1.9, H=3.1, sill=.8, transom=True, belt=(1,), roofm=SEAM_G, plinth=.6, pat=lambda s, f, b, n: "D" if f == 0 and s in "SN" and b % 3 == 1 else "w"); mass(m, -34, -7, -10, 7, 0, 2, st, "SNW", roof="hip"); mass(m, 10, -7, 34, 7, 0, 2, st, "SNE", roof="hip"); H = mass(m, -10, -9, 10, 9, 0, 3, st, roof="hip", rise=5, chimney=False); m.block(-2.6, -9.6, H-1, 2.6, -8, H+4.6, P(236, 190, 150), SEAM_G); m.fit(wall_frame(-1.8, -9.6, H+.4, "S"), 0, 0, 3.6, 3.6, .06, STREETN, atlas(5)); board(m, "ВОКЗАЛ", 0, -9, 10.4, 10); canopy(m, -9, -9, 9, 5.0, SEAM_G, 3.4, True)
    m.block(-60, 9.5, -.4, 60, 16, .9, PAVE, col=True); [(m.block(x-.15, 12.6, .9, x+.15, 12.9, 5, GREEN), m.quad((x-5.2, 10, 5.6), (x+5.2, 10, 5.6), (x+5.2, 12.75, 5), (x-5.2, 12.75, 5), SEAM_G), m.quad((x-5.2, 12.75, 5), (x+5.2, 12.75, 5), (x+5.2, 15.6, 5.6), (x-5.2, 15.6, 5.6), SEAM_G), m.quad((x+5.2, 10, 5.55), (x-5.2, 10, 5.55), (x-5.2, 12.75, 4.95), (x+5.2, 12.75, 4.95), WHITE), m.quad((x+5.2, 12.75, 4.95), (x-5.2, 12.75, 4.95), (x-5.2, 15.6, 5.55), (x+5.2, 15.6, 5.55), WHITE)) for x in range(-50, 51, 10)]
@asset("tra_bus", T_, "Bus terminal with bays", TK+"bus terminals", dist=260)
def _(m):
    st = style(wall=TL(210, 222, 216), kind="curtain", spandrel=GREEN, bw=4, fh=4, gfh=5, plinth=.1, pipe=0, hvac=2, pat=lambda s, f, b, n: ("D" if b % 4 == 1 else "s") if f == 0 and s in "SN" else "c" if s == "S" else "w"); mass(m, -20, -6, 20, 6, 0, 2, st, lift=False); board(m, "АВТОВОКЗАЛ", 0, -6, 4.4, 14)
    for i in range(7): x = -21+i*7; m.beam((x, 12, 0), (x, 12, 4.8), .14, METAL, 8); m.col(x-.2, 11.8, 0, x+.2, 12.2, 4.8); m.quad((x-3.3, 7, 4.6), (x+3.3, 7, 4.6), (x+3.3, 17, 5.6), (x-3.3, 17, 5.6), SEAM_G); m.quad((x+3.3, 7, 4.5), (x-3.3, 7, 4.5), (x-3.3, 17, 5.5), (x+3.3, 17, 5.5), WHITE)
@asset("tra_metro", T_, "Metro entrance pavilion", "metro-style underground stations", dist=200)
def _(m):
    k = 14*max(1, m.detail); m.cyl(WORLD, 0, 0, 8, 8, 0, 5, k, ST(226, 216, 196)); m.cyl(WORLD, 0, 0, 8.6, 8.6, 5, 5.7, k, CONC, bottom=True); m.cyl(WORLD, 0, 0, 7, .6, 5.7, 8.4, k, SEAM_G); m.beam((0, 0, 8.3), (0, 0, 11), .08, METAL); m.col(-6.6, -6.6, 0, 6.6, 6.6, 5.7); F = wall_frame(-5, -8.3, 0, "S"); m.box(F, 0, 0, -3, 10, 4.4, .2, ST(200, 188, 168), "bd"); [m.fit(F, .4+i*2.35, .05, 2.55+i*2.35, 3.0, .22, G_SHOP) or (m.detail and m.box(F, .4+i*2.35, .05, .2, .5+i*2.35, 3.0, .3, FRAMEB, "b")) for i in range(4)]; board(m, "МЕТРО", 0, -8.5, 3.2, 7)
@asset("tra_fuel", T_, "Arctic Fuel station with shop and pumps", "Russian petrol station architecture", dist=240)
def _(m):
    TEAL = Mat("metal", (20, 146, 166), 2); mass(m, -8, 7, 8, 15, 0, 1, style(wall=TL(232, 238, 240), bw=4, fh=4, plinth=.15, hvac=1, pipe=0, pat=lambda s, f, b, n: ("D" if b == 1 else "s") if s == "S" else "x"), lift=False); board(m, "ARCTIC FUEL", 0, 7, 3.6, 9); m.block(-11, -7, 5.2, 11, 4, 6.3, TEAL, SEAM_Z, bottom=True); m.block(-11.1, -7.1, 5.55, 11.1, 4.1, 5.8, WHITE, bottom=True); board(m, "ARCTIC FUEL", 0, -7.1, 5.25, 8)
    for x in (-6, 6):
        m.block(x-3.2, -2.1, -.3, x+3.2, -.9, .18, CONC, col=True); m.block(x-.25, -1.75, .18, x+.25, -1.25, 5.2, WHITE, col=True)
        for d in (-1.8, 1.8):
            m.block(x+d-.45, -1.8, .18, x+d+.45, -1.2, 1.75, TEAL, col=True); m.block(x+d-.4, -1.82, 1.1, x+d+.4, -1.18, 1.6, DARK)
            if m.detail: [m.beam((x+d+q, -1.85, .9), (x+d+q, -1.95, 1.4), .035, c) for q, c in ((-.25, DARK), (0, GREEN), (.25, YEL))]
        m.detail and [m.fquad(Frame((x+q-1, -3, 5.18), (1, 0, 0), (0, -1, 0), (0, 0, -1)), 0, 0, 2, .5, 0, LAMP) for q in (-2, 2)]
    m.block(13, -9, 0, 14.6, -8.6, 7, TEAL, col=True); m.block(12.6, -9.1, 4.2, 15, -8.5, 7, WHITE, bottom=True); board(m, "ARCTIC FUEL", 13.8, -9.1, 6.2, 2.3)
@asset("tra_toll", T_, "Highway toll plaza", TK+"toll plazas", dist=240)
def _(m):
    m.block(-13, -4, 5.4, 13, 4, 6.4, ORANGE, SEAM_Z, bottom=True); m.block(-13.1, -4.1, 5.7, 13.1, 4.1, 5.9, WHITE, bottom=True)
    for x in (-9.5, 0, 9.5): m.block(x-.9, -6, 0, x+.9, 6, .22, CONC, col=True); m.block(x-.7, -1.2, .22, x+.7, 1.2, 2.6, G_COLD, DARK, col=True); m.block(x-.2, 3, .2, x+.2, 3.4, 5.4, METAL); m.block(x-.2, -3.4, .2, x+.2, -3, 5.4, METAL); m.fit(wall_frame(x-.7, -6, .3, "S"), 0, 0, 1.4, .9, .02, STREETN, atlas(15))
@asset("tra_park", T_, "Multi-level parking structure", "Russian underground parking architecture; parking structures", dist=260)
def _(m):
    for f in range(5):
        z = f*3.1; m.block(-20, -14, z-.3 if f else -.4, 20, 14, z+.02 if f else .06, CONC, ASPH, bottom=True)
        if f: m.col(-20, -14, z-.3, 20, 14, z+.02)
        for b in ((-20, -14, 20, -13.8), (-20, 13.8, 20, 14), (-20, -14, -19.8, 14), (19.8, -14, 20, 14)):
            if f: m.block(b[0], b[1], z, b[2], b[3], z+1.05, (WHITE, YEL)[f % 2], col=True)
        if f < 4: [m.block(x-.25, y-.25, z, x+.25, y+.25, z+2.8, CONC) for x in range(-18, 19, 9) for y in (-13, 0, 13)]
    m.block(20, -4, 0, 24, 4, 16, TL(60, 66, 74), BITUM, col=True); board(m, "СКЛАД 24" if 0 else "МОИ УСЛУГИ", 0, -14, 13.0, 6) if 0 else m.fit(wall_frame(20.4, -4, 12, "S"), 0, 0, 3.2, 3.2, .05, STREETN, atlas(1))
@asset("tra_foot", T_, "Covered pedestrian bridge", "pedestrian bridges", dist=240)
def _(m):
    m.block(-13, -1.6, 5.6, 13, 1.6, 5.9, CONC, PAVE, bottom=True); m.col(-13, -1.6, 5.6, 13, 1.6, 5.9)
    for y in (-1.6, 1.6): F = wall_frame(-13, y, 5.9, "S"); rail_bars(m, F, 0, 26, 0, 1.1, 0, BLUE); [m.beam((x, y, 5.9), (x, y, 8.4), .05, BLUE) for x in range(-13, 14, 2)]
    m.quad((-13.2, -1.9, 8.4), (13.2, -1.9, 8.4), (13.2, 0, 9), (-13.2, 0, 9), SEAM_B); m.quad((-13.2, 0, 9), (13.2, 0, 9), (13.2, 1.9, 8.4), (-13.2, 1.9, 8.4), SEAM_B); m.quad((13.2, -1.9, 8.35), (-13.2, -1.9, 8.35), (-13.2, 1.9, 8.35), (13.2, 1.9, 8.35), WHITE)
    for s in (-1, 1):
        for i in range(34): z = 5.9*(1-(i+1)/35); y = 1.6+i*.3; X = s*11.6; m.block(X-1.4, y, z-.25, X+1.4, y+.32, z, CONC, bottom=True, col=True)
        m.block(s*12.6-.3, -1, 0, s*12.6+.3, 1, 5.6, CONC, col=True)
@asset("tra_insp", T_, "Vehicle inspection centre", TK+"vehicle inspection centres")
def _(m): indust("ТЕХОСМОТР", 24, 14, 6, PN(224, 230, 236, t=6), "flat", (1, 2), win="w", hvac=1)(m); mass(m, 12, -7, 19, 5, 0, 2, style(wall=B(196, 186, 172), bw=3.5, pat=lambda s, f, b, n: "D" if s == "S" and f == 0 and b == 0 else "w"), "SEN", lift=False)
@asset("tra_depot", T_, "Bus and taxi depot", TK+"bus depots; taxi depots")
def _(m): indust("ТЕРМИНАЛ КАРГО" if 0 else "АВТОВОКЗАЛ", 48, 18, 7, CR(190, 206, 196), "saw", tuple(range(8)), rk=dict(n=8, rise=2.2))(m)
