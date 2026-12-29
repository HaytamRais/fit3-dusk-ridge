"""Checks all 24 hours of a finished face, from the file itself.

usage: python check_hours.py face.bin

Fails if a cover differs from the sky behind it, if an animal shows at the wrong hour, or
if the pictures need more memory than the heaviest face known to work on the band.
"""

import struct
import sys
import player as p

p.open_face(sys.argv[1])
from PIL import ImageChops

W, I = p.load(p.sec["style0.bin"])
b, U = p.b, p.U
assert [U(w) for w in W[:10]] == [1, 3, 4, 3, 4, 3, 4, 3, 4, 4]
K = lambda w, h: U(w + 36 + 4 * h)
bad = 0
seen = {}
for h in range(24):
    sky = p.img(I + K(W[1], h))
    for nm, a, c in (("bats", W[2], W[3]), ("birds", W[4], W[5]), ("owl", W[6], W[7])):
        x, y = struct.unpack_from("<hh", b, a + 24)
        cov = p.img(I + K(c, h))
        alpha = cov.getchannel("A").getextrema()
        if alpha == (255, 255):
            bad += (
                ImageChops.difference(
                    cov.convert("RGB"), sky.crop((x, y, x + cov.width, y + cov.height)).convert("RGB")
                ).getbbox()
                is not None
            )
        else:
            assert alpha == (0, 0)
            seen.setdefault(nm, []).append(h)
        assert struct.unpack_from("<hh", b, c + 24) == (x, y) and all(
            p.img(I + U(a + 40 + 4 * i)).size == cov.size for i in range(b[a + 36])
        )
print("covers that do not match the sky:", bad)
print("visible at", seen)
day = list(range(6, 19))
night = [h for h in range(24) if h not in day]
if bad or seen != {"bats": night, "owl": night, "birds": day}:
    sys.exit("FAILED: animals or covers are wrong")
for n in ("style0.bin", "aod.bin"):
    W, I = p.load(p.sec[n])
    t = 0
    for w in W:
        k = U(w)
        P = (
            [U(w + 32)]
            if k == 1
            else (
                [U(w + 36 + 4 * i) for i in range(b[w + 32])]
                if k == 3
                else [U(w + 40 + 4 * i) for i in range(b[w + 36])] if k == 4 else []
            )
        )
        if P:
            t += max(U(I + q + 8) for q in P) + 64
    print(n, "picture memory", t, "of 725188")
    if t > 725188:
        sys.exit("FAILED: too much picture memory")
for w in p.load(p.sec["style0.bin"])[0]:
    if U(w) == 4:
        print("animation", b[w + 36], "steps x", struct.unpack_from("<H", b, w + 38)[0], "ms")
