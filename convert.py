"""Build a Nova car pack from the PRIVATE studio archive.
Output (out/):
  cache/files/texdb/cars.img                 new car models (pc000.dff ...)
  cache/files/texdb/cars/cars.txt|.dxt.dat|.dxt.tmb   their textures, renamed p000_..., DXT
  cache/files/data/vehicles.ide, SAMP/vehicles.ide, data/carcols.dat   Nova files + new lines
  meta.json, sheets/*.jpg
"""
import sys, os, re, json, struct, zlib, math, random, io
sys.path.insert(0, 'tools')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from rwtools import Img
import rwren
import texture2ddecoder as t2d

SRC = sys.argv[1]                         # extracted REVCRUSORIG folder
OUT = os.environ.get('OUT', 'out')
FIRST_ID = int(os.environ.get('FIRST_ID', '15083'))
PLAN = os.environ.get('PLAN', 'cars_plan.tsv')
DPFX = os.environ.get('DPFX', 'pc')
TPFX = os.environ.get('TPFX', 'p')
SKIP_IDE = os.environ.get('SKIP_IDE') == '1'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
os.makedirs(f'{OUT}/cache/files/texdb/cars', exist_ok=True)
os.makedirs(f'{OUT}/cache/files/data', exist_ok=True)
os.makedirs(f'{OUT}/cache/files/SAMP', exist_ok=True)
os.makedirs(f'{OUT}/sheets', exist_ok=True)

# ------------------------------------------------------------------ DXT encoder (etcpak), channel order self-test
import etcpak
def _probe():
    px = np.zeros((4, 4, 4), np.uint8); px[..., 0] = 255; px[..., 3] = 255      # pure red RGBA
    for order in ('rgba', 'bgra'):
        src = px if order == 'rgba' else px[..., [2, 1, 0, 3]]
        enc = etcpak.compress_bc1(np.ascontiguousarray(src).tobytes(), 4, 4)
        dec = np.frombuffer(t2d.decode_bc1(enc, 4, 4), np.uint8).reshape(4, 4, 4)   # BGRA
        if dec[0, 0, 2] > 200 and dec[0, 0, 0] < 60: return order
    return 'rgba'
ORDER = _probe(); print('etcpak input order:', ORDER, flush=True)
def enc(rgba, alpha):
    a = rgba if ORDER == 'rgba' else rgba[..., [2, 1, 0, 3]]
    b = np.ascontiguousarray(a).tobytes(); h, w = rgba.shape[:2]
    return (etcpak.compress_bc3(b, w, h), 0x83f3) if alpha else (etcpak.compress_bc1(b, w, h), 0x83f0)

# ------------------------------------------------------------------ their texture databases
def rle(d, unit):
    out = bytearray(); i = 4
    while i < len(d):
        if d[i] == 1: n = d[i + 1]; out += d[i + 2:i + 2 + unit] * n; i += 2 + unit
        else: out += d[i:i + unit]; i += unit
    return bytes(out)
DBI = {}
for db in ('cars', 'vinils_cars', 'gta_stock', 'other', 'txd'):
    base = f'{SRC}/cache/files/texdb/{db}/{db}'
    if not os.path.exists(base + '.txt'): continue
    lines = [l.rstrip('\r') for l in open(base + '.txt', 'rb').read().decode('latin1').split('\n')]
    ext = 'etc' if os.path.exists(base + '.etc.toc') else 'dxt'
    t = open(f'{base}.{ext}.toc', 'rb').read(); toc = struct.unpack('<%dI' % (len(t) // 4), t)
    for i, l in enumerate(lines):
        if l.startswith('"') and i < len(toc):
            DBI.setdefault(l.split('"')[1].lower(), (f'{base}.{ext}.dat', toc[i]))
print('texture names indexed:', len(DBI), flush=True)
_fh = {}
def load_tex(name):
    e = DBI.get(name.lower())
    if not e: return None
    f = _fh.setdefault(e[0], open(e[0], 'rb')); f.seek(e[1])
    hdr = f.read(12)
    if len(hdr) < 12: return None
    a, gl, w, h, sz = struct.unpack('<HHHHI', hdr); h &= 0x7fff; d = f.read(sz)
    if w == 0 or h == 0 or len(d) < sz: return None
    try:
        if gl in (0x8D64, 0x9274, 0x83f0, 0x83f1):
            unit = 8
        elif gl in (0x9278, 0x83f2, 0x83f3):
            unit = 16
        elif gl == 0x1401: unit = 4
        else: unit = 2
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
        else:
            return None
        return np.frombuffer(px, np.uint8).reshape(h, w, 4)[..., [2, 1, 0, 3]].copy()
    except Exception as ex:
        print('tex fail', name, hex(gl), ex, flush=True); return None

# ------------------------------------------------------------------ Nova N roundel for brand badges
Y = (155, 107, 255, 255); K = (22, 20, 30, 255)
def roundel(size):
    s = size * 4; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s - 1, s - 1], fill=Y); m = int(s * 0.09); d.ellipse([m, m, s - 1 - m, s - 1 - m], fill=K)
    f = ImageFont.truetype(FONT, int(s * 0.62)); bb = d.textbbox((0, 0), 'N', font=f)
    d.text(((s - (bb[2] - bb[0])) / 2 - bb[0], (s - (bb[3] - bb[1])) / 2 - bb[1]), 'N', font=f, fill=Y)
    return im.resize((size, size), Image.LANCZOS)
BADGE = re.compile(r'badge|logo|emblem|eblem|znak|_sign|brand|shild|shield|wordmark', re.I)
def badge_replace(px):
    h, w = px.shape[:2]; bg = Image.new('RGBA', (w, h), (28, 26, 32, 255)); r = roundel(max(4, min(w, h) - 2))
    bg.alpha_composite(r, ((w - r.width) // 2, (h - r.height) // 2)); return np.asarray(bg)

# ------------------------------------------------------------------ inputs
plan = [l.rstrip('\n').split('\t') for l in open(PLAN) if l.strip()]   # orig_id, image, nova name, speed
their = {}
for l in open(f'{SRC}/cache/files/DATA/vehicles.ide', encoding='latin-1'):
    p = [x.strip() for x in l.split('#')[0].split(',')]
    if len(p) >= 11 and p[0].isdigit(): their[int(p[0])] = p
nova_lines = open('nova_base/vehicles.ide', encoding='latin-1').read().split('\n')
stock = {}; stock_id = {}
for l in nova_lines:
    p = [x.strip() for x in l.split(',')]
    if len(p) >= 6 and p[0].isdigit() and 400 <= int(p[0]) <= 611:
        stock.setdefault(p[4].upper(), (int(p[0]), p)); stock_id[int(p[0])] = p
IMGS = [Img(f'{SRC}/cache/files/texdb/{n}') for n in ('CARS.img', 'GTA3.img') if os.path.exists(f'{SRC}/cache/files/texdb/{n}')]
def read_dff(name):
    for I in IMGS:
        if name.lower() + '.dff' in I.names(): return I.read(name + '.dff')
    return None

def pick_base(typ, hand, speed):
    if hand.upper() in stock and stock[hand.upper()][1][3] == typ: return stock[hand.upper()][0]
    if typ == 'bike': return 522 if speed >= 250 else 463
    if typ == 'quad': return 471
    if speed >= 380: return 411
    if speed >= 300: return 451
    if speed >= 260: return 541
    if speed >= 225: return 560
    if speed >= 190: return 405
    return 401
def price_of(speed, typ):
    p = max(25000, (max(speed, 120) / 100.0) ** 4.2 * 9000)
    if typ == 'bike': p *= 0.6
    return int(round(p, -3))

# ------------------------------------------------------------------ build
img_entries = []; dat = bytearray(); tmb = bytearray(); txt = []; meta = []; ide_add = []; col_add = []
written = set(); skipped = []
for i, row in enumerate(plan):
    oid, image, nname, spd = row[:4]; oid = int(oid); spd = int(spd or 0)
    base_ov = int(row[4]) if len(row) > 4 and row[4].strip() else 0
    no_price = len(row) > 5 and row[5].strip() == '0'
    p = their.get(oid)
    if not p: skipped.append((oid, nname, 'no ide')); continue
    typ = p[3].lower()
    if typ not in ('car', 'bike', 'quad', 'mtruck', 'heli'): skipped.append((oid, nname, typ)); continue
    data = read_dff(p[1])
    if data is None: skipped.append((oid, nname, 'no dff ' + p[1])); continue
    k = len(meta); dname = DPFX + '%03d' % k; pre = TPFX + '%03d_' % k
    used = set()
    def mp(n):
        l = n.lower()
        if l.startswith('vehicle') or l in ('', 'none'): return n
        if l.startswith('remap'): return ('remap_' + pre + l[5:].lstrip('_'))[:31]
        return (pre + l)[:31]
    out = rwren.rename(data, mp, used)
    missing = 0
    for n in sorted(used):
        if n.startswith('vehicle') or not n: continue
        new = mp(n).lower()
        if new in written: continue
        px = load_tex(n)
        if px is None: missing += 1; continue
        if BADGE.search(n): px = badge_replace(px)
        im = Image.fromarray(px, 'RGBA'); w, h = im.size
        lim = 512 if re.search(r'body|paint|int|salon|cab|decal|livery|vinyl|vinil|kuzov', n) else 256
        while w > lim: w //= 2
        while h > lim: h //= 2
        w = max(4, w // 4 * 4); h = max(4, h // 4 * 4)
        if (w, h) != im.size: im = im.resize((w, h), Image.LANCZOS)
        a = np.asarray(im, np.uint8); alpha = bool((a[..., 3] < 250).any())
        blocks, gl = enc(a, alpha)
        hs = zlib.crc32(new.encode()) & 0xffff
        dat += struct.pack('<HHHHI', hs, gl, w, h, 4 + len(blocks)) + b'\0' * 4 + blocks
        tw, th = max(1, min(8, w * 8 // max(w, h))), max(1, min(8, h * 8 // max(w, h)))
        tp = np.asarray(im.resize((tw, th), Image.BOX), np.uint8).tobytes()
        tmb += struct.pack('<HHHHI', hs, 0x1401, tw, th, 4 + len(tp)) + b'\0' * 4 + tp
        txt.append(f'"{new}" width={w} height={h} img={zlib.crc32(blocks):08x} mipmode=0' + (' alphamode=2' if alpha else ''))
        written.add(new)
        Image.fromarray(a).resize((max(1, w // 4), max(1, h // 4))).save(f'prev_{new}.png')   # small copy for the preview render
    img_entries.append((dname + '.dff', out))
    nid = FIRST_ID + k
    base = base_ov or pick_base(typ, p[4], spd); bl = stock_id.get(base) or stock_id[401]
    q = list(p); q[0] = str(nid); q[1] = dname; q[2] = dname; q[3] = typ if typ in ('bike', 'quad', 'heli') else 'car'
    q[4] = bl[4]; q[5] = bl[5]
    ide_add.append(', '.join(q))
    col_add.append(f'{dname}, 1,1, 0,0, 3,3, 79,79, 86,86, 6,6, 2,2, 125,125')
    pr = 0 if (no_price or os.environ.get('NOPRICE')) else price_of(spd, typ)
    meta.append(dict(id=nid, dff=dname, name=nname, base=base, price=pr, type=typ, speed=spd, orig=oid, missing_tex=missing))
    print(k, nid, nname, typ, 'base', base, 'tex', len(used), 'missing', missing, flush=True)

# ------------------------------------------------------------------ write img (VER2)
n = len(img_entries); dsec = (8 + n * 32 + 2047) // 2048 + 4
with open(f'{OUT}/cache/files/texdb/cars.img', 'wb') as f:
    f.write(b'\0' * dsec * 2048); dirs = []; pos = dsec
    for name, d in img_entries:
        s = (len(d) + 2047) // 2048; f.write(d + b'\0' * (s * 2048 - len(d)))
        dirs.append(struct.pack('<IHH', pos, s, 0) + name.encode()[:24].ljust(24, b'\0')); pos += s
    f.seek(0); f.write(b'VER2' + struct.pack('<I', n) + b''.join(dirs))
B = f'{OUT}/cache/files/texdb/cars/cars'
open(B + '.dxt.dat', 'wb').write(dat); open(B + '.dxt.tmb', 'wb').write(tmb)
open(B + '.txt', 'w', encoding='latin-1', newline='\n').write('cat=0 name=Default onfoot=5 slow=5 fast=5 defaultformat=2 defaultstream=0\n' + '\n'.join(txt) + '\n')

# ------------------------------------------------------------------ ide / carcols
for src in ([] if SKIP_IDE else [1]): pass
for src, dst in (() if SKIP_IDE else (('nova_base/vehicles.ide', 'data/vehicles.ide'), ('nova_base/vehicles_samp.ide', 'SAMP/vehicles.ide'))):
    L = open(src, encoding='latin-1').read().split('\n'); o = []; done = False
    for l in L:
        o.append(l)
        if not done and l.startswith('15082,'): o += ide_add; done = True
    assert done, 'anchor 15082 missing in ' + src
    open(f'{OUT}/cache/files/{dst}', 'w', encoding='latin-1').write('\n'.join(o))
if not SKIP_IDE:
    L = open('nova_base/carcols.dat', encoding='latin-1').read().split('\n'); o = []; done = False
    for l in L:
        o.append(l)
        if not done and l.startswith('nvm12,'): o += col_add; done = True
    assert done
    open(f'{OUT}/cache/files/data/carcols.dat', 'w', encoding='latin-1').write('\n'.join(o))
open(f'{OUT}/ide_add.txt', 'w').write('\n'.join(ide_add) + '\n'); open(f'{OUT}/carcols_add.txt', 'w').write('\n'.join(col_add) + '\n')
json.dump(dict(cars=meta, skipped=skipped), open(f'{OUT}/meta.json', 'w'), indent=1)
print('cars', len(meta), 'skipped', len(skipped), skipped[:20])
print('img MB', os.path.getsize(f'{OUT}/cache/files/texdb/cars.img') / 1e6, 'tex MB', len(dat) / 1e6, 'textures', len(txt))
