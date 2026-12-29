"""Draws the first, still Dusk Ridge and writes it as an R390 Studio project.

usage: python make_project.py project.json

Only needed to change the layout of the time or date: open the project in R390 Studio,
build a BIN there, and save it as base.bin. Everything else is added by face/build.py.
"""

import sys
import json
import base64
import io
import math
import random
from PIL import Image, ImageDraw, ImageFilter

out = sys.argv[1]
W, H, K = 256, 402, 4
stops = [
    (0, (14, 16, 42)),
    (0.35, (43, 30, 78)),
    (0.58, (112, 46, 88)),
    (0.74, (206, 88, 78)),
    (0.84, (248, 160, 92)),
    (1, (252, 190, 120)),
]


def col(t):
    for (a, c), (b, d) in zip(stops, stops[1:]):
        if t <= b:
            f = (t - a) / (b - a)
            return [c[i] + (d[i] - c[i]) * f for i in range(3)]


rnd = random.Random(7)
im = Image.new("RGB", (W, H))
px = im.load()
for y in range(H):
    c = col(y / (H - 1))
    for x in range(W):
        px[x, y] = tuple(max(0, min(255, round(v + rnd.uniform(-3, 3)))) for v in c)
big = im.resize((W * K, H * K), Image.BICUBIC).convert("RGBA")


def glow(cx, cy, r, c, a, b):
    global big
    l = Image.new("RGBA", big.size, c + (0,))
    ImageDraw.Draw(l).ellipse([(cx - r) * K, (cy - r) * K, (cx + r) * K, (cy + r) * K], fill=c + (a,))
    if b:
        l = l.filter(ImageFilter.GaussianBlur(b * K))
    big = Image.alpha_composite(big, l)


glow(190, 322, 46, (255, 190, 110), 120, 16)
glow(190, 322, 27, (255, 226, 168), 255, 0)
d = ImageDraw.Draw(big)
for _ in range(26):
    x, y, r = rnd.uniform(8, 248), rnd.uniform(6, 150), rnd.choice([0.5, 0.6, 0.9])
    d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=(190, 190, 225, 255))


def ridge(base, amp, seed, c):
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in range(5)]
    pts = [
        (
            x * K / 2,
            (
                base
                - amp
                * (
                    math.sin(x / 2 / 47 + ph[0]) * 0.55
                    + math.sin(x / 2 / 21 + ph[1]) * 0.3
                    + math.sin(x / 2 / 9 + ph[2]) * 0.12
                    + math.sin(x / 2 / 4 + ph[3]) * 0.04
                )
            )
            * K,
        )
        for x in range(0, W * 2 + 3)
    ]
    ImageDraw.Draw(big).polygon(pts + [(W * K + 9, H * K), (0, H * K)], fill=c + (255,))


ridge(330, 13, 3, (150, 66, 88))
ridge(348, 14, 11, (88, 40, 80))
ridge(368, 13, 5, (44, 25, 60))
ridge(388, 10, 9, (18, 14, 36))
bg = big.convert("RGB").resize((W, H), Image.LANCZOS)


def uri(i):
    b = io.BytesIO()
    i.save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def icon(kind, c):
    s = 22 * 8
    i = Image.new("RGBA", (s, s), c + (0,))
    q = ImageDraw.Draw(i)
    f = c + (255,)
    if kind == "heart":
        pts = []
        for n in range(200):
            t = n / 200 * 2 * math.pi
            pts.append(
                (
                    s / 2 + 16 * math.sin(t) ** 3 * s / 36,
                    s * 0.46
                    - (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
                    * s
                    / 36,
                )
            )
        q.polygon(pts, fill=f)
    if kind == "steps":
        for cx, cy in ((0.3, 0.36), (0.7, 0.5)):
            q.ellipse([(cx - 0.15) * s, (cy - 0.3) * s, (cx + 0.15) * s, (cy + 0.13) * s], fill=f)
            q.ellipse([(cx - 0.11) * s, (cy + 0.19) * s, (cx + 0.11) * s, (cy + 0.42) * s], fill=f)
    return i.resize((22, 22), Image.LANCZOS)


cream = "#fff1dc"
peach = "#ffb98a"
dim = "#8d8a99"


def ident(n):
    return "dusk%02d" % n


O = dict(visible=True, outlineEnabled=False, outlineColor="#202226", outlineWidth=1)


def time(n, a, b):
    return dict(
        O,
        id=ident(n),
        type="time",
        name="Time",
        x=16,
        y=54,
        w=132,
        h=236,
        timeStyle="stacked",
        digitW=66,
        digitH=128,
        gap=0,
        rowGap=-20,
        fontSize=112,
        color=a,
        minuteColor=b,
        font="Oswald",
        blinkColon=False,
        blinkPeriod=500,
    )


def date(n, c):
    return dict(
        O,
        id=ident(n),
        type="date",
        name="Date",
        x=22,
        y=22,
        w=210,
        h=30,
        dateFormat="weekdayDayMonth",
        dateLanguage="en",
        fontSize=20,
        color=c,
    )


def img(n, name, i, x, y, w, h):
    return dict(id=ident(n), type="image", name=name, x=x, y=y, w=w, h=h, visible=True, src=uri(i))


def met(n, name, seq, y, sample):
    return dict(
        O,
        id=ident(n),
        type="metric",
        name=name,
        seq=seq,
        x=166,
        y=y,
        w=80,
        h=34,
        label="",
        showLabel=False,
        sample=sample,
        fontSize=26,
        labelSize=10,
        valueColor=cream,
        labelColor=dim,
    )


p = dict(
    projectName="Dusk Ridge",
    version=7,
    faceId=217,
    previewTime="10:28",
    previewDate="2026-12-28",
    bgColor="#0e102a",
    aodBgColor="#000000",
    grid=8,
    showGrid=False,
    snap=True,
    customFonts=[],
    layers=[
        img(1, "Background", bg, 0, 0, W, H),
        date(2, cream),
        time(3, cream, peach),
        img(4, "Heart icon", icon("heart", (255, 150, 130)), 166, 70, 22, 22),
        met(5, "Heart rate", 41, 94, "72"),
        img(6, "Steps icon", icon("steps", (255, 185, 138)), 166, 144, 22, 22),
        met(7, "Steps", 29, 168, "8246"),
        dict(
            O,
            id=ident(8),
            type="battery",
            name="Battery icon",
            x=169,
            y=215,
            w=14,
            h=24,
            color=peach,
            sample=80,
            fontSize=18,
            style="icon",
            showPercent=False,
        ),
        met(9, "Battery %", 37, 240, "80"),
    ],
    aodLayers=[date(12, dim), time(13, "#a39c92", "#a3745a")],
)
json.dump(p, open(out, "w"))
