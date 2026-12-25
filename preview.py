import sys, os, json, struct, random
sys.path.insert(0, 'tools')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import render as R
R.W, R.H = 300, 180
OUT = os.environ.get('OUT', 'out')
meta = json.load(open(f'{OUT}/meta.json'))['cars']
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
f = open(f'{OUT}/cache/files/texdb/cars.img', 'rb'); f.read(4); n = struct.unpack('<I', f.read(4))[0]
ents = {}
for i in range(n):
    o, s1, s2, nm = struct.unpack('<IHH24s', f.read(32)); ents[nm.split(b'\0')[0].decode()] = (o, s1 or s2)
PAL = [(200, 30, 35), (25, 90, 170), (235, 235, 240), (25, 25, 28), (240, 180, 20), (30, 140, 90), (120, 60, 190), (160, 160, 170), (230, 100, 30)]
random.seed(3); tiles = []
for m in meta:
    o, s = ents[m['dff'] + '.dff']; f.seek(o * 2048); open('tmp.dff', 'wb').write(f.read(s * 2048))
    try:
        c = random.choice(PAL); tris = R.build('tmp.dff', c, c)
        allv = np.concatenate([x[0] for x in tris]); ctr = (allv.max(0) + allv.min(0)) / 2; size = np.linalg.norm(allv.max(0) - allv.min(0))
        img, zb, cam = R.render(tris, ctr + np.array([-0.8, -0.9, 0.38]) * size, ctr, fov=34, bg_top=(52, 48, 70), bg_bot=(20, 18, 28))
        tiles.append(Image.fromarray((img * 255).astype(np.uint8)))
    except Exception as ex:
        print('render fail', m['dff'], ex, flush=True); tiles.append(Image.new('RGB', (300, 180), (60, 20, 20)))
W, H, C, per = 300, 180, 6, 48
for si in range(0, len(meta), per):
    part = meta[si:si + per]; rows = (len(part) + C - 1) // C
    sh = Image.new('RGB', (W * C, 60 + rows * (H + 42)), (18, 16, 26)); d = ImageDraw.Draw(sh)
    d.text((16, 14), os.environ.get("TITLE", "NOVA new cars (in-game models)") + f" {si // per + 1}   IDs {part[0]['id']}-{part[-1]['id']}", fill=(170, 120, 255), font=F(26))
    for k, m in enumerate(part):
        x = (k % C) * W; y = 60 + (k // C) * (H + 42)
        sh.paste(tiles[si + k], (x, y))
        d.text((x + 6, y + H + 2), f"{m['id']} {m['name']}", fill=(255, 255, 255), font=F(16))
        d.text((x + 6, y + H + 21), (f"${m['price']:,}  " if m['price'] else '') + m['type'] + f"  base {m['base']}" + (f"  (!{m['missing_tex']} tex)" if m['missing_tex'] else ''), fill=(255, 205, 0), font=F(14))
    sh.save(f'{OUT}/sheets/nova_cars_{si // per + 1}.jpg', quality=80)
print('sheets done')
