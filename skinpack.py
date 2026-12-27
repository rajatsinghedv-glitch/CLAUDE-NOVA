"""PRIVATE skins -> Nova skins.img (new names pv_*, new ids). Nothing existing is replaced."""
import sys, os, re, json, struct, zipfile
sys.path.insert(0, 'tools')
import numpy as np
from rwtools import Img, write_txd, dff_info, repair_dff
import texture2ddecoder as t2d
SRC = sys.argv[1]; OUT = 'skout'; FIRST = int(os.environ.get('FIRST_ID', '13320'))
os.makedirs(OUT, exist_ok=True)
EXC = set(open('safe_skins.txt').read().split()[1:])
def rle(d, unit):
    out = bytearray(); i = 4
    while i < len(d):
        if d[i] == 1: n = d[i + 1]; out += d[i + 2:i + 2 + unit] * n; i += 2 + unit
        else: out += d[i:i + unit]; i += unit
    return bytes(out)
DBI = {}
tdb = f'{SRC}/cache/files/texdb'
for db in sorted(os.listdir(tdb), key=lambda x: (x != 'skins', x)):
    base = f'{tdb}/{db}/{db}'
    if not os.path.exists(base + '.txt'): continue
    lines = [l.rstrip('\r') for l in open(base + '.txt', 'rb').read().decode('latin1').split('\n')]
    for ext in ('etc', 'dxt', 'pvr', 'unc'):
        if os.path.exists(f'{base}.{ext}.toc'): break
    else: continue
    t = open(f'{base}.{ext}.toc', 'rb').read(); toc = struct.unpack('<%dI' % (len(t) // 4), t)
    for i, l in enumerate(lines):
        if l.startswith('"') and i < len(toc): DBI.setdefault(l.split('"')[1].lower(), (f'{base}.{ext}.dat', toc[i]))
print('textures indexed', len(DBI), flush=True)
_fh = {}
def load_tex(name):
    e = DBI.get(name.lower())
    if not e: return None
    f = _fh.setdefault(e[0], open(e[0], 'rb')); f.seek(e[1]); hdr = f.read(12)
    if len(hdr) < 12: return None
    a, gl, w, h, sz = struct.unpack('<HHHHI', hdr); h &= 0x7fff; d = f.read(sz)
    if not w or not h or len(d) < sz: return None
    try:
        unit = 8 if gl in (0x8D64, 0x9274, 0x83f0, 0x83f1) else 16 if gl in (0x9278, 0x83f2, 0x83f3) else 4 if gl == 0x1401 else 2
        bw, bh = max(1, (w + 3) // 4), max(1, (h + 3) // 4)
        need = bw * bh * unit if unit in (8, 16) else w * h * unit
        data = rle(d, unit)[:need] if d[:4] == b'\x01\x00\x00\x00' else d[4:4 + need]
        if len(data) < need: data = d[4:4 + need]
        if gl == 0x8D64: px = t2d.decode_etc1(data, w, h)
        elif gl == 0x9274: px = t2d.decode_etc2(data, w, h)
        elif gl == 0x9278: px = t2d.decode_etc2a8(data, w, h)
        elif gl in (0x83f0, 0x83f1): px = t2d.decode_bc1(data, w, h)
        elif gl in (0x83f2, 0x83f3): px = t2d.decode_bc3(data, w, h)
        elif gl == 0x1401: return np.frombuffer(data, np.uint8).reshape(h, w, 4).copy()
        elif gl == 0x8033:
            q = np.frombuffer(data, np.uint16).reshape(h, w)
            return np.dstack([((q >> s) & 15) * 17 for s in (12, 8, 4, 0)]).astype(np.uint8)
        else: return None
        return np.frombuffer(px, np.uint8).reshape(h, w, 4)[..., [2, 1, 0, 3]].copy()
    except Exception as ex:
        print('tex fail', name, hex(gl), ex); return None
skins = []; f = 0
for l in open(f'{SRC}/cache/files/DATA/peds.ide', encoding='latin-1'):
    t = l.strip()
    if t.lower().startswith('peds'): f = 1; continue
    if t.lower() == 'end': f = 0
    if f and re.match(r'^\d', t):
        a = [x.strip() for x in t.split(',')]
        if int(a[0]) > 311 and a[1] not in EXC: skins.append((a[1], a[2], 'female' in t.lower() or ', woman' in t.lower()))
skins.sort(key=lambda x: x[0].lower())
IMGS = [Img(f'{tdb}/{n}') for n in sorted(os.listdir(tdb)) if n.lower().endswith('.img')]
NAMES = [im.names() for im in IMGS]
def read(name):
    for im, n in zip(IMGS, NAMES):
        if name.lower() in n: return im.read(name)
    return None
rows, rep = [], []
sid = FIRST
for model, txdn, fem in skins:
    raw = read(model + '.dff')
    if raw is None: rep.append((model, 'NO DFF')); continue
    dff, fixed = repair_dff(raw); info = dff_info(dff)
    if not info['ok'] or info['tris'] <= 0: rep.append((model, 'bad dff')); continue
    tex = []; miss = []
    for tn in sorted(info['textures']):
        px = load_tex(tn)
        if px is None: miss.append(tn); continue
        tex.append({'name': tn, 'mask': '', 'filter': 0x1106, 'image': px})
    for m in miss:
        pool = [t['image'] for t in tex] or [np.full((8, 8, 4), 128, np.uint8)]
        avg = np.mean([p[:, :, :3].reshape(-1, 3).mean(0) for p in pool], 0).astype(np.uint8)
        img = np.zeros((8, 8, 4), np.uint8); img[:, :, :3] = avg; img[:, :, 3] = 255
        tex.append({'name': m, 'mask': '', 'filter': 0x1106, 'image': img})
    txd = write_txd(tex, 512, budget=1024 * 1024)
    nn = ('pv_' + model)[:20]
    open(f'{OUT}/{nn}.dff', 'wb').write(dff); open(f'{OUT}/{nn}.txd', 'wb').write(txd)
    rows.append((sid, nn, model, fem)); rep.append((model, f'ok id {sid} tris {info["tris"]} tex {len(tex)} miss {len(miss)} txdkb {len(txd)//1024}'))
    sid += 1
json.dump(rows, open(f'{OUT}/rows.json', 'w'))
open(f'{OUT}/report.txt', 'w').write('\n'.join(f'{a}\t{b}' for a, b in rep))
print('\n'.join(f'{a}\t{b}' for a, b in rep)); print('OK', len(rows), 'of', len(skins))
