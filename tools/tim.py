"""tim.py : TIM 찾기/디코드/인코드"""
import struct
import numpy as np

def find(d):
    """데이터 안의 TIM 위치 목록 [(off, info)]"""
    out = []
    i = 0
    n = len(d)
    while True:
        if i + 20 > n:
            break
        if d[i + 1:i + 4] != b'\0\0\0' or d[i] not in (0, 0x10):
            i += 4
            continue
        fl = struct.unpack_from('<I', d, i + 4)[0]
        if fl in (8, 9, 2, 3):
            try:
                t = parse(d, i)
                if t:
                    out.append((i, t))
                    i += t['size']
                    continue
            except Exception:
                pass
        i += 4
    return out

def parse(d, o):
    fl = struct.unpack_from('<I', d, o + 4)[0]
    bpp = {8: 4, 9: 8, 2: 16, 3: 24}[fl & 7 | (fl & 8)] if False else {8: 4, 9: 8, 2: 16, 3: 24}[fl]
    p = o + 8
    clut = None
    if fl & 8:
        bl, cx, cy, cw, ch = struct.unpack_from('<IHHHH', d, p)
        if bl < 12 or cw == 0 or ch == 0 or cw * ch * 2 + 12 != bl:
            return None
        clut = dict(x=cx, y=cy, w=cw, h=ch, off=p + 12)
        p += bl
    bl, ix, iy, iw, ih = struct.unpack_from('<IHHHH', d, p)
    if iw == 0 or ih == 0 or iw * ih * 2 + 12 != bl or ix >= 1024 or iy >= 512:
        return None
    img = dict(x=ix, y=iy, w=iw, h=ih, off=p + 12)
    pw = iw * {4: 4, 8: 2, 16: 1, 24: 1}[bpp]
    return dict(bpp=bpp, clut=clut, img=img, pw=pw, size=p + bl - o)

def to_rgb(d, t, pal=0):
    im = t['img']
    raw = np.frombuffer(d, np.uint16, im['w'] * im['h'], im['off']).reshape(im['h'], im['w'])
    def c16(a):
        a = a.astype(np.uint32)
        r = (a & 31) << 3; g = (a >> 5 & 31) << 3; b = (a >> 10 & 31) << 3
        alpha = np.where(a == 0, 0, 255)
        return np.stack([r, g, b, alpha], -1).astype(np.uint8)
    if t['bpp'] == 16:
        return c16(raw)
    if t['bpp'] == 4:
        idx = np.stack([raw >> s & 15 for s in (0, 4, 8, 12)], -1).reshape(im['h'], im['w'] * 4)
    else:
        idx = np.stack([raw & 255, raw >> 8], -1).reshape(im['h'], im['w'] * 2)
    c = t['clut']
    if c is None:
        g = (idx * (255 // (15 if t['bpp'] == 4 else 255))).astype(np.uint8)
        return np.stack([g, g, g, np.full_like(g, 255)], -1)
    ncol = 16 if t['bpp'] == 4 else 256
    pal_off = c['off'] + pal * ncol * 2
    if pal_off + ncol * 2 > c['off'] + c['w'] * c['h'] * 2:
        pal_off = c['off']
    P = np.frombuffer(d, np.uint16, ncol, pal_off)
    return c16(P)[idx]
