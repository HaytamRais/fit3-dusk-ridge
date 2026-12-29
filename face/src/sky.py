"""Step 1: replace the still background with 24 hourly skies.

usage: python sky.py base.bin out.bin sheet.png

Draws one sky per hour (gradient, stars, sun or moon, hills, tree), stores each as a
256-colour picture, and puts them in a Sprite widget driven by the band's hour.
Also writes a contact sheet and a GIF next to it, to look at.
"""

import sys
import struct
import binascii
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

src, out, sheet = sys.argv[1:4]
W, H, K = 256, 402, 3
b = open(src, "rb").read()
u = lambda o: struct.unpack_from("<I", b, o)[0]
h = lambda o: struct.unpack_from("<H", b, o)[0]
E = []
for i in range(u(12)):
    r = 32 + i * 74
    E.append([b[r : r + 64], b[u(r + 64) : u(r + 64) + u(r + 68)]])
name = lambda e: e[0].split(b"\0")[0].decode().split("/")[-1]


def parse(s):
    g = lambda o: struct.unpack_from("<I", s, o)[0]
    c = 24
    ws = []
    for _ in range(g(4)):
        n = g(c + 12) & 0xFFFF
        ws.append(bytearray(s[c : c + n]))
        c += n
    base = c
    ra = {}
    while c < len(s):
        n = 12 + g(c + 8)
        ra[c - base] = s[c : c + n]
        c += n
    return s[:24], ws, ra


def ptrs(w):
    t = w[0]
    return [32] if t == 1 else [36 + 4 * i for i in range(w[32])] if t == 3 else []


def pack(head, ws, ra):  # ra: list of (key,bytes); pointers in ws are keys
    pos = {}
    img = b""
    for k, r in ra:
        pos[k] = len(img)
        img += r
    for w in ws:
        for p in ptrs(w):
            struct.pack_into("<I", w, p, pos[struct.unpack_from("<I", w, p)[0]])
    wb = b"".join(ws)
    return (
        head[:4]
        + struct.pack("<III", len(ws), len(wb), len(img))
        + head[16:20]
        + struct.pack("<I", 24 + len(wb))
        + wb
        + img
    )


def rgba(r):
    w, H_ = struct.unpack_from("<HH", r)
    im = Image.new("RGBA", (w, H_))
    px = []
    for i in range(w * H_):
        v = r[12 + 3 * i] | r[13 + 3 * i] << 8
        px.append(((v >> 11) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31, r[14 + 3 * i]))
    im.putdata(px)
    return im


def idx(im, at=None):
    im = im.convert("RGB")
    src_ = im
    if at:  # give the sun or moon more of the 256 colours
        x, y = round(at[0]), round(at[1])
        c = im.crop((max(0, x - 46), max(0, y - 46), min(W, x + 46), min(364, y + 46)))
        m = im.crop((max(0, x - 18), max(0, y - 18), min(W, x + 18), min(364, y + 18)))
        src_ = Image.new("RGB", (W, H + c.height * 3))
        src_.paste(im, (0, 0))
        for i in range(3):
            src_.paste(c, (0, H + i * c.height))
            src_.paste(c, (92, H + i * c.height))
            for j in range(2):
                src_.paste(m, (186 + j * 34, H + i * c.height))
    q = im.quantize(palette=src_.quantize(255, method=0, kmeans=2), dither=Image.Dither.FLOYDSTEINBERG)
    p = (q.getpalette() or [])[:768]
    p += [0] * (768 - len(p))
    pal = b"".join(bytes((p[i * 3 + 2], p[i * 3 + 1], p[i * 3], 255)) for i in range(256))
    d = pal + q.tobytes() + b"\0" * 4
    return struct.pack("<HHHHI", im.width, im.height, 0x88, 0, len(d)) + d, q.convert("RGB")


def r565(im):
    d = (
        b"".join(
            struct.pack("<H", (r >> 3) << 11 | (g >> 2) << 5 | b_ >> 3)
            for r, g, b_ in im.convert("RGB").getdata()
        )
        + b"\0" * 4
    )
    return struct.pack("<HHHHI", im.width, im.height, 0x82, 0, len(d)) + d


# --- skies: colours at heights 0, .35, .65, .80, .93
P = (0, 0.35, 0.65, 0.80, 0.93)
night = ((7, 9, 28), (14, 18, 50), (26, 30, 74), (40, 44, 96), (54, 56, 108))
late = ((5, 7, 22), (10, 13, 40), (19, 23, 60), (30, 34, 80), (42, 46, 94))
pre = ((14, 18, 48), (32, 34, 84), (74, 50, 108), (150, 84, 110), (226, 136, 110))
rise = ((28, 42, 92), (64, 62, 122), (132, 82, 120), (226, 132, 104), (255, 196, 130))
morn = ((26, 66, 126), (36, 86, 148), (58, 110, 164), (128, 172, 200), (222, 216, 190))
day = ((20, 70, 142), (30, 88, 162), (48, 108, 174), (104, 166, 212), (176, 214, 232))
aft = ((24, 66, 132), (40, 82, 148), (66, 102, 156), (150, 160, 172), (236, 204, 156))
gold = ((30, 46, 104), (66, 62, 118), (128, 78, 112), (222, 132, 92), (255, 194, 116))
sett = ((14, 16, 42), (43, 30, 78), (118, 48, 90), (214, 92, 78), (252, 170, 100))
dusk = ((10, 13, 38), (28, 26, 70), (70, 40, 92), (132, 62, 98), (186, 96, 96))
SK = [
    late,
    late,
    late,
    late,
    night,
    night,
    pre,
    rise,
    morn,
    morn,
    day,
    day,
    day,
    day,
    day,
    aft,
    aft,
    gold,
    sett,
    dusk,
    night,
    night,
    late,
    late,
]


def mix(a, c, f):
    return tuple(a[i] + (c[i] - a[i]) * f for i in range(3))


def grad(st, t):
    for i in range(4):
        if t <= P[i + 1]:
            return mix(st[i], st[i + 1], max(0, (t - P[i]) / (P[i + 1] - P[i])))
    return st[4]


R = random.Random(7)
stars = [
    (R.uniform(8, 248), R.uniform(6, 300), R.choice([0.5, 0.6, 0.9]), R.randint(150, 235)) for _ in range(46)
]


def ridge(d, base, amp, seed, c):
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in range(4)]
    pts = [
        (
            x * K / 2,
            (
                base
                - amp
                * (
                    math.sin(x / 94 + ph[0]) * 0.55
                    + math.sin(x / 42 + ph[1]) * 0.3
                    + math.sin(x / 18 + ph[2]) * 0.12
                    + math.sin(x / 8 + ph[3]) * 0.04
                )
            )
            * K,
        )
        for x in range(0, W * 2 + 3)
    ]
    d.polygon(pts + [(W * K + 9, H * K), (0, H * K)], fill=tuple(round(v) for v in c))


def body(t):
    return 24 + 208 * t, 376 - 82 * math.sin(math.pi * t)


def sky(hour):
    st = SK[hour]
    n = random.Random(3)
    im = Image.new("RGB", (W, H))
    im.putdata(
        [
            tuple(max(0, min(255, round(v + n.uniform(-2, 2)))) for v in c)
            for y in range(H)
            for c in [grad(st, y / (H - 1))]
            for _ in range(W)
        ]
    )
    im = im.resize((W * K, H * K), Image.BICUBIC).convert("RGBA")
    sa = {19: 0.45, 20: 0.85, 6: 0.35, 5: 0.85}.get(hour, 1 if hour < 5 or hour > 20 else 0)
    if sa:
        l = Image.new("RGBA", im.size, (200, 205, 240, 0))
        d = ImageDraw.Draw(l)
        for x, y, r, a in stars:
            d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=(205, 210, 240, int(a * sa)))
        im = Image.alpha_composite(im, l)
    sun = 7 <= hour < 19
    t = ((hour + 0.5 - 7) / 12) if sun else ((hour + 0.5 - 19) % 24) / 12
    cx, cy = body(t)
    low = 1 - math.sin(math.pi * t)

    def disc(r, c, a, bl):
        nonlocal im
        l = Image.new("RGBA", im.size, c + (0,))
        ImageDraw.Draw(l).ellipse([(cx - r) * K, (cy - r) * K, (cx + r) * K, (cy + r) * K], fill=c + (a,))
        im = Image.alpha_composite(im, l.filter(ImageFilter.GaussianBlur(bl * K)) if bl else l)

    if sun:
        c = tuple(round(v) for v in mix((255, 246, 206), (255, 214, 140), low))
        disc(30, (255, 226, 160), 90, 14)
        disc(19, c, 255, 0)
    else:
        disc(26, (190, 200, 240), 60, 9)
        disc(17, (238, 236, 222), 255, 0)
        d = ImageDraw.Draw(im)
        for dx, dy, r in ((-6, -4, 3.6), (5, -7, 2.4), (4, 5, 4.2), (-5, 7, 2.2)):
            d.ellipse(
                [(cx + dx - r) * K, (cy + dy - r) * K, (cx + dx + r) * K, (cy + dy + r) * K],
                fill=(214, 212, 204, 255),
            )
    d = ImageDraw.Draw(im)
    hz = st[4]
    dark = mix(st[0], (8, 8, 24), 0.45)
    for base, amp, seed, f in ((364, 9, 3, 0.12), (376, 9, 11, 0.45), (390, 8, 5, 0.82)):
        ridge(d, base, amp, seed, mix(mix(hz, st[1], 0.72), dark, f))
    tc = tuple(round(v) for v in mix(mix(hz, st[1], 0.72), dark, 0.9))  # bare tree with the owl's branch

    def limb(p, w0, w1):
        for (x0, y0), (x1, y1), j in zip(p, p[1:], range(9)):
            for q in range(41):
                f = (j + q / 40) / (len(p) - 1)
                r = (w0 + (w1 - w0) * f) / 2
                x = x0 + (x1 - x0) * q / 40
                y = y0 + (y1 - y0) * q / 40
                d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=tc)

    limb([(236, 402), (234, 380), (237, 356), (233, 336), (236, 318)], 7, 1.4)
    limb([(235, 378), (222, 379), (206, 377), (190, 379)], 3.6, 1.6)
    limb([(236, 360), (244, 348), (247, 334)], 2.6, 1)
    limb([(234, 344), (226, 334), (224, 324)], 2.2, 0.9)
    limb([(234, 334), (240, 326), (241, 316)], 1.8, 0.8)
    return im.convert("RGB").resize((W, H), Image.LANCZOS)


sidx = [i for i, e in enumerate(E) if name(e) == "style0.bin"][0]
aidx = [i for i, e in enumerate(E) if name(e) == "aod.bin"][0]
pidx = [i for i, e in enumerate(E) if name(e) == "preview.bin"][0]
head, ws, ra = parse(E[sidx][1])
old = [struct.unpack_from("<I", w, 32)[0] for w in ws[:2]]
mask = rgba(ra[old[1]]).getchannel("A")
clip = lambda im: Image.composite(im, Image.new("RGB", im.size), mask)
fr = [
    idx(clip(sky(i)), body(((i + 0.5 - 7) / 12) if 7 <= i < 19 else ((i + 0.5 - 19) % 24) / 12))
    for i in range(24)
]
sp = bytearray(36 + 96)
struct.pack_into("<IIII", sp, 0, 3, 1, 0, 1 << 16 | 132)
struct.pack_into("<HHHHI", sp, 24, 0, 0, 0, 20, 24)
for i in range(24):
    struct.pack_into("<I", sp, 36 + 4 * i, 10**8 + i)
struct.pack_into("<I", ws[0], 32, 10**8 + 18)
ws[1] = sp
used = {k for k in ra if k not in old}
E[sidx][1] = pack(
    head, ws, [(10**8 + i, f[0]) for i, f in enumerate(fr)] + [(k, ra[k]) for k in ra if k in used]
)
ah, aw, ar = parse(E[aidx][1])
k0 = struct.unpack_from("<I", aw[0], 32)[0]
ar[k0] = idx(Image.new("RGB", (W, H)))[0]
E[aidx][1] = pack(ah, aw, list(ar.items()))
# --- composed views (native text is approximated)
from PIL import ImageFont
from player import text_font

F = text_font(23)
cream = (255, 241, 220)


def view(hr, mi):
    im = fr[hr][1].convert("RGBA")
    for (x, y, src_), v in zip(dig, (hr // 10, hr % 10, mi // 10, mi % 10)):
        im.alpha_composite(rgba(ra[src_[v]]), (x, y))
    for x, y, k in ico:
        im.alpha_composite(rgba(ra[k]), (x, y))
    d = ImageDraw.Draw(im)
    d.text((22, 24), "TUE 29 DEC", font=F, fill=cream)
    for y, t in ((98, "72"), (172, "8246"), (244, "80")):
        d.text((166, y), t, font=F, fill=cream)
    return im.convert("RGB")


_, ow, _ = parse(
    [
        e
        for e in [
            [b[32 + i * 74 :][:64], b[u(32 + i * 74 + 64) :][: u(32 + i * 74 + 68)]] for i in range(u(12))
        ]
        if name(e) == "style0.bin"
    ][0][1]
)
g = lambda w, o: struct.unpack_from("<I", w, o)[0]
xy = lambda w: struct.unpack_from("<hh", w, 24)
dig = [(*xy(w), [g(w, p) for p in ptrs(w)]) for w in ow[3:7]]
ico = [(*xy(w), g(w, 32)) for w in (ow[7], ow[9])] + [(*xy(ow[11]), g(ow[11], 36 + 32))]
pv = E[pidx][1]
pw, ph = struct.unpack_from("<HH", pv)
print("preview.bin", pw, ph, hex(struct.unpack_from("<H", pv, 4)[0]), len(pv))
new = r565(view(18, 28).resize((pw, ph), Image.LANCZOS))
assert len(new) == len(pv), (len(new), len(pv))
E[pidx][1] = new
# --- container
crc = lambda x: binascii.crc_hqx(x, 0xFFFF)
pos = 32 + 74 * len(E)
dr = b""
body_ = b""
for p, d in E:
    dr += p + struct.pack("<IIH", pos, len(d), crc(d))
    pos += len(d)
    body_ += d
pl = dr + body_
open(out, "wb").write(b"oppo" + struct.pack("<IIIH", 4, len(pl), len(E), crc(pl)) + b"\0" * 14 + pl)
hs = [1, 4, 6, 7, 9, 12, 15, 17, 18, 19, 21, 23]
s = Image.new("RGB", (6 * 268 + 12, 2 * 414 + 12), (217, 217, 222))
for i, x in enumerate(hs):
    s.paste(view(x, 28), (12 + i % 6 * 268, 12 + i // 6 * 414))
s.save(sheet)
gif = [view(i, 0) for i in range(24)]
gif[0].save(sheet.replace(".png", ".gif"), save_all=True, append_images=gif[1:], duration=450, loop=0)
