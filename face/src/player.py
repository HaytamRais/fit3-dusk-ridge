"""Plays a finished face on the PC, reading the .bin the way the band does.

usage: python player.py face.bin out-prefix

Writes a view at 18:28, a sheet of six hours and weathers, and the weather icons.
The band's own font is not available, so date and small numbers use a stand-in.
"""

# plays the finished file: draws pictures, hour pictures and animations in the band's own order
import sys
import struct
from PIL import Image, ImageDraw, ImageFont

b = b""
sec = {}
U = lambda o: struct.unpack_from("<I", b, o)[0]


def open_face(path):
    global b, sec
    b = open(path, "rb").read()
    C.clear()
    sec = {
        b[32 + i * 74 :][:64].split(b"\0")[0].decode().split("/")[-1]: U(32 + i * 74 + 64)
        for i in range(U(12))
    }


C = {}
LIVE = {62: 21, 69: 1, 41: 72, 29: 8246, 37: 80, 17: 1, 18: 29, 21: 11}
G = None


def words():
    global G
    if G is None:
        o = sec["font_en.bin"]
        G = [b[o + U(o + 28 + j * 8) :][: U(o + 24 + j * 8)].decode() for j in range(U(o + 8))]
    return G


def text_font(size):
    for n in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


def load(o):
    c = o + 24
    W = []
    for i in range(U(o + 4)):
        assert struct.unpack_from("<H", b, c + 14)[0] == i
        W.append(c)
        c += U(c + 12) & 0xFFFF
    return W, o + U(o + 20)


def img(p):
    if p not in C:
        w, h, f = struct.unpack_from("<HHH", b, p)
        d = p + 12
        im = Image.new("RGBA", (w, h))
        if f == 0x88:
            q = [tuple(b[d + 4 * i + j] for j in (2, 1, 0, 3)) for i in range(256)]
            im.putdata([q[k] for k in b[d + 1024 : d + 1024 + w * h]])
        else:
            im.putdata(
                [
                    ((v >> 11) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31, b[d + 3 * k + 2])
                    for k in range(w * h)
                    for v in [b[d + 3 * k] | b[d + 3 * k + 1] << 8]
                ]
            )
        C[p] = im
    return C[p]


def frame(which, hr, mi, ms, text=True):
    W, I = load(sec[which])
    im = Image.new("RGBA", (256, 402), (0, 0, 0, 255))
    val = {1: hr, 2: hr // 10, 3: hr % 10, 10: mi // 10, 11: mi % 10, 37: 8, 69: LIVE[69]}
    for w in W:
        t = U(w)
        x, y = struct.unpack_from("<hh", b, w + 24)
        if t == 1:
            k = U(w + 32)
        elif t == 3:
            k = U(w + 36 + 4 * val[U(w + 4)])
        elif t == 4:
            k = U(w + 40 + 4 * (ms // struct.unpack_from("<H", b, w + 38)[0] % b[w + 36]))
        elif t in (5, 13):  # the band's own text, drawn here in a stand-in font
            if text:
                H = struct.unpack_from("<H", b, w + 30)[0]
                if t == 5:
                    q = str(LIVE[U(w + 4)])
                    c = U(w + 36)
                else:
                    q = ""
                    c = U(w + 88)
                    D = words()
                    it = lambda n: "" if n == 0xFFFF else D[n]
                    for z in range(4):
                        so, A, B, ba, mo, sl = struct.unpack_from("<HHHHBB", b, w + 36 + 12 * z)
                        v = (
                            ""
                            if so == 0xFFFF or ba == 0xFFFF
                            else (str(LIVE[so]).zfill(sl) if mo else D[ba + LIVE[so]])
                        )
                        q += it(A) + v + it(B)
                ImageDraw.Draw(im).text(
                    (x, y + H / 2),
                    q,
                    font=text_font(23),
                    fill=(c >> 16 & 255, c >> 8 & 255, c & 255),
                    anchor="lm",
                )
            continue
        else:
            continue
        l = Image.new("RGBA", im.size)
        l.paste(img(I + k), (x, y))
        im = Image.alpha_composite(im, l)
    return im.convert("RGB")


if __name__ == "__main__":
    open_face(sys.argv[1])
    out = sys.argv[2]
    frame("style0.bin", 18, 28, 700).save(out + "_face.png")
    s = Image.new("RGB", (6 * 262 + 6, 414), (217, 217, 222))
    for i, (h, c, t, st) in enumerate(
        (
            (8, 1, 14, 804),
            (12, 0, 24, 12345),
            (15, 5, 17, 8246),
            (18, 2, -5, 9096),
            (21, 20, 11, 10412),
            (5, 13, -12, 0),
        )
    ):
        LIVE.update({69: c, 62: t, 29: st})
        s.paste(frame("style0.bin", h, 28, 900), (6 + i * 262, 6))
    s.save(out + "_sheet.png")
    s = Image.new("RGB", (6 * 150, 2 * 120), (48, 100, 160))
    import weather_icons as wx

    for i, k in enumerate(wx.KINDS[:12]):
        q = wx.draw(k).resize((130, 110), Image.LANCZOS)
        s.paste(q, (i % 6 * 150 + 10, i // 6 * 120 + 5), q)
    s.save(out + "_icons.png")
    print("played back")
