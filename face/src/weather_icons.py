"""The weather icons, and which icon each of the band's 24 weather codes gets.

Codes 0, 1, 2, 3, 5, 8, 13, 16 and 21 match the table in Fit3 App. The others are guesses.
"""

import math
from PIL import Image, ImageDraw

Q = 8
Wd, Ht = 26, 22
SUN = (255, 206, 92, 255)
CL = (238, 241, 255, 255)
DK = (196, 204, 232, 255)
RN = (126, 196, 255, 255)
BO = (255, 214, 84, 255)
SN = (255, 255, 255, 255)
MO = (246, 240, 214, 255)


def new():
    i = Image.new("RGBA", (Wd * Q, Ht * Q), (0, 0, 0, 0))
    return i, ImageDraw.Draw(i)


def el(d, x, y, r, c, ry=None):
    ry = ry or r
    d.ellipse([(x - r) * Q, (y - ry) * Q, (x + r) * Q, (y + ry) * Q], fill=c)


def ln(d, x0, y0, x1, y1, w, c):
    d.line([(x0 * Q, y0 * Q), (x1 * Q, y1 * Q)], fill=c, width=round(w * Q))
    el(d, x0, y0, w / 2, c)
    el(d, x1, y1, w / 2, c)


def sun(d, x, y, r, a=0, b=360):
    el(d, x, y, r, SUN)
    for k in range(8):
        t = k * math.pi / 4
        ln(
            d,
            x + math.cos(t) * (r + 2.1),
            y + math.sin(t) * (r + 2.1),
            x + math.cos(t) * (r + 4),
            y + math.sin(t) * (r + 4),
            1.5,
            SUN,
        )


def cloud(d, x, y, s=1, c=CL):  # x,y: centre of the flat base
    d.rounded_rectangle(
        [(x - 9 * s) * Q, (y - 6.4 * s) * Q, (x + 9 * s) * Q, y * Q], radius=3.2 * s * Q, fill=c
    )
    el(d, x - 3.6 * s, y - 6.6 * s, 4 * s, c)
    el(d, x + 2.2 * s, y - 8 * s, 5.2 * s, c)


def drops(d, n, y, c=RN, l=3.2):
    for i in range(n):
        x = 13 + (i - (n - 1) / 2) * (4.6 if n < 4 else 4)
        ln(d, x + 0.8, y, x - 0.6, y + l, 1.7, c)


def flake(d, x, y, r, w=1.2):
    for k in range(3):
        t = k * math.pi / 3 + math.pi / 6
        ln(d, x - r * math.cos(t), y - r * math.sin(t), x + r * math.cos(t), y + r * math.sin(t), w, SN)


def bolt(d, x, y):
    d.polygon(
        [
            ((x + a) * Q, (y + b) * Q)
            for a, b in ((1.6, 0), (-3, 5.4), (-0.4, 5.4), (-1.6, 9.6), (3.4, 3.8), (0.8, 3.8), (2.8, 0))
        ],
        fill=BO,
    )


def draw(k):
    i, d = new()
    if k == "sun":
        sun(d, 13, 11, 5.2)
    elif k == "part":
        sun(d, 9.6, 9, 4.1)
        cloud(d, 15, 19.6, 0.86)
    elif k == "cloud":
        cloud(d, 17, 15, 0.72, DK)
        cloud(d, 11.5, 19.4, 0.95)
    elif k == "fog":
        for j, (a, b) in enumerate(((6, 20), (3, 17), (8, 23), (5, 19))):
            ln(d, a, 4 + j * 4.6, b, 4 + j * 4.6, 2, CL if j % 2 == 0 else DK)
    elif k == "rain":
        cloud(d, 13, 14.4, 0.95)
        drops(d, 3, 16.6)
    elif k == "sunrain":
        sun(d, 8.4, 7.4, 3.4)
        cloud(d, 14.6, 14.8, 0.82)
        drops(d, 3, 16.8)
    elif k == "heavy":
        cloud(d, 13, 13.4, 0.95, DK)
        drops(d, 4, 15.4, RN, 4.8)
    elif k == "storm":
        cloud(d, 13, 13.4, 0.95, DK)
        bolt(d, 13, 11.8)
    elif k == "snow":
        cloud(d, 13, 13.6, 0.95)
        for x, y in ((7.4, 17.2), (13, 19.2), (18.6, 17.2)):
            flake(d, x, y, 2.1)
    elif k == "sleet":
        cloud(d, 13, 13.8, 0.95)
        drops(d, 1, 16.4)
        flake(d, 7.4, 18, 2.1)
        flake(d, 18.6, 18, 2.1)
    elif k == "cold":
        flake(d, 13, 11, 8.6, 1.7)
        for j in range(6):
            t = j * math.pi / 3 + math.pi / 6
            for s in (-0.5, 0.5):
                ln(
                    d,
                    13 + 5 * math.cos(t),
                    11 + 5 * math.sin(t),
                    13 + 5 * math.cos(t) + 3 * math.cos(t + s * 1.7),
                    11 + 5 * math.sin(t) + 3 * math.sin(t + s * 1.7),
                    1.3,
                    SN,
                )
    elif k == "wind":
        for y, b, r, s in ((8, 16, 3, -1), (12, 20, 3.2, -1), (16, 14, 2.6, 1)):
            ln(d, 3, y, b, y, 1.9, CL)
            d.arc(
                [
                    (b - r) * Q,
                    (y + (0 if s > 0 else -2 * r) - 0.95) * Q,
                    (b + r) * Q,
                    (y + (2 * r if s > 0 else 0) + 0.95) * Q,
                ],
                *((-90, 130) if s > 0 else (-130, 90)),
                fill=CL,
                width=round(1.9 * Q)
            )
    elif k == "moon":
        el(d, 12.4, 11, 8.4, MO)
        m = Image.new("L", i.size, 0)
        ImageDraw.Draw(m).ellipse([(8.4) * Q, (0.2) * Q, (23.4) * Q, (15.2) * Q], fill=255)
        i.paste((0, 0, 0, 0), (0, 0), m)
    return i.resize((Wd, Ht), Image.LANCZOS)


KINDS = [
    "sun",
    "part",
    "cloud",
    "fog",
    "rain",
    "sunrain",
    "heavy",
    "storm",
    "snow",
    "sleet",
    "cold",
    "wind",
    "moon",
]
CODES = [
    "sun",
    "part",
    "cloud",
    "fog",
    "rain",
    "rain",
    "sunrain",
    "storm",
    "storm",
    "storm",
    "snow",
    "snow",
    "snow",
    "snow",
    "snow",
    "sleet",
    "sleet",
    "sun",
    "cold",
    "wind",
    "moon",
    "heavy",
    "wind",
    "wind",
]
