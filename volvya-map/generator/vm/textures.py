"""Procedural, seamless texture set. Everything is synthesised here - no photos,
no game textures. Tintable textures are near white; colour comes from the material."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = 512
rng = np.random.default_rng(7)

def noise(oct=5, base=4, s=S, seed=0, pers=.55):
    r = np.random.default_rng(seed); out = np.zeros((s, s)); amp = 1; tot = 0
    for o in range(oct):
        n = base*2**o
        if n > s: break
        g = r.random((n, n)); x = np.arange(s)*n/s; i = x.astype(int); f = x-i; f = f*f*(3-2*f); j = (i+1) % n
        a = g[np.ix_(i, i)]*(1-f)[None]+g[np.ix_(i, j)]*f[None]; b = g[np.ix_(j, i)]*(1-f)[None]+g[np.ix_(j, j)]*f[None]
        out += amp*(a*(1-f)[:, None]+b*f[:, None]); tot += amp; amp *= pers
    return out/tot

def shade(h, base, c=1.0):
    return (np.asarray(base, float)[None, None]*(1+c*(h-.5))[..., None]).clip(0, 255).astype(np.uint8)
def grid(nx, ny, wx, wy, off=0):
    """Mask of joints: nx x ny cells, joint width in px; off = running bond."""
    y, x = np.mgrid[0:S, 0:S]; row = (y*ny//S); xx = (x+(row % 2)*off*S/nx) % (S/nx); yy = y % (S/ny)
    return (xx < wx) | (yy < wy), row, ((x+(row % 2)*off*S/nx)//(S/nx)).astype(int) % nx
def streaks(seed):  # vertical rain dirt
    r = np.random.default_rng(seed); a = noise(4, 16, seed=seed)[0]; return np.tile(a, (S, 1))*np.linspace(1, .55, S)[:, None]

T, H = {}, {}      # name -> image, name -> height
def put(n, img, h=None): T[n] = img; H[n] = h if h is not None else img[..., :3].mean(2)/255

def walls():
    n = noise(6, 8, seed=1); st = streaks(2)
    j, r, c = grid(1, 1, 7, 7); h = np.where(j, .1, .75+.2*n)
    put("panel", shade(n*.35+st*.25+.2, (236, 234, 228), .55)*1, h); T["panel"][j] = (118, 116, 112)
    j, r, c = grid(8, 20, 4, 4, .5); v = np.random.default_rng(3).random((20, 8))[r, c]
    put("brick", shade(v*.6+n*.4, (232, 226, 220), .55), np.where(j, .1, .8)); T["brick"][j] = (176, 172, 165)
    put("plaster", shade(n*.5+st*.3+.1, (240, 238, 232), .30), n)
    put("concrete", shade(noise(7, 4, seed=5), (170, 168, 163), .55), noise(7, 8, seed=5))
    j, r, c = grid(4, 4, 3, 3); v = np.random.default_rng(6).random((4, 4))[r, c]
    put("stone", shade(v*.25+noise(7, 6, seed=8)*.75, (222, 216, 206), .45), np.where(j, 0, .8)); T["stone"][j] = (130, 126, 120)
    j, r, c = grid(16, 16, 3, 3); v = np.random.default_rng(9).random((16, 16))[r, c]
    put("tile", shade(v, (238, 240, 240), .16), np.where(j, 0, .9)); T["tile"][j] = (186, 188, 188)
    x = np.arange(S); cor = (.5+.5*np.sin(x*2*np.pi*16/S))[None].repeat(S, 0)
    put("corrug", shade(cor*.8+n*.2, (222, 226, 230), .5), cor)
    j, r, c = grid(1, 8, 0, 6); v = np.random.default_rng(11).random((8, 1))[r, c]; gr = noise(6, 4, seed=12); gr = np.repeat(gr[:, ::8], 8, 1)[:S, :S]
    put("planks", shade(v*.4+gr*.6, (226, 214, 196), .75), np.where(j, 0, .8)); T["planks"][j] = (84, 74, 62)
    y = (np.arange(S) % (S/8))/(S/8); lg = np.sin(y*np.pi)[:, None].repeat(S, 1)
    put("logs", shade(lg*.75+gr*.25, (190, 146, 98), 1.0), lg)
    put("metal", shade(noise(4, 4, seed=13), (196, 200, 204), .16)); put("white", shade(noise(3, 4, seed=14), (244, 244, 242), .06))

def roofs():
    n = noise(7, 6, seed=20); put("bitumen", shade(n, (92, 92, 94), .55), n)
    x = np.arange(S); s = ((x % 128) < 9)[None].repeat(S, 0); m = shade(noise(4, 4, seed=21), (214, 216, 218), .25); m[s] = m[s]*.62
    put("seam", m, s*1.0)
    y, x = np.mgrid[0:S, 0:S]; row = y//64; t = np.sin(((x+0) % 64)/64*np.pi)*.6+((y % 64)/64)*.4
    put("rtile", shade(t*.8+n*.2, (214, 208, 204), .9), t)

def ground():
    n, f = noise(8, 6, seed=30), noise(3, 128, seed=31); a = n*.45+f*.55
    put("asphalt", shade(a, (84, 85, 88), .75), a)
    r = shade(a, (74, 75, 78), .7); w = np.abs(noise(4, 4, seed=32)-.5) < .006; r[w] = r[w]*.6; put("asphalt_old", r, a)
    j, ro, c = grid(8, 16, 3, 3, .5); v = np.random.default_rng(33).random((16, 8))[ro, c]
    put("paving", shade(v*.45+f*.55, (164, 158, 150), .4), np.where(j, 0, .8)); T["paving"][j] = (98, 94, 88)
    j, ro, c = grid(10, 10, 5, 5, .5); v = np.random.default_rng(34).random((10, 10))[ro, c]
    put("cobble", shade(v*.6+n*.4, (128, 124, 120), .7), np.where(j, 0, .8)); T["cobble"][j] = (66, 62, 58)
    g = noise(8, 8, seed=35, pers=.8); im = shade(g, (92, 112, 54), 1.15); d = noise(4, 4, seed=36)
    im = (im*(1-.35*(d > .56)[..., None])+np.array((128, 118, 70))*.35*(d > .56)[..., None]).astype(np.uint8); put("grass", im, g)
    put("forest", shade(noise(8, 8, seed=37, pers=.85), (74, 78, 44), 1.3)); put("dirt", shade(noise(8, 6, seed=38, pers=.75), (126, 104, 78), .85))
    put("rock", shade(noise(8, 3, seed=39, pers=.75), (128, 124, 118), 1.3)); put("sand", shade(noise(8, 16, seed=40, pers=.8), (190, 172, 134), .4))
    put("gravel", shade(noise(5, 32, seed=41, pers=.9), (138, 132, 124), 1.3))
    w = noise(6, 4, seed=42); im = shade(w, (46, 82, 94), .8); put("water", np.dstack([im, np.full((S, S), 205, np.uint8)]), w)
    # road: u across 16 m, v along 16 m
    r = Image.fromarray(shade(a, (78, 79, 82), .7)); d = ImageDraw.Draw(r); W = (226, 226, 220); m = S/16
    d.rectangle([S/2-.24*m, 0, S/2-.09*m, S], fill=W); d.rectangle([S/2+.09*m, 0, S/2+.24*m, S], fill=W)
    for s in (4.4, 11.6): d.rectangle([s*m-.08*m, 0, s*m+.08*m, 6*m], fill=W); d.rectangle([s*m-.08*m, 8*m, s*m+.08*m, 14*m], fill=W)
    for s in (.5, 15.5): d.rectangle([s*m-.07*m, 0, s*m+.07*m, S], fill=W)
    put("road4", np.asarray(r.filter(ImageFilter.GaussianBlur(.6))))
    r = Image.fromarray(shade(a, (78, 79, 82), .7)); d = ImageDraw.Draw(r)
    for k in range(8): d.rectangle([k*64+14, 0, k*64+46, S], fill=(228, 226, 214))
    put("zebra", np.asarray(r))
    x = noise(4, 32, seed=44); im = shade(x, (120, 116, 110), 1.0); y = np.arange(S) % 64 < 26; im[y, 60:452] = (im[y, 60:452]*.2+np.array((104, 96, 88))*.8).astype(np.uint8)
    for q in (126, 368): im[:, q:q+18] = (156, 150, 146)
    put("rail", im)

def glass():
    y, x = np.mgrid[0:S, 0:S]/S; n = noise(3, 3, seed=50)
    sky = np.array((118, 146, 168))[None, None]*(1.12-.62*y[..., None])*(.86+.28*n[..., None]); put("glass", sky.clip(0, 255).astype(np.uint8))
    c = sky*.62+np.array((52, 48, 44)); cu = (.5+.5*np.sin(x*60))*((x < .24) | (x > .76)); c = c*(1-.55*cu[..., None])+np.array((206, 196, 178))*.5*cu[..., None]
    put("glass_c", c.clip(0, 255).astype(np.uint8))
    def cell(name, wall, deco):
        im = Image.fromarray(T[wall].copy()); d = ImageDraw.Draw(im)
        for i in range(4):
            for k in range(4):
                X, Y = i*128, k*128; g = 46+int(30*((i*3+k*5) % 4)/3); deco(d, X, Y, (g, g+18, g+32))
        put(name, np.asarray(im))
    cell("cell_win", "plaster", lambda d, X, Y, g: (d.rectangle([X+26, Y+30, X+102, Y+100], fill=(236, 236, 232)), d.rectangle([X+30, Y+34, X+74, Y+96], fill=g), d.rectangle([X+79, Y+34, X+98, Y+96], fill=g)))
    cell("cell_glass", "white", lambda d, X, Y, g: d.rectangle([X+3, Y+3, X+124, Y+112], fill=(g[0]+34, g[1]+44, g[2]+54)))
    cell("cell_ind", "corrug", lambda d, X, Y, g: d.rectangle([X+10, Y+26, X+118, Y+62], fill=g))

def foliage():
    def canopy(name, col, dens, shape, seed, trunk):
        r = np.random.default_rng(seed); im = Image.new("RGBA", (S, S), tuple(int(c*.55) for c in col)+(0,)); d = ImageDraw.Draw(im)
        d.rectangle([S/2-trunk[1], S*trunk[2], S/2+trunk[1], S], fill=trunk[0]+(255,))
        for _ in range(26):   # branches
            y = r.uniform(trunk[2], .8); w = shape(y)*.8
            d.line([S/2, y*S+18, S/2+r.uniform(-w, w)*S, y*S-20*r.random()], fill=trunk[0]+(255,), width=3)
        for k in range(dens):
            y = r.random(); w = shape(y)
            if w <= 0: continue
            x = .5+w*np.clip(r.normal(0, .52), -1, 1); s = r.uniform(5, 13); l = .55+.6*(1-y)*r.uniform(.6, 1.2)+.12*r.random()
            c = tuple(int(min(255, q*l)) for q in col); a = r.uniform(0, 3.1); px, py = x*S, y*S; dx, dy = np.cos(a)*s, np.sin(a)*s*.7
            d.polygon([(px-dx, py-dy), (px+dy*.6, py-dx*.6), (px+dx, py+dy), (px-dy*.6, py+dx*.6)], fill=c+(255,))
        put(name, np.asarray(im))
    canopy("t_birch", (126, 146, 62), 3000, lambda y: .36*np.sin(np.clip((y-.03)/.78, 0, 1)*np.pi)**.6 if y < .81 else 0, 60, ((222, 218, 208), 7, .15))
    canopy("t_spruce", (52, 82, 52), 5200, lambda y: (.03+.40*y)*(.72+.28*((y*13) % 1)) if y < .93 else 0, 61, ((84, 66, 50), 8, .10))
    canopy("t_pine", (74, 104, 58), 2400, lambda y: .34*np.sin(np.clip(y/.52, 0, 1)*np.pi)**.5 if y < .52 else 0, 62, ((156, 100, 62), 9, .10))
    canopy("t_poplar", (92, 122, 52), 3800, lambda y: .19*np.sin(np.clip((y-.01)/.88, 0, 1)*np.pi)**.45 if y < .89 else 0, 63, ((110, 98, 82), 9, .2))
    canopy("t_maple", (188, 116, 42), 3400, lambda y: .44*np.sin(np.clip((y-.04)/.74, 0, 1)*np.pi)**.5 if y < .78 else 0, 64, ((92, 76, 60), 10, .25))
    canopy("t_bush", (82, 112, 50), 2600, lambda y: .46*np.sin(np.clip((y-.1)/1.1, 0, 1)*np.pi)**.5 if y > .1 else 0, 65, ((86, 70, 52), 4, .6))
    canopy("t_reed", (150, 146, 78), 1800, lambda y: .44, 66, ((130, 120, 70), 2, .3))

BRANDS = ["VOLVYA BANK|2f7d5b|ffffff", "NORDMART|c6362c|fff2d8", "POLAR MARKET|1d6fb8|ffffff", "VOLVYA MOTORS|15181d|e8b23a", "NORTHLINE AUTO|274b7a|dfe9f2",
 "ARCTIC FUEL|0c8fa6|ffffff", "NOVA MEDICAL|ffffff|1b9a6c", "VOLT ELECTRONICS|f2c21a|1a1a1a", "URBAN FASHION|1c1c1e|f3e9dc", "POLAR EXPRESS|d9541e|ffffff",
 "NORTHSTAR HOTEL|33224e|f0d48a", "VOLVYA BUSINESS PLAZA|2a333c|cfd8df", "ПЕКАРНЯ КОЛОС|8a4f22|ffe9bf", "КОФЕ ТОЧКА|3b2a22|f4c98a", "БУРГЕР ДВОР|b3221e|ffd23f", "СТОЛОВАЯ №7|e9e2cf|a02c22",
 "АПТЕКА ЗДРАВ|ffffff|178a45", "ТЦ СЕВЕРНЫЙ|22527c|ffffff", "МЕБЕЛЬ УЮТ|6b4a34|f6ead8", "МОТО СТАН|202225|ef6a26", "ШИНЫ И ДИСКИ|2b2f33|f5d32e", "КИНО АВРОРА|4a1230|ffb7a8", "ПРОДУКТЫ|2e7a34|ffffff", "РЫНОК|a8321f|ffffff",
 "АДМИНИСТРАЦИЯ|3a3a3c|e8dcc0", "ПОЛИЦИЯ|1f3f86|ffffff", "СУД|44403c|e8dcc0", "ПОЖАРНАЯ ЧАСТЬ|a81e1e|ffffff", "БОЛЬНИЦА|ffffff|c02323", "СКОРАЯ ПОМОЩЬ|ffffff|c02323", "ШКОЛА №12|e8e2d4|2a4f86", "УНИВЕРСИТЕТ|3c2c24|ecd9a6",
 "БИБЛИОТЕКА|46382c|f0e2c4", "МУЗЕЙ|38342e|e7cf96", "АВТОШКОЛА|1b5aa0|ffffff", "МОИ УСЛУГИ|c9472f|ffffff", "ВОЕННАЯ ЧАСТЬ|3c4a30|e6ddb4", "ВОКЗАЛ|2d3c50|ffffff", "АЭРОПОРТ ВОЛВЯ|14324f|ffffff", "АВТОВОКЗАЛ|1d5c4a|ffffff",
 "МЕТРО|b8202a|ffffff", "ЗАВОД ВОЛМАШ|39424b|e9c04a", "ХЛЕБОЗАВОД|a3642a|fff0cf", "СКЛАД 24|2f3840|ffb224", "ТЕРМИНАЛ КАРГО|21485e|ffffff", "ТЕХОСМОТР|2c5e8c|ffffff", "ДОМ КУЛЬТУРЫ|6b2f2a|f3dfb4", "ОБЩЕЖИТИЕ|5a6470|ffffff"]
IDX = {b.split("|")[0]: i for i, b in enumerate(BRANDS)}

def sign(brand):
    """(texture, uv rectangle) of a brand board. 8 boards (1024x128) per atlas."""
    i = IDX[brand]; return f"signs{i//8}", (0, (i % 8)/8+.002, 1, (i % 8+1)/8-.002)

def signs():
    hx = lambda s: tuple(int(s[i:i+2], 16) for i in (0, 2, 4)); F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    for a in range((len(BRANDS)+7)//8):
        im = Image.new("RGB", (1024, 1024)); d = ImageDraw.Draw(im)
        for k, b in enumerate(BRANDS[a*8:a*8+8]):
            t, bg, fg = b.split("|"); y = k*128; bg, fg = hx(bg), hx(fg); d.rectangle([0, y, 1024, y+127], fill=bg)
            i = a*8+k; cx, cy = 74, y+64                         # own geometric mark per brand
            [lambda: d.ellipse([cx-40, cy-40, cx+40, cy+40], outline=fg, width=12), lambda: d.polygon([(cx-42, cy+34), (cx, cy-42), (cx+42, cy+34)], fill=fg),
             lambda: (d.rectangle([cx-38, cy-38, cx+38, cy+38], fill=fg), d.rectangle([cx-10, cy-38, cx+10, cy+38], fill=bg)), lambda: d.polygon([(cx, cy-44), (cx+44, cy), (cx, cy+44), (cx-44, cy)], fill=fg),
             lambda: [d.polygon([(cx-44+q, cy+36), (cx-20+q, cy+36), (cx+6+q, cy-36), (cx-18+q, cy-36)], fill=fg) for q in (0, 36)],
             lambda: (d.rectangle([cx-12, cy-42, cx+12, cy+42], fill=fg), d.rectangle([cx-42, cy-12, cx+42, cy+12], fill=fg)), lambda: (d.pieslice([cx-42, cy-42, cx+42, cy+42], 200, 340, fill=fg), d.rectangle([cx-42, cy+6, cx+42, cy+22], fill=fg))][
             5 if any(q in t for q in ("MEDIC", "АПТЕК", "БОЛЬН", "СКОРАЯ")) else (i*3) % 5 if i % 7 else 6]()
            s = 76
            while d.textlength(t, ImageFont.truetype(F, s)) > 850: s -= 2
            d.text((150+(850-d.textlength(t, ImageFont.truetype(F, s)))/2, y+64), t, font=ImageFont.truetype(F, s), fill=fg, anchor="lm")
        put(f"signs{a}", np.asarray(im))
    # street graphics atlas 4x4 : road signs, posters, clock, screens
    im = Image.new("RGB", (512, 512), (240, 240, 240)); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype(F, s)
    def cel(i): return (i % 4)*128, (i//4)*128
    def P(i, bg): x, y = cel(i); d.rectangle([x, y, x+127, y+127], fill=bg); return x, y
    x, y = P(0, (24, 82, 168)); d.polygon([(x+64, y+18), (x+112, y+106), (x+16, y+106)], fill=(255, 255, 255)); d.rectangle([x+58, y+50, x+70, y+96], fill=(20, 20, 20))
    x, y = P(1, (24, 82, 168)); d.text((x+64, y+64), "P", font=f(100), fill=(255, 255, 255), anchor="mm")
    x, y = P(2, (250, 250, 250)); d.ellipse([x+4, y+4, x+124, y+124], fill=(200, 28, 34)); d.ellipse([x+20, y+20, x+108, y+108], fill=(250, 250, 250)); d.text((x+64, y+64), "60", font=f(52), fill=(15, 15, 15), anchor="mm")
    x, y = P(3, (200, 28, 34)); d.rectangle([x+16, y+52, x+112, y+76], fill=(255, 255, 255))
    x, y = P(4, (24, 82, 168)); d.rectangle([x+24, y+34, x+104, y+88], fill=(255, 255, 255)); d.text((x+64, y+60), "A", font=f(44), fill=(24, 82, 168), anchor="mm")
    x, y = P(5, (246, 246, 240)); d.ellipse([x+4, y+4, x+124, y+124], outline=(20, 20, 20), width=5); d.line([x+64, y+64, x+64, y+22], fill=(20, 20, 20), width=6); d.line([x+64, y+64, x+94, y+78], fill=(20, 20, 20), width=6)
    for i, (t, a, b) in enumerate([("ВОЛВЯ\nFEST", (228, 78, 44), (255, 236, 200)), ("НОВЫЕ\nКВАРТИРЫ", (26, 92, 120), (255, 255, 255)), ("РАБОТА\nУ НАС", (240, 190, 40), (30, 30, 30)), ("МОЙКА\n24/7", (34, 120, 190), (255, 255, 255)), ("ТАКСИ\n1220", (22, 22, 24), (250, 200, 30)), ("КАРТА\nГОРОДА", (214, 224, 210), (40, 60, 50))]):
        x, y = P(6+i, a); d.multiline_text((x+64, y+64), t, font=f(24 if len(t) > 11 else 28), fill=b, anchor="mm", align="center")
    for i, c in enumerate([(220, 40, 36), (240, 180, 40), (40, 180, 90)]): x, y = P(12+i, (18, 18, 20)); d.ellipse([x+14, y+14, x+114, y+114], fill=c)
    x, y = P(15, (250, 200, 30)); [d.polygon([(x+q, y+127), (x+q+22, y+127), (x+q+70, y), (x+q+48, y)], fill=(24, 24, 24)) for q in (-44, 0, 44, 88)]
    put("street", np.asarray(im))

def atlas(i): x, y = (i % 4)/4, (i//4)/4; return (x+.004, y+.004, x+.246, y+.246)

def normal_map(h):
    gx, gy = np.roll(h, -1, 1)-np.roll(h, 1, 1), np.roll(h, -1, 0)-np.roll(h, 1, 0); n = np.dstack([-gx*3, gy*3, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return ((n*.5+.5)*255).astype(np.uint8)

TXD_OF = {}
def build(out):
    for f in (walls, roofs, ground, glass, foliage, signs): f()
    groups = {"vlv_walls": "panel brick plaster concrete stone tile corrug planks logs metal white glass glass_c cell_win cell_glass cell_ind bitumen seam rtile street".split()+[k for k in T if k.startswith("signs")]+["asphalt", "paving", "grass", "gravel", "zebra"],
              "vlv_land": "asphalt asphalt_old paving cobble grass forest dirt rock sand gravel water road4 zebra rail concrete metal street brick".split(),
              "vlv_trees": [k for k in T if k.startswith("t_")]+["grass", "rock"]}
    out.mkdir(parents=True, exist_ok=True)
    for n, a in T.items():
        Image.fromarray(a).save(out/f"{n}.png"); Image.fromarray(normal_map(H[n])).save(out/f"{n}_n.png")
    return {g: {n: T[n] for n in dict.fromkeys(l)} for g, l in groups.items()}
