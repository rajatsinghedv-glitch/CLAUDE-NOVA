import os, numpy as np
from PIL import Image
_c = {}
def get(name):
    if not name: return None
    k = name.lower()
    if k in _c: return _c[k]
    p = f'prev_{k}.png'
    im = np.asarray(Image.open(p).convert('RGBA')) if os.path.exists(p) else None
    _c[k] = im; return im
