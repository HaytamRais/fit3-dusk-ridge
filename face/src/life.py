"""Step 2: add the animals, clouds and weather.

usage: python life.py sky.bin out.bin [preview.png]

The band cannot start or stop an animation by the hour. So every animation sits under a
"cover": an hour-driven picture that is transparent when the animal should be seen, and an
exact cut-out of that hour's sky when it should not. See docs/HOW_IT_WORKS.md.
With preview.png, that picture becomes the thumbnail shown in the phone app's list.
"""

import sys
import struct
import binascii
import math
from PIL import Image, ImageDraw, ImageFilter

src, out = sys.argv[1:3]
W = 256
Q = 5
b = open(src, "rb").read()
U = lambda s, o: struct.unpack_from("<I", s, o)[0]
E = []
for i in range(U(b, 12)):
    r = 32 + i * 74
    E.append([b[r : r + 64], b[U(b, r + 64) : U(b, r + 64) + U(b, r + 68)]])
name = lambda e: e[0].split(b"\0")[0].decode().split("/")[-1]


def ptrs(w):
    return {
        1: [32],
        3: [36 + 4 * i for i in range(w[32])] if w[0] == 3 else [],
        4: [40 + 4 * i for i in range(w[36])] if w[0] == 4 else [],
    }.get(w[0], [])


def parse(s):
    c = 24
    ws = []
    for _ in range(U(s, 4)):
        n = U(s, c + 12) & 0xFFFF
        ws.append(bytearray(s[c : c + n]))
        c += n
    base = c
    ra = {}
    while c < len(s):
        n = 12 + U(s, c + 8)
        ra[c - base] = s[c : c + n]
        c += n
    return s[:24], ws, ra


def pack(head, ws, ra):
    use = []
    for w in ws:
        for p in ptrs(w):
            if U(w, p) not in use:
                use.append(U(w, p))
    pos = {}
    img = b""
    for k in use:
        pos[k] = len(img)
        img += ra[k]
    for i, w in enumerate(ws):
        struct.pack_into("<H", w, 14, i)
        for p in ptrs(w):
            struct.pack_into("<I", w, p, pos[U(w, p)])
    wb = b"".join(ws)
    return (
        head[:4]
        + struct.pack("<III", len(ws), len(wb), len(img))
        + head[16:20]
        + struct.pack("<I", 24 + len(wb))
        + wb
        + img
    )


def ras(w, h, f, d):
    d += b"\0" * 4
    return struct.pack("<HHHHI", w, h, f, 0, len(d)) + d


def tint(mask, c, k=1.0):  # one colour, 256 levels of transparency
    return ras(
        mask.width,
        mask.height,
        0x88,
        b"".join(bytes((c[2], c[1], c[0], round(i * k))) for i in range(256)) + mask.tobytes(),
    )


def rows(r, x, y, w, h):  # exact piece of an indexed picture, same palette
    fw = struct.unpack_from("<H", r)[0]
    d = r[12 + 1024 :]
    return ras(
        w, h, 0x88, r[12 : 12 + 1024] + b"".join(d[(y + j) * fw + x : (y + j) * fw + x + w] for j in range(h))
    )


ra = {}
nk = [10**9]


def add(r):
    nk[0] += 1
    ra[nk[0]] = r
    return nk[0]


def sprite(x, y, keys):
    w = bytearray(36 + 4 * len(keys))
    struct.pack_into("<IIII", w, 0, 3, 1, 0, len(w))
    struct.pack_into("<hhHHI", w, 24, x, y, 0, 20, len(keys))
    for i, k in enumerate(keys):
        struct.pack_into("<I", w, 36 + 4 * i, k)
    return w


def anim(x, y, keys, ms):
    w = bytearray(40 + 4 * len(keys))
    struct.pack_into("<IIII", w, 0, 4, 0, 0, len(w))
    struct.pack_into("<hhHH", w, 24, x, y, 1, 0)
    w[36] = len(keys)
    w[37] = 255
    struct.pack_into("<H", w, 38, ms)
    for i, k in enumerate(keys):
        struct.pack_into("<I", w, 40 + 4 * i, k)
    return w


def canvas(w, h):
    m = Image.new("L", (w * Q, h * Q))
    return m, ImageDraw.Draw(m)


small = lambda m: m.resize((m.width // Q, m.height // Q), Image.LANCZOS)


def bird(d, x, y, s, f):  # f: wing height -1..1
    up = -f * 0.55 * s
    pts = []

    def curve(sg):
        L = []
        for i in range(13):
            t = i / 12
            L.append((x + sg * t * s, y + up * math.sin(t * 1.9) - 0.16 * s * math.sin(math.pi * t)))
        return L

    for sg in (-1, 1):
        L = curve(sg)
        for i, (a, c) in enumerate(L):
            r = max(0.45, (1.25 - 1.0 * i / 12) * s / 9)
            d.ellipse([(a - r) * Q, (c - r) * Q, (a + r) * Q, (c + r) * Q], fill=255)
    d.ellipse([(x - 0.3 * s) * Q, (y - 0.13 * s) * Q, (x + 0.3 * s) * Q, (y + 0.15 * s) * Q], fill=255)


def bat(d, x, y, s, f):
    up = -f * 0.6 * s
    for sg in (-1, 1):
        P = [
            (0, -0.12),
            (0.35, -0.22 + up / s * 0.5),
            (0.62, -0.30 + up / s),
            (1, 0.02 + up / s * 0.8),
            (0.80, 0.10 + up / s * 0.55),
            (0.66, 0.30 + up / s * 0.45),
            (0.50, 0.14 + up / s * 0.3),
            (0.32, 0.34 + up / s * 0.15),
            (0.16, 0.16),
            (0, 0.28),
        ]
        d.polygon([((x + sg * a * s) * Q, (y + c * s) * Q) for a, c in P], fill=255)
        d.polygon(
            [((x + sg * a * s) * Q, (y + c * s) * Q) for a, c in ((0.02, -0.2), (0.16, -0.42), (0.17, -0.1))],
            fill=255,
        )
    d.ellipse([(x - 0.17 * s) * Q, (y - 0.26 * s) * Q, (x + 0.17 * s) * Q, (y + 0.32 * s) * Q], fill=255)


def flock(n, h, per, items, draw, sgn, col, flaps):
    ks = []
    for k in range(n):
        m, d = canvas(W, h)
        t = k / n
        for x0, y0, s, ph, bob in items:
            y = y0 + bob * math.sin(2 * math.pi * (t + ph))
            f = math.sin(2 * math.pi * (flaps * t + ph))
            for j in range(-2, 5):
                draw(d, x0 + sgn * per * t + j * per, y, s, f)
        ks.append(add(tint(small(m), col)))
    return ks


BY, DY, SH = 266, 306, 34
bats = flock(20, SH, 128, [(30, 12, 11, 0.0, 3.5), (92, 22, 8, 0.4, 3)], bat, -1, (104, 104, 166), 4)
birds = flock(
    24, SH, 128, [(24, 11, 9, 0.0, 2), (44, 18, 7.5, 0.3, 2), (8, 20, 7, 0.6, 2)], bird, 1, (26, 34, 74), 3
)
clear = add(tint(Image.new("L", (W, SH)), (0, 0, 0)))


def cloud(w, h, puffs, al):
    keys = []
    for i in range(10):
        o = 7 * (1 - math.cos(math.pi * i / 9))
        m, d = canvas(w, h)
        for x, y, rx, ry in puffs:
            d.ellipse([(x + o - rx) * Q, (y - ry) * Q, (x + o + rx) * Q, (y + ry) * Q], fill=255)
        d.rectangle([0, (h - 4) * Q, w * Q, h * Q], fill=0)
        keys.append(add(tint(small(m.filter(ImageFilter.GaussianBlur(1.6 * Q))), (238, 241, 255), al)))
    return keys + keys[-2:0:-1]


cA = cloud(112, 26, [(48, 19, 38, 6), (34, 15, 15, 8), (52, 12, 16, 10), (68, 16, 14, 7)], 0.46)
cB = cloud(92, 22, [(38, 16, 30, 5), (28, 13, 12, 6.5), (44, 11, 13, 8), (56, 14, 10, 5)], 0.38)


def owl(look, lid, tilt=0):
    w, h = 32, 36
    im = Image.new("RGBA", (w * Q, h * Q), (92, 78, 104, 0))
    d = ImageDraw.Draw(im)
    e = lambda x, y, rx, ry, c: d.ellipse([(x - rx) * Q, (y - ry) * Q, (x + rx) * Q, (y + ry) * Q], fill=c)
    B = (112, 92, 112, 255)
    D = (74, 60, 88, 255)
    L = (176, 154, 158, 255)
    hx = 16 + look * 1.6
    e(16, 23, 9.5, 12, B)
    e(16, 25, 6, 8.5, L)
    for yy in (21, 25, 29):
        for xx in (-3, 0, 3):
            e(16 + xx + (yy == 25) * 1.5 - 0.7, yy, 1, 0.9, B)
    e(7.6, 24, 3, 9, D)
    e(24.4, 24, 3, 9, D)
    e(hx, 11.5, 10.5, 8.5, B)
    for s in (-1, 1):
        d.polygon([((hx + s * a) * Q, c * Q) for a, c in ((4, 4.5), (9.6, 0.4), (9.8, 8))], fill=B)
    for s in (-1, 1):
        x = hx + s * 4.3 + look * 0.7
        e(x, 11.5, 4.6, 4.6, L)
        if lid < 1:
            e(x, 11.5, 3.4, 3.4, (255, 204, 72, 255))
            e(x + look * 1.2, 11.5, 1.6, 1.9, (18, 14, 30, 255))
            e(x + look * 1.2 + 0.6, 10.7, 0.6, 0.6, (255, 255, 255, 255))
        if lid > 0:
            d.pieslice(
                [(x - 3.7) * Q, (11.5 - 3.7) * Q, (x + 3.7) * Q, (11.5 + 3.7) * Q],
                180 - (lid >= 1) * 180,
                360,
                fill=B,
            )
    d.polygon(
        [((hx + look * 1.3 + a) * Q, c * Q) for a, c in ((-1.4, 13.2), (1.4, 13.2), (0, 16.6))],
        fill=(232, 150, 70, 255),
    )
    for x in (13, 19):
        e(x, 34.2, 2.1, 1.3, (232, 150, 70, 255))
    p = im.resize((w, h), Image.LANCZOS).quantize(255, method=2, dither=0)
    pal = p.palette.getdata()
    v = pal[1]
    n = len(v) // 4 if pal[0] == "RGBA" else 0
    assert n
    return add(
        ras(
            w,
            h,
            0x88,
            b"".join(
                bytes((v[4 * i + 2], v[4 * i + 1], v[4 * i], v[4 * i + 3])) if i < n else b"\0" * 4
                for i in range(256)
            )
            + p.tobytes(),
        )
    )


o0, oh, oc, ol, or_ = owl(0, 0), owl(0, 0.5), owl(0, 1), owl(-1, 0), owl(1, 0)
owls = (
    [o0] * 14
    + [oh, oc, oh]
    + [o0] * 8
    + [ol] * 9
    + [o0] * 3
    + [oh, oc, oh, o0, oh, oc, oh]
    + [o0] * 6
    + [or_] * 9
)
si = [i for i, e in enumerate(E) if name(e) == "style0.bin"][0]
ai = [i for i, e in enumerate(E) if name(e) == "aod.bin"][0]
hd, ws, R = parse(E[si][1])
ra.update(R)
hour = [U(ws[1], p) for p in ptrs(ws[1])]
day = set(range(6, 19))
piece = lambda i, x, y, w, h: add(rows(ra[hour[i]], x, y, w, h))
oclear = add(tint(Image.new("L", (32, 36)), (0, 0, 0)))
new = [
    anim(0, BY, bats, 100),
    sprite(0, BY, [piece(i, 0, BY, W, SH) if i in day else clear for i in range(24)]),
    anim(0, DY, birds, 110),
    sprite(0, DY, [clear if i in day else piece(i, 0, DY, W, SH) for i in range(24)]),
    anim(190, 344, owls, 130),
    sprite(190, 344, [piece(i, 190, 344, 32, 36) if i in day else oclear for i in range(24)]),
    anim(-6, 292, cA, 260),
    anim(160, 274, cB, 330),
]


def crop(ws_, ra_, opaque):  # trim empty rows from the digit pictures
    done = {}
    for w in ws_:
        if w[0] == 3 and U(w, 4) in (2, 3, 10, 11):
            struct.pack_into("<h", w, 26, struct.unpack_from("<h", w, 26)[0] + 4)
            for p in ptrs(w):
                k = U(w, p)
                if k not in done:
                    r = ra_[k]
                    dw, dh = struct.unpack_from("<HH", r)
                    px = r[12 : 12 + 3 * dw * dh]
                    cut = px[4 * dw * 3 : 102 * dw * 3]
                    assert not any(px[2 : 4 * dw * 3 : 3]) and not any(px[102 * dw * 3 + 2 :: 3])
                    if opaque:
                        col = max(range(dw * 98), key=lambda i: cut[3 * i + 2])
                        v = cut[3 * col] | cut[3 * col + 1] << 8
                        c = ((v >> 11) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31)
                        done[k] = ras(
                            dw,
                            98,
                            0x88,
                            b"".join(
                                bytes((c[2] * i // 255, c[1] * i // 255, c[0] * i // 255, 255))
                                for i in range(256)
                            )
                            + bytes(cut[2::3]),
                        )
                    else:
                        done[k] = ras(dw, 98, 0x80, cut)
    ra_.update(done)


import weather_icons


def rgba565(im):
    return ras(
        im.width,
        im.height,
        0x80,
        b"".join(
            struct.pack("<HB", (r >> 3) << 11 | (g >> 2) << 5 | b_ >> 3, a) for r, g, b_, a in im.getdata()
        ),
    )


crop(ws, ra, False)
for n, (ty, tv) in {
    7: (112, None),
    8: (130, None),
    9: (165, None),
    10: (183, None),
    11: (217, None),
    12: (236, None),
}.items():
    struct.pack_into("<h", ws[n], 26, ty)
pic = {k: add(rgba565(weather_icons.draw(k))) for k in weather_icons.KINDS}
wi = sprite(164, 59, [pic[k] for k in weather_icons.CODES])
struct.pack_into("<I", wi, 4, 69)
deg = None
for e in E:  # add the degree sign to every language table
    n = name(e)
    if n.startswith("font_") and len(e[1]) != 92:
        t = e[1]
        c = U(t, 8)
        g = [t[U(t, 28 + 8 * j) :][: U(t, 24 + 8 * j)] for j in range(c)] + ["\u00b0".encode()]
        assert deg in (None, c)
        deg = c
        o = 24 + 8 * len(g)
        ix = b""
        for q in g:
            ix += struct.pack("<II", len(q), o)
            o += len(q)
        e[1] = t[:8] + struct.pack("<I", len(g)) + t[12:24] + ix + b"".join(g)
tmp = bytearray(ws[2])
struct.pack_into("<hhHH", tmp, 24, 166, 77, 80, 34)
for k in range(4):
    struct.pack_into("<HHHHI", tmp, 36 + 12 * k, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF, 0)
struct.pack_into("<HHHHI", tmp, 36, 62, 0xFFFF, deg, 21, 1)
E[si][1] = pack(hd, ws[:2] + new + ws[2:7] + [wi, tmp] + ws[7:], ra)
ah, aw, ar = parse(E[ai][1])
crop(aw, ar, True)
E[ai][1] = pack(ah, aw, ar)
if len(sys.argv) > 3:  # picture shown in the app's list
    from PIL import Image as I_

    pi = [i for i, e in enumerate(E) if name(e) == "preview.bin"][0]
    pw, ph = struct.unpack_from("<HH", E[pi][1])
    im = I_.open(sys.argv[3]).convert("RGB").resize((pw, ph), I_.LANCZOS)
    r = ras(
        pw,
        ph,
        0x82,
        b"".join(struct.pack("<H", (r >> 3) << 11 | (g >> 2) << 5 | b_ >> 3) for r, g, b_ in im.getdata()),
    )
    assert len(r) == len(E[pi][1])
    E[pi][1] = r
crc = lambda x: binascii.crc_hqx(x, 0xFFFF)
pos = 32 + 74 * len(E)
dr = b""
bd = b""
for p, d in E:
    dr += p + struct.pack("<IIH", pos, len(d), crc(d))
    pos += len(d)
    bd += d
pl = dr + bd
f = b"oppo" + struct.pack("<IIIH", 4, len(pl), len(E), crc(pl)) + b"\0" * 14 + pl
print("size", len(f), "free", 4194304 - len(f))
open(out, "wb").write(f)
