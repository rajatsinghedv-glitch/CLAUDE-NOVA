"""Street furniture, vegetation, landscape pieces, roads and city pads."""
import math
from .core import Mat, Mesh, WORLD, wall_frame, Frame
from .arch import *
from .catalog import asset, row
from . import textures as tx
S = "STREET"; SK = "Russian city street furniture; "
WOOD = Mat("planks", (196, 140, 88), 1.6)
def k(m, n): return n if m.detail == 1 else n*2 if m.detail else max(4, n//2)
def lamp(style_):
    def fn(m):
        c = (METAL, DARK, GREEN)[style_ % 3]; H = 9 if style_ < 2 else 4.2; m.cyl(WORLD, 0, 0, .16, .08, 0, H, k(m, 6), c, cap=False); m.cyl(WORLD, 0, 0, .24, .2, 0, .8, k(m, 6), c); m.col(-.15, -.15, 0, .15, .15, H)
        if style_ < 2:
            for s in ((-1,) if style_ == 0 else (-1, 1)): m.beam((0, 0, H-.1), (0, s*1.8, H+.5), .05, c); m.block(-.16, s*2.4-.5, H+.42, .16, s*2.4+.5, H+.58, c); m.quad((-.13, s*2.4+.45, H+.41), (.13, s*2.4+.45, H+.41), (.13, s*2.4-.45, H+.41), (-.13, s*2.4-.45, H+.41), LAMP)
        else: m.cyl(WORLD, 0, 0, .16, .3, H, H+.5, k(m, 6), LAMP); m.cyl(WORLD, 0, 0, .38, .03, H+.5, H+.8, k(m, 6), c)
    return fn
for i, t in enumerate(("Street lamp, single arm", "Street lamp, double arm", "Park lantern")): row(f"str_lamp{i+1}", S, t, SK+"street lamps", lamp(i), dist=160)
@asset("str_tlight", S, "Traffic light with pedestrian head", SK+"traffic lights", dist=120)
def _(m):
    m.cyl(WORLD, 0, 0, .08, .08, 0, 3.6, k(m, 6), METAL, cap=False); m.col(-.12, -.12, 0, .12, .12, 3.6)
    for f, o in (("S", (-.18, -.1)), ("E", (.1, -.18))):
        F = wall_frame(*o, 2.5, f); m.box(F, 0, 0, 0, .36, 1.05, .22, DARK)
        for i in range(3): m.fit(F, .03, .03+i*.34, .33, .33+i*.34, .225, STREETN, tx.atlas(14-i)); m.detail > 1 and m.box(F, .03, .31+i*.34, .22, .33, .34+i*.34, .4, DARK, "b")
def rsign(ix, t):
    def fn(m): m.cyl(WORLD, 0, 0, .04, .04, 0, 2.9, k(m, 6), METAL, cap=False); m.box(wall_frame(-.36, -.045, 2.15, "S"), 0, 0, -.02, .72, .72, .015, METAL, "f"); m.fit(wall_frame(-.36, -.045, 2.15, "S"), 0, 0, .72, .72, .02, STREET, tx.atlas(ix)); m.col(-.06, -.06, 0, .06, .06, 2.9)
    row(f"str_sign{t[0]}", S, f"Road sign: {t[1]}", SK+"road signs", fn, dist=90)
for i, t in enumerate((("ped", "pedestrian crossing"), ("prk", "parking"), ("60", "speed limit 60"), ("no", "no entry"), ("bus", "bus stop"))): rsign(i, t)
@asset("str_bus", S, "Bus shelter with timetable and bench", SK+"bus shelters", dist=140)
def _(m):
    for x in (-2.2, 2.2): [m.block(x-.05, y-.05, 0, x+.05, y+.05, 2.5, BLUE, col=True) for y in (-.7, .7)]
    m.block(-2.5, -1.2, 2.5, 2.5, 1, 2.62, BLUE, bottom=True); g = Mat("glass", (196, 220, 226), 2, (70, 90, 110)); m.block(-2.15, .68, .3, 2.15, .72, 2.4, g, bottom=True, col=True); m.block(-1.4, .1, .42, 1.4, .5, .48, WOOD, bottom=True); [m.block(x-.03, .15, 0, x+.03, .45, .42, DARK) for x in (-1.2, 1.2)]; m.block(2.2, -.65, .4, 2.3, .65, 2.3, DARK, bottom=True); m.fit(wall_frame(2.3, -.6, .5, "E"), 0, 0, 1.2, 1.7, .01, STREETN, tx.atlas(7)); m.fit(wall_frame(-2.2, .4, 1.2, "S"), 0, 0, .8, .8, .5, STREET, tx.atlas(11))
@asset("str_bench", S, "Slatted park bench", SK+"benches", dist=80)
def _(m):
    n = 5 if m.detail > 1 else 3
    for x in (-.8, .8): m.block(x-.04, -.25, 0, x+.04, .25, .4, DARK); m.block(x-.04, .2, .4, x+.04, .28, .9, DARK)
    for i in range(n): y = -.25+i*.5/n; m.block(-1, y, .4, 1, y+.4/n, .45, WOOD, bottom=m.detail > 1); m.block(-1, .16, .52+i*.4/n, 1, .2, .52+i*.4/n+.28/n, WOOD, bottom=True)
    m.col(-1, -.25, 0, 1, .28, .5)
@asset("str_bin", S, "Concrete litter bin", SK+"trash bins", dist=70)
def _(m): m.cyl(WORLD, 0, 0, .24, .3, 0, .75, k(m, 8), CONC, cap=False); m.cyl(WORLD, 0, 0, .27, .27, .68, .7, k(m, 8), DARK); m.col(-.25, -.25, 0, .25, .25, .75)
@asset("str_dump", S, "Refuse enclosure with containers", SK+"trash bins", dist=110)
def _(m):
    m.block(-3, -1.5, -.2, 3, 1.5, .08, CONC); [m.block(a, b, .08, c, d, 1.7, CR(120, 150, 120), col=True) for a, b, c, d in ((-3, 1.4, 3, 1.5), (-3, -1.5, -2.9, 1.4), (2.9, -1.5, 3, 1.4))]
    for x in (-1.6, 0, 1.6): m.block(x-.6, -.5, .2, x+.6, .6, 1.3, GREEN, DARK, col=True)
@asset("str_info", S, "Public information board", SK+"public information boards", dist=90)
def _(m): m.block(-.7, -.08, .7, .7, .08, 2.3, DARK, bottom=True, col=True); [m.block(x-.04, -.05, 0, x+.04, .05, .7, DARK) for x in (-.6, .6)]; m.fit(wall_frame(-.6, -.08, .8, "S"), 0, 0, 1.2, 1.4, .01, STREETN, tx.atlas(11)); m.fit(wall_frame(.6, .08, .8, "N"), 0, 0, 1.2, 1.4, .01, STREETN, tx.atlas(6))
@asset("str_billb", S, "Billboard 6 x 3 m", SK+"advertising billboards", dist=220)
def _(m): m.cyl(WORLD, 0, 0, .3, .26, 0, 5, k(m, 8), METAL, cap=False); m.block(-3.1, -.25, 5, 3.1, .25, 8.2, DARK, bottom=True); m.col(-.3, -.3, 0, .3, .3, 5); m.fit(wall_frame(-3, -.25, 5.1, "S"), 0, 0, 3, 3, .02, STREETN, tx.atlas(7)); m.fit(wall_frame(0, -.25, 5.1, "S"), 0, 0, 3, 3, .02, STREETN, tx.atlas(9)); m.fit(wall_frame(3, .25, 5.1, "N"), 0, 0, 3, 3, .02, STREETN, tx.atlas(8)); m.fit(wall_frame(0, .25, 5.1, "N"), 0, 0, 3, 3, .02, STREETN, tx.atlas(10))
@asset("str_digi", S, "Digital advertising pillar", SK+"digital advertising displays", dist=140)
def _(m): m.block(-.65, -.18, 0, .65, .18, 2.9, DARK, col=True); m.fit(wall_frame(-.55, -.18, .7, "S"), 0, 0, 1.1, 2.0, .01, STREETN, tx.atlas(6)); m.fit(wall_frame(.55, .18, .7, "N"), 0, 0, 1.1, 2.0, .01, STREETN, tx.atlas(10))
@asset("str_clock", S, "Street clock", SK+"street clocks", dist=110)
def _(m): m.cyl(WORLD, 0, 0, .1, .07, 0, 4, k(m, 6), DARK, cap=False); m.cyl(WORLD, 0, 0, .2, .16, 0, .7, k(m, 6), DARK); m.block(-.5, -.12, 4, .5, .12, 5, DARK, bottom=True); m.fit(wall_frame(-.45, -.12, 4.05, "S"), 0, 0, .9, .9, .01, STREETN, tx.atlas(5)); m.fit(wall_frame(.45, .12, 4.05, "N"), 0, 0, .9, .9, .01, STREETN, tx.atlas(5)); m.col(-.15, -.15, 0, .15, .15, 4)
@asset("str_bike", S, "Bicycle rack", SK+"bicycle racks", dist=70)
def _(m): [(m.beam((x, -.35, 0), (x, -.35, .8), .025, METAL), m.beam((x, .35, 0), (x, .35, .8), .025, METAL), m.beam((x, -.35, .8), (x, .35, .8), .025, METAL)) for x in (-1, -.5, 0, .5, 1)]; m.col(-1, -.35, 0, 1, .35, .8)
@asset("str_phone", S, "Public phone booth", SK+"public phone booths", dist=90)
def _(m): g = Mat("glass", (200, 220, 226), 2, (90, 110, 130)); m.block(-.5, -.5, 0, .5, .5, .1, CONC); [m.block(x-.04, y-.04, .1, x+.04, y+.04, 2.2, RED) for x in (-.46, .46) for y in (-.46, .46)]; m.block(-.42, .43, .4, .42, .47, 2.1, g, bottom=True); m.block(-.47, -.42, .4, -.43, .42, 2.1, g, bottom=True); m.block(.43, -.42, .4, .47, .42, 2.1, g, bottom=True); m.block(-.54, -.54, 2.2, .54, .54, 2.45, RED, bottom=True); m.block(-.2, .25, 1.0, .2, .42, 1.6, METAL, bottom=True); m.col(-.5, -.5, 0, .5, .5, 2.4)
@asset("str_kiosk", S, "Newspaper kiosk", SK+"newspaper stands", dist=130)
def _(m): m.block(-1.5, -1, 0, 1.5, 1, 2.6, Mat("corrug", (60, 110, 160), 2), col=True); m.fit(wall_frame(-1.4, -1, 1, "S"), 0, 0, 2.8, 1.3, .02, G_SHOP); m.block(-1.4, -1.25, .92, 1.4, -1, .98, METAL, bottom=True); m.block(-1.8, -1.6, 2.6, 1.8, 1.2, 2.8, WHITE, bottom=True); board(m, "ПРОДУКТЫ", 0, -1.6, 2.45, 2.8)
@asset("str_meter", S, "Parking meter", SK+"parking meters", dist=70)
def _(m): m.cyl(WORLD, 0, 0, .05, .05, 0, 1.1, k(m, 6), METAL, cap=False); m.block(-.14, -.1, 1.1, .14, .1, 1.55, BLUE, bottom=True); m.fquad(wall_frame(-.1, -.1, 1.35, "S"), 0, 0, .2, .14, .01, G_COLD); m.col(-.1, -.1, 0, .1, .1, 1.5)
@asset("str_bolla", S, "Bollard", SK+"bollards", dist=60)
def _(m): m.cyl(WORLD, 0, 0, .09, .09, 0, .85, k(m, 6), DARK); m.cyl(WORLD, 0, 0, .095, .095, .6, .7, k(m, 6), WHITE, cap=False); m.col(-.1, -.1, 0, .1, .1, .85)
@asset("str_guard", S, "Steel guardrail, 8 m", "road infrastructure guardrails", dist=150)
def _(m): F = wall_frame(-4, 0, 0, "S"); m.box(F, 0, .5, 0, 8, .64, .08, METAL); m.box(F, 0, .68, 0, 8, .82, .08, METAL); [m.box(F, x-.06, -.4, -.12, x+.06, .8, 0, METAL, "d") for x in (0, 2, 4, 6, 8)]; m.col(-4, -.1, 0, 4, .1, .85)
@asset("str_jersey", S, "Concrete highway divider, 4 m", "highway dividers", dist=120)
def _(m):
    p = [(-.3, 0), (-.28, .25), (-.1, .5), (-.08, .85), (.08, .85), (.1, .5), (.28, .25), (.3, 0)]
    for (a, z), (b, w) in zip(p, p[1:]): m.quad((-2, a, z), (-2, b, w), (2, b, w), (2, a, z), CONC); m.tri((-2, a, z), (-2, 0, 0), (-2, b, w), CONC); m.tri((2, 0, 0), (2, a, z), (2, b, w), CONC)
    m.col(-2, -.25, 0, 2, .25, .85)
@asset("str_cabin", S, "Utility cabinet", SK+"utility cabinets", dist=80)
def _(m): m.block(-.5, -.22, 0, .5, .22, 1.35, Mat("metal", (150, 160, 150), 2), col=True); m.block(-.55, -.27, 1.35, .55, .27, 1.42, METAL, bottom=True); m.fquad(wall_frame(-.012, -.22, .1, "S"), 0, 0, .024, 1.2, .005, DARK); m.fit(wall_frame(-.4, -.22, .85, "S"), 0, 0, .25, .25, .006, STREET, tx.atlas(15))
@asset("str_hydr", S, "Fire hydrant", SK+"utility cabinets", dist=60)
def _(m): n = k(m, 8); m.cyl(WORLD, 0, 0, .14, .12, 0, .6, n, RED); m.cyl(WORLD, 0, 0, .16, .04, .6, .78, n, RED); [m.cyl(Frame((0, 0, .45), (0, 1, 0), (0, 0, 1), (s, 0, 0)), 0, 0, .06, .06, 0, .24, n, YEL) for s in (-1, 1)]; m.col(-.15, -.15, 0, .15, .15, .75)
@asset("str_power", S, "Power line pylon", "utility infrastructure", dist=290)
def _(m):
    for x, y in ((-1.8, -1.8), (1.8, -1.8), (1.8, 1.8), (-1.8, 1.8)): m.beam((x, y, 0), (x*.18, y*.18, 24), .09, METAL)
    for i in range(6):
        z, w = i*4, 1.8*(1-.82*i/6); z2, w2 = z+4, 1.8*(1-.82*(i+1)/6)
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): m.beam((a[0]*w, a[1]*w, z), (b[0]*w2, b[1]*w2, z2), .04, METAL, 3)
    for z, w in ((17, 5), (20.5, 4), (24, 3)): m.beam((-w, 0, z), (w, 0, z), .08, METAL); [m.beam((s*w, 0, z), (s*w, 0, z-1.3), .06, Mat("tile", (120, 70, 52), 1)) for s in (-1, 1)]
    m.col(-1.6, -1.6, 0, 1.6, 1.6, 22)

# ============================================================ LANDSCAPE
L = "LANDSCAPE"
def tree(tex, w, h, tr, planes=3, dist=170):
    mat = Mat(tex, (255, 255, 255), 1)
    def fn(m):
        n = {0: 2, 1: planes, 2: planes*3}[m.detail]
        for i in range(n):
            a = math.pi*i/n; u = (math.cos(a), math.sin(a), 0); F = Frame((0, 0, -.1), u, (0, 0, 1), (u[1], -u[0], 0)); m.fit(F, -w/2, 0, w/2, h, 0, mat); B_ = Frame((0, 0, -.1), (-u[0], -u[1], 0), (0, 0, 1), (-u[1], u[0], 0)); m.fit(B_, -w/2, 0, w/2, h, 0, mat, (1, 0, 0, 1))
        if tr and m.detail == 2: m.cyl(WORLD, 0, 0, tr, tr*.5, 0, h*.5, 10, Mat("planks", (130, 110, 90), 1))
        if tr: m.col(-tr, -tr, 0, tr, tr, h*.45)
    return fn
for n, t, x in (("birch", "Birch", (7, 11, .16)), ("spruce", "Spruce", (7.5, 15, .2)), ("pine", "Scots pine", (9, 18, .22)), ("poplar", "Lombardy poplar", (7, 16, .2)), ("maple", "Autumn maple", (8, 9, .18)), ("bush", "Shrub", (2.6, 1.8, 0)), ("reed", "Reeds", (2.4, 1.8, 0))): row(f"lan_{n}", L, t, "landscape: tree varieties, shrubs", tree("t_"+n, *x), dist=190 if x[2] else 90, txd="vlv_trees", alpha=True)
GRASS_ = Mat("grass", (255, 255, 255), 9); ROCK = Mat("rock", (255, 255, 255), 5); PV = Mat("paving", (255, 255, 255), 4)
def rock(sd, r):
    def fn(m):
        import random; q = random.Random(sd); nu, nv = (6, 4) if m.detail < 2 else (14, 8); J = {}
        def p(i, j): i %= nu; th, ph = 2*math.pi*i/nu, math.pi*.52*j/nv; d = J.setdefault((i, j), q.uniform(.75, 1.2)) if j else 1; return (r*d*math.cos(th)*math.sin(ph), r*d*.8*math.sin(th)*math.sin(ph), r*.7*d*math.cos(ph)-.1*r)
        for j in range(nv):
            for i in range(nu): a, b, c, d = p(i, j), p(i, j+1), p(i+1, j+1), p(i+1, j); m.quad(a, b, c, d, ROCK) if j else m.tri(a, b, c, ROCK)
        m.col(-r*.7, -r*.55, 0, r*.7, r*.55, r*.5)
    return fn
row("lan_rock1", L, "Boulder", "rock formations", rock(1, 1.6), dist=150, txd="vlv_land"); row("lan_rock2", L, "Rock outcrop", "rock formations", rock(5, 5), dist=250, txd="vlv_land")
@asset("lan_flower", L, "Flower bed in stone border", "flower beds", dist=90)
def _(m):
    import random; q = random.Random(4); m.block(-2.2, -.8, -.1, 2.2, .8, .3, CONC); m.block(-2.05, -.65, .2, 2.05, .65, .34, Mat("grass", (120, 90, 60), 3))
    for i in range(24 if m.detail < 2 else 160): x, y = q.uniform(-1.9, 1.9), q.uniform(-.55, .55); c = q.choice((RED, YEL, WHITE, Mat("metal", (190, 90, 160), 1))); h = q.uniform(.45, .7); m.tri((x-.09, y, .34), (x+.09, y, .34), (x, y, h), GREEN); m.block(x-.07, y-.07, h-.05, x+.07, y+.07, h+.04, c)
@asset("lan_fount", L, "Tiered fountain", "fountains; public squares", dist=160)
def _(m): n = k(m, 16); W = Mat("tile", (110, 190, 214), 2, (90, 160, 200)); m.cyl(WORLD, 0, 0, 6, 6, 0, .7, n, ST(210, 200, 184), cap=False); m.cyl(WORLD, 0, 0, 5.6, 5.6, .3, .5, n, W); m.cyl(WORLD, 0, 0, .5, .4, 0, 2.2, n, CONC); m.cyl(WORLD, 0, 0, .5, 2.2, 1.9, 2.4, n, CONC, bottom=True); m.cyl(WORLD, 0, 0, .35, .3, 2.3, 3.6, n, CONC); m.cyl(WORLD, 0, 0, .3, 1.1, 3.4, 3.8, n, CONC, bottom=True); m.cyl(WORLD, 0, 0, 1.0, .2, 3.8, 4.6, n, W); m.col(-4.3, -4.3, 0, 4.3, 4.3, .7); m.detail > 1 and [m.block(5.6*math.cos(a)-.2, 5.6*math.sin(a)-.2, .7, 5.6*math.cos(a)+.2, 5.6*math.sin(a)+.2, .85, CONC) for a in [i*math.pi/8 for i in range(16)]]
@asset("lan_play", L, "Playground: slide, swing, sandbox", "playgrounds", dist=130)
def _(m):
    m.block(-6, -5, -.2, 6, 5, .04, Mat("tile", (196, 112, 90), 3)); [m.block(x-.07, y-.07, 0, x+.07, y+.07, 2.6, YEL) for x in (-5, -3.6) for y in (-.7, .7)]; m.block(-5, -.7, 1.4, -3.6, .7, 1.5, BLUE, bottom=True); m.quad((-3.6, -.35, 1.5), (-.9, -.35, .15), (-.9, .35, .15), (-3.6, .35, 1.5), RED); m.quad((-.9, -.35, .12), (-3.6, -.35, 1.45), (-3.6, .35, 1.45), (-.9, .35, .12), RED); m.quad((-5.3, -1, 2.6), (-3.3, -1, 2.6), (-3.3, 0, 3.4), (-5.3, 0, 3.4), GREEN); m.quad((-3.3, 1, 2.6), (-5.3, 1, 2.6), (-5.3, 0, 3.4), (-3.3, 0, 3.4), GREEN); [m.beam((-5.1-i*.22, y, .3+i*0), (-5, y, 1.4), .03, METAL) for i in (0, 3) for y in (-.4, .4)]
    for x in (1, 4.6): m.beam((x, -3.4, 0), (x, -2.6, 2.4), .05, BLUE); m.beam((x, -1.8, 0), (x, -2.6, 2.4), .05, BLUE)
    m.beam((1, -2.6, 2.4), (4.6, -2.6, 2.4), .05, BLUE); [(m.beam((x-.25, -2.6, 2.4), (x-.25, -2.6, .6), .012, DARK), m.beam((x+.25, -2.6, 2.4), (x+.25, -2.6, .6), .012, DARK), m.block(x-.3, -2.75, .55, x+.3, -2.45, .6, WOOD, bottom=True)) for x in (1.9, 3.6)]
    [m.block(a, b, 0, c, d, .35, WOOD) for a, b, c, d in ((1.5, 1, 4.5, 1.15), (1.5, 3.85, 4.5, 4), (1.5, 1.15, 1.65, 3.85), (4.35, 1.15, 4.5, 3.85))]; m.quad((1.65, 1.15, .2), (4.35, 1.15, .2), (4.35, 3.85, .2), (1.65, 3.85, .2), Mat("plaster", (226, 200, 142), 3)); m.col(-5, -.7, 0, -3.6, .7, 1.5)
@asset("lan_sport", L, "Fenced sports field with goals", "sports fields", dist=200)
def _(m):
    m.block(-20, -11, -.2, 20, 11, .04, Mat("tile", (92, 142, 96), 6)); W = Mat("white", (240, 240, 240), 2)
    for a in ((-19, -10, 19, -9.88), (-19, 9.88, 19, 10), (-19, -10, -18.88, 10), (18.88, -10, 19, 10), (-.06, -10, .06, 10)): m.quad((a[0], a[1], .05), (a[2], a[1], .05), (a[2], a[3], .05), (a[0], a[3], .05), W)
    for s in (-1, 1): [m.beam((s*18.5, y, 0), (s*18.5, y, 2), .05, W) for y in (-1.5, 1.5)]; m.beam((s*18.5, -1.5, 2), (s*18.5, 1.5, 2), .05, W)
    for y in (-11, 11): fence(m, -20, y, 20, y, 3, GREEN)
    fence(m, -20, -11, -20, 11, 3, GREEN); fence(m, 20, -11, 20, 6, 3, GREEN)
@asset("lan_statue", L, "Obelisk monument on stepped plinth", "public squares", dist=240)
def _(m): g = ST(168, 150, 142); [m.block(-4+i*.9, -4+i*.9, -.1, 4-i*.9, 4-i*.9, .35+i*.35, g) for i in range(4)]; m.cyl(Frame((0, 0, 0), (.7071, .7071, 0), (-.7071, .7071, 0), (0, 0, 1)), 0, 0, 1.5, .8, 1.4, 17, 4, g, cap=False); m.cyl(Frame((0, 0, 0), (.7071, .7071, 0), (-.7071, .7071, 0), (0, 0, 1)), 0, 0, .8, .01, 17, 18.6, 4, YEL); m.col(-3.4, -3.4, 0, 3.4, 3.4, .9); m.col(-1.1, -1.1, .9, 1.1, 1.1, 17)
@asset("lan_fence", L, "Village picket fence, 8 m", "rural settlements", dist=110)
def _(m): c = Mat("planks", (150, 170, 150), 1.5); F = wall_frame(-4, 0, 0, "S"); [m.box(F, i*.25, .1, 0, i*.25+.16, 1.2, .03, c, "d" if m.detail > 1 else "dlrt") for i in range(32)]; [m.box(F, 0, z, -.05, 8, z+.08, 0, c, "f") for z in (.35, .9)]; m.col(-4, -.05, 0, 4, .05, 1.2)

# ============================================================ ROADS AND PADS
PITCH, RW = 130.0, 16.0; PAD = PITCH-RW; X = "INFRASTRUCTURE"
RD = Mat("road4", (255, 255, 255), 16); AS = Mat("asphalt", (236, 236, 236), 6); CB = Mat("concrete", (200, 198, 192), 3)
def slab(m, x0, y0, x1, y1, z, top, side=CB, skirt=3):
    m.block(x0, y0, -skirt, x1, y1, z, side, top); m.col(x0, y0, -skirt, x1, y1, z)
def road(m, L_):   # along x
    n = int(L_/16)+1; m.quad((-L_/2, -RW/2, 0), (L_/2, -RW/2, 0), (L_/2, RW/2, 0), (-L_/2, RW/2, 0), RD, [(0, 0), (0, L_/16), (1, L_/16), (1, 0)]); m.col(-L_/2, -RW/2, -3, L_/2, RW/2, 0)
    for s in (-1, 1): x = s*(L_/2-3); m.quad((x-1.8, -RW/2+.4, .015), (x+1.8, -RW/2+.4, .015), (x+1.8, RW/2-.4, .015), (x-1.8, RW/2-.4, .015), Mat("zebra", (255, 255, 255), 8), [(0, 0), (0, .45), (1.9, .45), (1.9, 0)][::1])
    for f, p in (("S", (-L_/2, -RW/2)), ("N", (L_/2, RW/2))): m.fquad(wall_frame(*p, -3, f), 0, 0, L_, 3, 0, CB)
row("rod_city", X, "City street, four lanes, 114 m", "asphalt roads; road markings; pedestrian crossings", lambda m: road(m, PAD), dist=290, txd="vlv_land", surf=1)
row("rod_cross", X, "Street intersection", "road intersections", lambda m: slab(m, -RW/2, -RW/2, RW/2, RW/2, 0, AS), dist=290, txd="vlv_land", surf=1)
def pad(ground, inner=None, detailf=None):
    def fn(m):
        a = PAD/2; slab(m, -a, -a, a, a, .15, PV)
        i = a-4.5; m.quad((-i, -i, .17), (i, -i, .17), (i, i, .17), (-i, i, .17), ground)
        if m.detail:
            for b in ((-a, -a, a, -a+.3), (-a, a-.3, a, a), (-a, -a+.3, -a+.3, a-.3), (a-.3, -a+.3, a, a-.3)): m.quad((b[0], b[1], .17), (b[2], b[1], .17), (b[2], b[3], .17), (b[0], b[3], .17), CB)
        if inner: inner(m)
    return fn
def strip(m, x0, y0, x1, y1, mat, z=.19): m.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), mat)
def in_res(m): strip(m, -52, 26, 52, 32, AS); strip(m, -52, -32, 52, -26, AS); strip(m, -32, -26, -26, 26, AS); strip(m, 26, -26, 32, 26, AS); strip(m, -20, -1, 20, 1, PV); strip(m, -1, -20, 1, 20, PV)
def in_com(m): strip(m, -30, -10, 30, 22, AS); [strip(m, x-.06, y, x+.06, y+5, Mat("white", (230, 230, 226), 2), .2) for x in range(-28, 29, 3) for y in (-9.5, 16.5)]
def in_park(m): [strip(m, -52, y-1.5, 52, y+1.5, PV) for y in (0,)]; strip(m, -1.5, -52, 1.5, 52, PV); m.cyl(WORLD, 0, 0, 13, 13, .1, .2, 24, PV)
row("pad_res", X, "Residential block ground with courtyard drives", "landscaped courtyards; sidewalks; curbs", pad(GRASS_, in_res), dist=290, txd="vlv_land", surf=5)
row("pad_com", X, "Commercial block ground with parking bays", "parking bays; sidewalks", pad(PV, in_com), dist=290, txd="vlv_land", surf=5)
row("pad_ind", X, "Industrial concrete yard", "concrete yards", pad(Mat("concrete", (190, 188, 184), 8)), dist=290, txd="vlv_land", surf=5)
row("pad_park", X, "Park block ground with paths", "parks; gardens", pad(GRASS_, in_park), dist=290, txd="vlv_land", surf=2)
row("pad_sqr", X, "Cobbled city square", "cobblestone streets; public squares", pad(Mat("cobble", (255, 255, 255), 4)), dist=290, txd="vlv_land", surf=5)
@asset("rod_round", X, "Roundabout island", "roundabouts", dist=200, txd="vlv_land")
def _(m): m.cyl(WORLD, 0, 0, 5, 5, -.2, .2, 24, CB, cap=False); m.cyl(WORLD, 0, 0, 4.9, .1, .2, .9, 24, GRASS_); m.col(-3.5, -3.5, 0, 3.5, 3.5, .5)
@asset("rod_pier", X, "Bridge pier", "road bridges", dist=290, txd="vlv_land", surf=0)
def _(m): m.block(-1, -5, -30, 1, 5, -1.6, CONC, col=True); m.block(-1.4, -7.6, -2.4, 1.4, 7.6, -1.5, CONC, bottom=True)
@asset("rod_runwy", X, "Runway section, 200 x 45 m", "airport service facilities", dist=290, txd="vlv_land", surf=1)
def _(m): slab(m, -100, -22.5, 100, 22.5, .12, AS); W = Mat("asphalt", (255, 255, 255), 6); w = Mat("zebra", (255, 255, 255), 8); [m.quad((x, -.45, .14), (x+25, -.45, .14), (x+25, .45, .14), (x, .45, .14), Mat("zebra", (250, 250, 250), 8), [(.35, 0)]*4) for x in range(-95, 90, 50)]; [m.quad((-100, y-.3, .14), (100, y-.3, .14), (100, y+.3, .14), (-100, y+.3, .14), w, [(.35, 0)]*4) for y in (-21, 21)]
@asset("rod_apron", X, "Airport apron, 200 x 100 m", "airport service facilities", dist=290, txd="vlv_land", surf=1)
def _(m): slab(m, -100, -50, 100, 50, .12, Mat("concrete", (196, 196, 192), 10))
