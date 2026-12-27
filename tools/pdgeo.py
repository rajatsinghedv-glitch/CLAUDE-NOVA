"""Mesh builder + RenderWare DFF (embedded COL3) / TXD writer for Nova map models."""
import os, sys, struct, math, collections
import numpy as np
from PIL import Image
sys.path.insert(0, '/tmp/srctest/NovaLauncher/tools')
from rwtools import write_txd
RWV = 0x1803FFFF
TEX = '/home/claude/pd/tex'

def chunk(t, payload, ver=RWV): return struct.pack('<III', t, len(payload), ver) + payload
def rw_string(s):
    b = s.encode('latin-1') + b'\0'; b += b'\0' * ((4 - len(b) % 4) % 4); return chunk(0x02, b)

class Mesh:
    def __init__(s, name, mid, origin, light=(0.45, -0.55, 0.7), ground=0.0, interior=False):
        s.name, s.mid = name, mid; s.O = np.array(origin, float)
        s.P, s.UV, s.C, s.N, s.T = [], [], [], [], []   # T: (a,b,c,matidx)
        s.mats = []; s.tile = {}; s.boxes = []
        s.L = np.array(light, float); s.L /= np.linalg.norm(s.L); s.ground = ground; s.interior = interior; s.tint = (1.0, 1.0, 1.0)

    def mat(s, name, tile=(1.0, 1.0)):
        if name not in s.mats: s.mats.append(name); s.tile[name] = tile
        return s.mats.index(name)

    def shade(s, n, z, bright=1.0):
        if s.interior:
            v = 0.80 + 0.12 * abs(n[2]) + (0.08 if n[2] > 0.5 else 0) - (0.15 if n[2] < -0.5 else 0)
            v *= 0.85 + 0.15 * min(1.0, max(0.0, z - s.ground) / 1.2)
        else:
            if n[2] > 0.7: v = 1.0
            elif n[2] < -0.7: v = 0.55
            else: v = 0.66 + 0.34 * max(0.0, float(np.dot(n, s.L)))
            v *= 0.80 + 0.20 * min(1.0, max(0.0, z - s.ground) / 2.0)
        v = min(1.0, v * bright)
        return int(v * 255)

    def quad(s, p0, p1, p2, p3, mat, uv=None, tile=None, bright=1.0, solid=False):
        """p0..p3 counter-clockwise seen from the front. uv given or computed from the face plane (metres / tile)."""
        P = [np.array(p, float) for p in (p0, p1, p2, p3)]
        n = np.cross(P[1] - P[0], P[2] - P[0]); ln = np.linalg.norm(n)
        if ln < 1e-9: return
        n /= ln
        mi = s.mat(mat, tile or (1.0, 1.0)); tu, tv = s.tile[mat]
        if uv is None:
            ax = int(np.argmax(np.abs(n)))
            if ax == 2: uv = [(p[0] / tu, -p[1] / tv) for p in P]
            else:
                h = np.array([-n[1], n[0], 0.0]); h /= np.linalg.norm(h)
                uv = [(float(np.dot(p, h)) / tu, -p[2] / tv) for p in P]
        base = len(s.P)
        for p, t in zip(P, uv):
            s.P.append(p - s.O); s.UV.append(t); s.N.append(n); c = s.shade(n, p[2], bright); s.C.append((min(255, int(c * s.tint[0])), min(255, int(c * s.tint[1])), min(255, int(c * s.tint[2])), 255))
        s.T.append((base, base + 1, base + 2, mi)); s.T.append((base, base + 2, base + 3, mi))

    def box(s, x0, y0, z0, x1, y1, z1, mat, top=None, bottom=None, sides=None, faces='tbnsew', solid=True, bright=1.0, fmat=None):
        """axis box; fmat: dict face->material override (t,b,n,s,e,w)"""
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); z0, z1 = min(z0, z1), max(z0, z1)
        fm = dict(t=top or mat, b=bottom or mat, n=sides or mat, s=sides or mat, e=sides or mat, w=sides or mat)
        if fmat: fm.update(fmat)
        if 't' in faces: s.quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), fm['t'], bright=bright)
        if 'b' in faces: s.quad((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0), fm['b'], bright=bright)
        if 's' in faces: s.quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), fm['s'], bright=bright)
        if 'n' in faces: s.quad((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), fm['n'], bright=bright)
        if 'w' in faces: s.quad((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), fm['w'], bright=bright)
        if 'e' in faces: s.quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), fm['e'], bright=bright)
        if solid: s.boxes.append(((x0, y0, z0), (x1, y1, z1)))

    def panel(s, axis, c, a0, a1, z0, z1, mat, facing, uvfull=True, bright=1.0):
        """flat textured card. axis 'x': plane x=c spanning y a0..a1; facing +1/-1 along axis. uvfull: texture stretched once."""
        uv = [(0, 1), (1, 1), (1, 0), (0, 0)] if uvfull else None
        # anti z-fighting: mobile depth buffer is coarse, so cards sit a few cm off the surface behind them
        c = c + (0.03 * facing if axis in ('x', 'y') else 0.02)
        if axis == 'x':
            if facing > 0: s.quad((c, a0, z0), (c, a1, z0), (c, a1, z1), (c, a0, z1), mat, uv, bright=bright)
            else: s.quad((c, a1, z0), (c, a0, z0), (c, a0, z1), (c, a1, z1), mat, uv, bright=bright)
        elif axis == 'y':
            if facing < 0: s.quad((a0, c, z0), (a1, c, z0), (a1, c, z1), (a0, c, z1), mat, uv, bright=bright)
            else: s.quad((a1, c, z0), (a0, c, z0), (a0, c, z1), (a1, c, z1), mat, uv, bright=bright)
        else:  # floor decal: a0..a1 = x range, z0..z1 = y range, c = height
            s.quad((a0, z0, c), (a1, z0, c), (a1, z1, c), (a0, z1, c), mat, [(0, 1), (1, 1), (1, 0), (0, 0)] if uvfull else None, bright=bright)

    def cyl(s, x, y, z0, z1, r, mat, n=8, solid=True, cap=True):
        for k in range(n):
            a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1) / n
            p0 = (x + r * math.cos(a0), y + r * math.sin(a0)); p1 = (x + r * math.cos(a1), y + r * math.sin(a1))
            s.quad((*p0, z0), (*p1, z0), (*p1, z1), (*p0, z1), mat, [(k / n, 1), ((k + 1) / n, 1), ((k + 1) / n, 0), (k / n, 0)])
            if cap:
                base = len(s.P); mi = s.mat(mat); nn = np.array([0, 0, 1.0])
                for p in ((x, y, z1), (*p0, z1), (*p1, z1)):
                    s.P.append(np.array(p) - s.O); s.UV.append((0.5, 0.5)); s.N.append(nn); c = s.shade(nn, z1); s.C.append((c, c, c, 255))
                s.T.append((base, base + 1, base + 2, mi))
        if solid: s.boxes.append(((x - r, y - r, z0), (x + r, y + r, z1)))

    def blob(s, x, y, z, rx, rz, mat):
        """low-poly bush (octahedron-ish, 8 sides x 3 rings)"""
        rings = [(z - rz * 0.2, rx * 0.7), (z + rz * 0.35, rx), (z + rz * 0.9, rx * 0.6)]
        n = 8
        for (za, ra), (zb, rb) in zip(rings[:-1], rings[1:]):
            for k in range(n):
                a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1) / n
                s.quad((x + ra * math.cos(a0), y + ra * math.sin(a0), za), (x + ra * math.cos(a1), y + ra * math.sin(a1), za),
                       (x + rb * math.cos(a1), y + rb * math.sin(a1), zb), (x + rb * math.cos(a0), y + rb * math.sin(a0), zb), mat, [(k / 4, 1), ((k + 1) / 4, 1), ((k + 1) / 4, 0), (k / 4, 0)])
        zt, rt = rings[-1]
        for k in range(n):
            a0 = 2 * math.pi * k / n; a1 = 2 * math.pi * (k + 1) / n
            s.quad((x + rt * math.cos(a0), y + rt * math.sin(a0), zt), (x + rt * math.cos(a1), y + rt * math.sin(a1), zt), (x, y, zt + rz * 0.25), (x, y, zt + rz * 0.25), mat, [(0, 1), (1, 1), (0.5, 0), (0.5, 0)])

    # ------------------------------------------------------------ export
    def arrays(s, double=True):
        P = np.array(s.P, np.float32); UV = np.array(s.UV, np.float32); C = np.array(s.C, np.uint8); N = np.array(s.N, np.float32)
        T = list(s.T)
        if double: T += [(a, c, b, m) for a, b, c, m in s.T]
        return P, UV, C, N, T

    def col3(s):
        boxes = [(np.array(a) - s.O, np.array(b) - s.O) for a, b in s.boxes]
        allb = np.array([v for bx in boxes for v in bx], np.float32)
        bmin, bmax = allb.min(0), allb.max(0); center = (bmin + bmax) / 2; radius = float(np.linalg.norm(bmax - center))
        hdr = struct.pack('<10f', *bmin, *bmax, *center, radius)
        bd = b''.join(struct.pack('<6f4B', *mn, *mx, 0, 0, 0, 0) for mn, mx in boxes)
        head_len = 22 + 2 + 40 + 8 + 4 + 24 + 12
        off = lambda a: a - 4
        body = s.name.encode()[:21].ljust(22, b'\0') + struct.pack('<H', s.mid & 0xFFFF) + hdr
        body += struct.pack('<HHHBB', 0, len(boxes), 0, 0, 0) + struct.pack('<I', 2)
        body += struct.pack('<6I', 0, off(8 + head_len), 0, 0, 0, 0) + struct.pack('<3I', 0, 0, 0)
        assert len(body) == head_len
        body += bd
        return b'COL3' + struct.pack('<I', len(body)) + body

    def dff(s):
        P, UV, C, N, T = s.arrays()
        nv, nt = len(P), len(T); assert nv < 65536, nv
        flags = 0x02 | 0x04 | 0x08 | 0x10 | 0x20 | 0x40
        g = struct.pack('<IIII', flags | (1 << 16), nt, nv, 1)
        g += C.tobytes() + UV.astype('<f4').tobytes()
        g += b''.join(struct.pack('<4H', b, a, m, c) for a, b, c, m in T)
        center = (P.min(0) + P.max(0)) / 2; radius = float(np.linalg.norm(P - center, axis=1).max())
        g += struct.pack('<4fII', *center, radius, 1, 1) + P.astype('<f4').tobytes() + N.astype('<f4').tobytes()
        mc = []
        for name in s.mats:
            tex = chunk(0x06, chunk(0x01, struct.pack('<I', 0x02 | (1 << 8) | (1 << 12))) + rw_string(name) + rw_string('') + chunk(0x03, b''))
            mc.append(chunk(0x07, chunk(0x01, struct.pack('<I4BIi3f', 0, 255, 255, 255, 255, 0, 1, 1.0, 1.0, 1.0)) + tex + chunk(0x03, b'')))
        matlist = chunk(0x08, chunk(0x01, struct.pack('<I', len(s.mats)) + struct.pack('<i', -1) * len(s.mats)) + b''.join(mc))
        bym = collections.defaultdict(list)
        for a, b, c, m in T: bym[m] += [a, b, c]
        bm = struct.pack('<III', 0, len(bym), sum(len(v) for v in bym.values()))
        for m in sorted(bym): bm += struct.pack('<II', len(bym[m]), m) + np.array(bym[m], '<u4').tobytes()
        geom = chunk(0x0F, chunk(0x01, g) + matlist + chunk(0x03, chunk(0x50E, bm)))
        geomlist = chunk(0x1A, chunk(0x01, struct.pack('<I', 1)) + geom)
        frame = struct.pack('<9f3fiI', 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, -1, 0)
        framelist = chunk(0x0E, chunk(0x01, struct.pack('<I', 1) + frame) + chunk(0x03, chunk(0x253F2FE, s.name.encode())))
        atomic = chunk(0x14, chunk(0x01, struct.pack('<IIII', 0, 0, 5, 0)) + chunk(0x03, b''))
        return chunk(0x10, chunk(0x01, struct.pack('<III', 1, 0, 0)) + framelist + geomlist + atomic + chunk(0x03, chunk(0x253F2FA, s.col3())))

    def txd(s, limit=512):
        tex = []
        for name in s.mats:
            img = Image.open(f'{TEX}/{name}.png').convert('RGBA')
            w, h = img.size
            while w > limit: w //= 2
            while h > limit: h //= 2
            if (w, h) != img.size: img = img.resize((w, h), Image.LANCZOS)
            tex.append({'name': name, 'mask': '', 'filter': 0x1106, 'image': np.asarray(img)})
        return write_txd(tex, max_size=limit, small_max=limit)

    def obj(s, path):
        """preview export (world-local coords, Z-up) with MTL"""
        P, UV, C, N, T = s.arrays(double=False)
        with open(path + '.mtl', 'w') as f:
            for m in s.mats: f.write(f'newmtl {m}\nKd 1 1 1\nmap_Kd {TEX}/{m}.png\n\n')
        with open(path + '.obj', 'w') as f:
            f.write(f'mtllib {os.path.basename(path)}.mtl\n')
            for p, c in zip(P, C): f.write('v %.4f %.4f %.4f %.3f %.3f %.3f\n' % (*p, c[0] / 255, c[1] / 255, c[2] / 255))
            for t in UV: f.write('vt %.5f %.5f\n' % (t[0], 1 - t[1]))
            cur = None
            for a, b, c, m in sorted(T, key=lambda t: t[3]):
                if m != cur: f.write(f'usemtl {s.mats[m]}\n'); cur = m
                f.write(f'f {a + 1}/{a + 1} {b + 1}/{b + 1} {c + 1}/{c + 1}\n')

    def stats(s):
        return f'{s.name}: {len(s.P)} verts, {len(s.T)} tris (x2 double-sided), {len(s.mats)} materials, {len(s.boxes)} collision boxes'
