"""Walk-in interiors: shell, partitions with door openings, lighting, furniture."""
from .core import Mat, WORLD, wall_frame, Frame
from .arch import *
from .catalog import asset, row
from . import textures as tx
N = "INTERIOR"; OAK = Mat("planks", (206, 160, 112), 1.8); WAL = Mat("planks", (120, 78, 54), 1.6); TOP = Mat("white", (232, 230, 224), 2); BLK = Mat("metal", (44, 46, 50), 2); SCR = Mat("glass", (120, 170, 210), 1, (150, 190, 230)); CLOTH = lambda *c: Mat("plaster", c, 2)
def shell(m, W, D, H, wall, floor, dado=None, windows="S"):
    x, y = W/2, D/2; m.block(-x, -y, -.3, x, y, 0, floor, col=True); m.quad((-x, y, H), (x, y, H), (x, -y, H), (-x, -y, H), Mat("white", (246, 246, 244), 3))
    for a in ((-x-.2, -y-.2, x+.2, -y), (-x-.2, y, x+.2, y+.2), (-x-.2, -y, -x, y), (x, -y, x+.2, y)): m.block(a[0], a[1], 0, a[2], a[3], H, wall, col=True)
    inner = (Frame((x, -y, 0), (-1, 0, 0), (0, 0, 1), (0, 1, 0)), W, "S"), (Frame((-x, y, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), W, "N"), (Frame((-x, -y, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), D, "W"), (Frame((x, y, 0), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), D, "E")
    for F, L, s in inner:
        m.box(F, 0, 0, 0, L, .12, .03, WAL, "bdlr"); dado and m.box(F, 0, .12, 0, L, 1.2, .015, dado, "bdlr"); m.box(F, 0, H-.1, 0, L, H, .06, WHITE, "btlr")
        if s in windows:
            n = int(L/3.2)
            for i in range(n):
                u = L*(i+.5)/n
                if s == "S" and i == n//2: continue
                m.box(F, u-.85, .85, 0, u+.85, 2.55, .04, WHITE, "b"); m.fit(F, u-.78, .92, u+.78, 2.48, .045, G_COLD); m.box(F, u-.03, .92, .045, u+.03, 2.48, .07, WHITE, "btd"); m.box(F, u-.7, .2, .03, u+.7, .72, .12, WHITE, "b")   # radiator
    F = inner[0][0]; m.box(F, W/2-1, 0, 0, W/2+1, 2.4, .06, WAL, "bd"); m.fit(F, W/2-.9, .02, W/2-.04, 2.3, .07, G_SHOP); m.fit(F, W/2+.04, .02, W/2+.9, 2.3, .07, G_SHOP)
    for i in range(int(W/4)):
        for j in range(int(D/4)): cx, cy = -x+W*(i+.5)/int(W/4), -y+D*(j+.5)/int(D/4); m.block(cx-.6, cy-.3, H-.06, cx+.6, cy+.3, H-.01, LAMP, bottom=True)
def part(m, x0, y0, x1, y1, H, mat, doors=(), glass=False):
    """Partition along an axis; doors = distances from start (1 m wide, 2.2 m high)."""
    ax = abs(x1-x0) > abs(y1-y0); L = (x1-x0) if ax else (y1-y0); cuts = [0]
    for d in sorted(doors): cuts += [d-.55, d+.55]
    cuts.append(L); t = .08; B_ = lambda a, b, z0, z1, mt, c=True: m.block(*((x0+a, y0-t, z0, x0+b, y0+t, z1) if ax else (x0-t, y0+a, z0, x0+t, y0+b, z1)), mt, bottom=z0 > 0, col=c)
    for a, b in zip(cuts[::2], cuts[1::2]):
        if b-a < .02: continue
        if glass: B_(a, b, 0, 1.0, mat); B_(a, b, 1.0, 2.2, Mat("glass", (210, 226, 230), 3, (120, 130, 140))); B_(a, b, 2.2, H, mat)
        else: B_(a, b, 0, H, mat)
    for d in doors: B_(d-.55, d+.55, 2.2, H, mat); B_(d-.62, d-.55, 0, 2.26, WAL, False); B_(d+.55, d+.62, 0, 2.26, WAL, False)
def R_(m, x, y, r):  # rotated block helper: r in quarter turns
    def b(x0, y0, z0, x1, y1, z1, mat, col=False, bottom=True):
        c = {0: (x0, y0, x1, y1), 1: (-y1, x0, -y0, x1), 2: (-x1, -y1, -x0, -y0), 3: (y0, -x1, y1, -x0)}[r % 4]; m.block(x+c[0], y+c[1], z0, x+c[2], y+c[3], z1, mat, bottom=bottom and z0 > .01, col=col)
    return b
def chair(m, x, y, r=0, c=BLK): b = R_(m, x, y, r); b(-.24, -.24, .42, .24, .24, .5, c); b(-.24, .18, .5, .24, .25, 1.0, c); [b(a-.02, d-.02, 0, a+.02, d+.02, .42, METAL) for a in (-.2, .2) for d in (-.2, .2)]
def desk(m, x, y, r=0, t=OAK): b = R_(m, x, y, r); b(-.8, -.4, .7, .8, .4, .75, t, True); b(-.78, -.38, 0, -.4, .38, .7, t); b(.72, -.38, 0, .78, .38, .7, t); b(-.3, -.05, .98-.12, .3, 0, 1.22, BLK); b(-.05, -.02, .75, .05, .04, .9, BLK); b(-.25, .12, .75, .25, .27, .77, BLK); b(.4, .0, .75, .62, .3, .8, TOP); chair(m, *[(x, y+.75), (x-.75, y), (x, y-.75), (x+.75, y)][r % 4], r)
def counter(m, x0, y0, x1, y1, t=OAK, glass=False): m.block(x0, y0, 0, x1, y1, 1.05, t, col=True); m.block(x0-.08, y0-.08, 1.05, x1+.08, y1+.08, 1.11, TOP, bottom=True); glass and m.block(x0, (y0+y1)/2-.02, 1.11, x1, (y0+y1)/2+.02, 2.2, Mat("glass", (210, 228, 232), 3, (110, 120, 130)))
def shelf(m, x, y, L=3, r=0, goods=True):
    b = R_(m, x, y, r); b(-L/2, -.05, 0, L/2, .05, 1.8, METAL, True); rnd = seed(m)
    for z in (.15, .7, 1.25):
        b(-L/2, -.45, z, L/2, .45, z+.04, WHITE)
        for i in range(int(L/.42) if goods else 0):
            for s in (-1, 1): h = rnd.uniform(.2, .4); u = -L/2+.22+i*.42; b(u-.15, s*.25-.12, z+.04, u+.15, s*.25+.12, z+.04+h, Mat("white", rnd.choice(((206, 60, 48), (58, 128, 190), (240, 196, 60), (84, 158, 92), (236, 236, 230), (190, 110, 170))), 1))
def cabinet(m, x, y, r=0, t=OAK, w=.9, h=2.0): b = R_(m, x, y, r); b(-w/2, -.22, 0, w/2, .22, h, t, True); b(-.01, -.235, .08, .01, -.22, h-.06, BLK); b(-.08, -.26, h*.5, -.05, -.22, h*.5+.15, METAL); b(.05, -.26, h*.5, .08, -.22, h*.5+.15, METAL)
def sofa(m, x, y, r=0, c=CLOTH(120, 134, 150), w=2.0): b = R_(m, x, y, r); b(-w/2, -.42, .12, w/2, .42, .42, c, True); b(-w/2, .22, .42, w/2, .45, .85, c); [b(s-.09, -.42, .12, s+.09, .42, .62, c) for s in (-w/2, w/2)]
def bed(m, x, y, r=0, hosp=False): b = R_(m, x, y, r); b(-.5, -1, .3, .5, 1, .55, TOP, True); b(-.52, -1.02, .55, .52, .35, .6, CLOTH(110, 160, 190) if hosp else CLOTH(170, 90, 80)); b(-.35, .55, .55, .35, .95, .68, WHITE); b(-.5, 1, 0, .5, 1.06, 1.0, METAL if hosp else WAL); b(-.5, -1.06, 0, .5, -1, .7, METAL if hosp else WAL)
def plant(m, x, y): m.cyl(WORLD, x, y, .2, .26, 0, .45, 8*max(1, m.detail), Mat("tile", (196, 110, 80), 1)); [m.tri((x, y, .4), (x+.5*a+.1*b_, y+.5*b_-.1*a, 1.2), (x+.5*a-.1*b_, y+.5*b_+.1*a, 1.2), GREEN) or m.tri((x, y, .4), (x+.5*a-.1*b_, y+.5*b_+.1*a, 1.2), (x+.5*a+.1*b_, y+.5*b_-.1*a, 1.2), GREEN) for a, b_ in ((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, -.7))]
def bars(m, x0, x1, y, H):
    for i in range(int((x1-x0)/.16)): m.block(x0+i*.16-.012, y-.012, 0, x0+i*.16+.012, y+.012, H, BLK)
    m.block(x0, y-.03, 1.1, x1, y+.03, 1.18, BLK, bottom=True); m.col(x0, y-.05, 0, x1, y+.05, H)
def lift(m, x, y): F = wall_frame(x, y, 0, "S"); m.box(F, 0, 0, 0, 1.8, 2.5, .08, METAL, "bd"); m.box(F, .2, 0, .08, .88, 2.25, .1, Mat("metal", (206, 210, 214), 1), "bd"); m.box(F, .92, 0, .08, 1.6, 2.25, .1, Mat("metal", (206, 210, 214), 1), "bd"); m.box(F, 1.66, 1.1, .08, 1.74, 1.3, .1, G_COLD, "b")
def stairs(m, x, y, H, w=1.6): n = int(H/.17); [m.block(x, y+i*.28, 0, x+w, y+(i+1)*.28, (i+1)*H/n, CONC, col=i % 2 == 0) for i in range(n)]; rail_bars(m, Frame((x, y, 0), (0, .28*n/((.28*n)**2+H*H)**.5, H/((.28*n)**2+H*H)**.5), (0, 0, 1), (-1, 0, 0)), 0, ((.28*n)**2+H*H)**.5, .1, .95, 0, BLK, .5)
P_ = Mat("tile", (206, 200, 190), 2.4)
@asset("int_police", N, "Police station: reception, offices, briefing, cells", "Russian police department architecture; interior")
def _(m):
    W, D, H = 24, 16, 3.2; w = P(226, 230, 228); shell(m, W, D, H, w, P_, P(96, 124, 160)); part(m, -12, 1, 12, 1, H, w, (4, 11.4, 19)); part(m, -4, 1, -4, 8, H, w); part(m, 4, 1, 4, 8, H, w, (3.5,)); part(m, -6, -8, -6, 1, H, w, (5,), True); part(m, 6, -8, 6, 1, H, w, (5,), True)
    counter(m, -3.6, -2, 3.6, -1.3, WAL, True); board(m, "ПОЛИЦИЯ", 0, .92, 2.35, 4); [chair(m, x, -.4, 0) for x in (-1.5, 1.5)]; [chair(m, -5.6, -7+i*.7, 1, BLUE) for i in range(5)]; [chair(m, 5.6, -7+i*.7, 3, BLUE) for i in range(5)]; plant(m, -5.4, .4); plant(m, 5.4, .4)
    for x in (-10.4, -7.8): [desk(m, x, y, 0) for y in (-6, -3)]
    for x in (7.8, 10.4): [desk(m, x, y, 0) for y in (-6, -3)]
    [cabinet(m, -11.4+i, .65) for i in range(3)]; [cabinet(m, 9.4+i, .65) for i in range(3)]
    for i in range(3): x = -12+i*2.66; bars(m, x, x+2.66, 4.4, H); i and part(m, x, 4.4, x, 8, H, w); bed(m, x+1.9, 6.8)
    m.block(-1.5, 3, .72, 1.5, 5.6, .78, WAL, bottom=True, col=True); m.block(-.3, 3.8, 0, .3, 4.8, .72, WAL); [chair(m, x, y, r) for x, r in ((-2, 1), (2, 3)) for y in (3.5, 4.3, 5.1)]; m.block(-1.5, 7.9, 1.0, 1.5, 7.98, 2.6, WHITE, bottom=True); [cabinet(m, 4.8+i*.95, 7.7, 0, Mat("metal", (120, 140, 150), 1)) for i in range(7)]
@asset("int_bank", N, "Volvya Bank hall: tellers, ATMs, manager, vault", "banks; interior")
def _(m):
    W, D, H = 20, 14, 4; w = P(236, 232, 222); shell(m, W, D, H, w, Mat("stone", (236, 230, 220), 2.4), Mat("planks", (150, 108, 76), 2)); part(m, -10, 3, 10, 3, H, w, (3, 17)); part(m, 5, -7, 5, 3, H, w, (4,), True); part(m, 2, 3, 2, 7, H, w); [counter(m, -8+i*2.6, 0, -5.7+i*2.6, .7, Mat("metal", (52, 122, 90), 2), True) for i in range(4)]; [chair(m, -6.8+i*2.6, 1.4) for i in range(4)]; board(m, "VOLVYA BANK", -3, 2.92, 2.8, 6)
    for i in range(3): F = Frame((-10, -5+i*1.4, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); m.box(F, 0, 0, 0, .9, 1.9, .6, GREEN, "bd"); m.fit(F, .2, 1.1, .7, 1.5, .61, SCR); m.box(F, .2, .9, .6, .7, .95, .75, METAL, "b"); m.col(-10, -5+i*1.4, 0, -9.4, -4.1+i*1.4, 1.9)
    sofa(m, -2.5, -4.5, 2); sofa(m, 1, -4.5, 2); m.block(-1.2, -3.8, 0, -.2, -3.2, .42, OAK, col=True); plant(m, -4.4, -4.6); desk(m, 7.5, -4, 0, WAL); cabinet(m, 9, 2.6); plant(m, 9.4, -6.3); m.cyl(wall_frame(6, 6.95, 1.5, "S"), 0, 0, 1.2, 1.1, 0, .35, 16*max(1, m.detail), METAL); m.cyl(wall_frame(6, 6.95, 1.5, "S"), 0, 0, .35, .35, .35, .5, 8, YEL); [cabinet(m, -9.3+i, 6.7, 0, METAL) for i in range(9)]
@asset("int_hosp", N, "Hospital: reception, ward, surgery, corridor, lift", "Russian urban hospital architecture; interior")
def _(m):
    W, D, H = 28, 16, 3.2; w = P(238, 244, 242); shell(m, W, D, H, w, Mat("tile", (222, 232, 230), 2.4), Mat("tile", (140, 196, 184), 1.6), "SN"); part(m, -14, -1.2, -4, -1.2, H, w, (5,), True); part(m, 4, -1.2, 14, -1.2, H, w, (5,), True); part(m, -14, 1.6, 14, 1.6, H, w, (4, 14, 24)); part(m, -4, -8, -4, -1.2, H, w); part(m, 4, -8, 4, -1.2, H, w); part(m, -5, 1.6, -5, 8, H, w); part(m, 5, 1.6, 5, 8, H, w)
    counter(m, -2.4, -3.2, 2.4, -2.5, TOP); board(m, "БОЛЬНИЦА", 0, 1.5, 2.4, 3.6); [chair(m, -3.6, -7.2+i*.7, 1, GREEN) for i in range(5)]; [bed(m, x, -6.4, 2, True) for x in (-12.8, -10.6, -8.4, -6.2, 6.2, 8.4, 10.6, 12.8)]; [bed(m, x, 6.6, 0, True) for x in (-12.8, -10.6, -8.4, -6.4)]; [m.block(x-.2, -7.6, 0, x+.2, -7.2, .7, WHITE) for x in (-11.7, -7.3, 7.3, 11.7)]
    m.block(-.4, 3.8, .8, .4, 5.8, .95, GREEN, bottom=True, col=True); m.block(-.15, 4.5, 0, .15, 5.1, .8, METAL); m.beam((0, 4.8, H), (0, 4.8, 2.4), .04, METAL); m.cyl(WORLD, 0, 4.8, .5, .3, 2.25, 2.45, 12, LAMP, bottom=True); [cabinet(m, -4+i, 7.7, 0, TOP) for i in range(3)]; desk(m, 8, 4.4); desk(m, 11.4, 4.4); [cabinet(m, 6+i, 7.7, 0, TOP) for i in range(7)]; lift(m, 12, 1.5)
@asset("int_shop", N, "Polar Market sales floor", "supermarkets; interior")
def _(m):
    shell(m, 22, 16, 4, P(238, 240, 240), Mat("tile", (230, 230, 226), 2.4), None, "S"); [shelf(m, x, y, 5) for x in (-6, .5, 7) for y in (-1.5, 1, 3.5)]; [m.block(-10+i*2.4, 7, 0, -7.7+i*2.4, 7.9, 2.1, BLUE, col=True) or m.fit(wall_frame(-9.9+i*2.4, 7, .2, "S"), 0, 0, 2.1, 1.75, .01, G_COLD) for i in range(8)]
    for x in (-8, -5, -2): counter(m, x, -6, x+.8, -3.6, Mat("metal", (40, 104, 170), 2)); chair(m, x+1.4, -4.6, 3); m.block(x+.2, -5, 1.1, x+.6, -4.7, 1.45, BLK)
    board(m, "POLAR MARKET", 0, 7.0, 2.7, 9); [m.block(4+i*2, -6.4, 0, 5.6+i*2, -5.4, .9, OAK, col=True) for i in range(3)]
@asset("int_flat", N, "Two-room apartment: hall, kitchen, living room, bedroom, bath", "Russian residential architecture; interior")
def _(m):
    W, D, H = 11, 9, 2.7; w = P(232, 216, 188); shell(m, W, D, H, w, Mat("planks", (196, 146, 100), 1.8), None, "SN"); part(m, -5.5, 0, 5.5, 0, H, w, (2.4, 8.6)); part(m, 1, 0, 1, 4.5, H, w, (1,)); part(m, -2, -4.5, -2, 0, H, w, (2.6,)); part(m, 2.2, -4.5, 2.2, 0, H, w, (3.4,)); sofa(m, -2.6, 3.6, 0, CLOTH(150, 80, 70), 2.4); m.block(-5.4, 1.2, 0, -5, 3.4, .5, WAL, col=True); m.block(-5.35, 1.6, .55, -5.28, 3.0, 1.35, BLK, bottom=True); m.block(-3.4, 1.4, .02, -.6, 3.0, .04, CLOTH(170, 60, 54)); m.block(-2.6, 1.8, 0, -1.4, 2.5, .42, OAK, col=True); cabinet(m, .6, 3.9, 0, WAL, .8); bed(m, 4, 3.3); bed(m, 5, 3.3); cabinet(m, 1.8, 4.2, 0, OAK, 1.3)
    m.block(-5.5, -4.4, 0, -2.2, -3.8, .88, OAK, TOP, col=True); m.block(-5.5, -4.45, 1.5, -3.2, -4.1, 2.2, OAK, bottom=True); m.block(-5.45, -3.7, 0, -4.85, -3.1, 1.9, WHITE, col=True); m.block(-4.4, -2.2, .7, -3.2, -1.2, .75, OAK, bottom=True, col=True); m.block(-3.9, -1.8, 0, -3.7, -1.6, .7, OAK); chair(m, -4.8, -1.7, 1); chair(m, -2.8, -1.7, 3); m.block(3.8, -4.4, 0, 5.5, -3.6, .55, WHITE, col=True); m.block(2.4, -2.2, 0, 2.9, -1.6, .8, WHITE, col=True); m.block(4.9, -1.2, 0, 5.5, -.8, .42, WHITE, col=True); m.block(5.2, -1.2, .42, 5.5, -.8, .85, WHITE); cabinet(m, 1.8, -.6, 1, WAL)
@asset("int_admin", N, "City administration: lobby, stair, offices, meeting room", "Russian municipal government buildings; interior")
def _(m):
    W, D, H = 26, 18, 4; w = P(236, 220, 180); shell(m, W, D, H, w, Mat("stone", (226, 214, 196), 2.4), WAL, "SN"); part(m, -5, -9, -5, 9, H, w, (4, 13)); part(m, 5, -9, 5, 9, H, w, (4, 13)); part(m, -13, 0, -5, 0, H, w); part(m, 5, 0, 13, 0, H, w); counter(m, -2.2, -2.6, 2.2, -1.9, WAL); stairs(m, -.8, 1.6, 4, 1.6); board(m, "АДМИНИСТРАЦИЯ", 0, 8.95, 3.2, 5); [m.cyl(WORLD, x, y, .32, .28, 0, H, 10*max(1, m.detail), P(250, 244, 230), cap=False) or m.col(x-.3, y-.3, 0, x+.3, y+.3, H) for x in (-3.6, 3.6) for y in (-6, 0, 6)]; sofa(m, -4.4, -7, 1); sofa(m, 4.4, -7, 3); plant(m, -4.4, 8.4); plant(m, 4.4, 8.4); m.block(-1, -9, .01, 1, -2.8, .03, CLOTH(160, 40, 44))
    [desk(m, x, y, 0, WAL) for x in (-11, -7.6) for y in (-6.5, -3)]; [cabinet(m, -12.4+i, 8.7) for i in range(6)]; desk(m, -9, 5, 0, WAL); m.block(7, 2.5, .72, 11, 6.5, .78, WAL, bottom=True, col=True); m.block(8.6, 3.6, 0, 9.4, 5.4, .72, WAL); [chair(m, 7.6+i, 7, 0) for i in range(4)]; [chair(m, 7.6+i, 2, 2) for i in range(4)]; [desk(m, x, y, 0, WAL) for x in (7.6, 11) for y in (-6.5, -3)]; lift(m, 2.6, 8.9)
@asset("int_auto", N, "Volvya Motors showroom floor", "Russian car dealership architecture; interior")
def _(m): shell(m, 26, 18, 5, P(60, 62, 66), Mat("tile", (222, 222, 220), 3), None, "S"); [m.cyl(WORLD, x, y, 3, 3, 0, .25, 24*max(1, m.detail), BLK) or m.cyl(WORLD, x, y, 2.9, 2.9, .25, .26, 24*max(1, m.detail), TOP) or m.col(x-2.1, y-2.1, 0, x+2.1, y+2.1, .25) for x, y in ((-7.5, -2.5), (0, 1), (7.5, -2.5))]; part(m, -13, 5, 13, 5, 5, P(236, 236, 234), (5, 13, 21), True); [desk(m, x, 7.2, 2) for x in (-10, -5, 5, 10)]; counter(m, -2, 3.2, 2, 3.9, WAL); board(m, "VOLVYA MOTORS", 0, 4.9, 3.4, 9); sofa(m, -11.8, 2, 1); sofa(m, 11.8, 2, 3); plant(m, -12, 4.2); plant(m, 12, 4.2)
@asset("int_rail", N, "Railway station hall: ticket desks, benches, kiosk", "Russian railway station architecture; interior")
def _(m): shell(m, 30, 16, 6, P(240, 214, 176), Mat("stone", (220, 208, 190), 2.4), ST(180, 150, 120), "SN"); [m.cyl(WORLD, x, y, .4, .34, 0, 6, 12*max(1, m.detail), ST(240, 230, 210), cap=False) or m.col(x-.4, y-.4, 0, x+.4, y+.4, 6) for x in (-9, -3, 3, 9) for y in (-3.4, 3.4)]; [counter(m, -14+i*2.4, 5.6, -11.8+i*2.4, 6.3, WAL, True) for i in range(5)]; [chair(m, -12.9+i*2.4, 7) for i in range(5)]; board(m, "ВОКЗАЛ", 0, 7.9, 4.2, 8); [(m.block(x-.4, y-1.6, .4, x+.4, y+1.6, .47, OAK, bottom=True, col=True), m.block(x-.04, y-1.6, .47, x+.04, y+1.6, .95, OAK), [m.block(x-.3, y+q, 0, x+.3, y+q+.08, .4, BLK) for q in (-1.4, 1.3)]) for x in (-6, 0, 6) for y in (-1.6, 2)]; shelf(m, 11, 4.8, 4); counter(m, 9, 2.4, 13, 3, WAL); m.block(-3, 7.6, 2.4, 3, 7.9, 4, BLK, bottom=True); m.fit(wall_frame(-2.9, 7.6, 2.5, "S"), 0, 0, 5.8, 1.4, .01, SCR)
