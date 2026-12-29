"""Makes the pictures used in the documentation from a finished face.

usage: python make_images.py face.bin docs/images
"""

import os
import sys

from PIL import Image, ImageDraw

import player
import weather_icons

GAP = 14


def rounded(picture):
    """The face with the band's rounded corners, on transparency."""
    big = Image.new("L", (picture.width * 4, picture.height * 4))
    ImageDraw.Draw(big).rounded_rectangle([0, 0, big.width - 1, big.height - 1], 34 * 4, fill=255)
    out = picture.convert("RGBA")
    out.putalpha(big.resize(picture.size, Image.LANCZOS))
    return out


def sheet(pictures, columns, background):
    width, height = pictures[0].size
    rows = -(-len(pictures) // columns)
    out = Image.new("RGB", (columns * (width + GAP) + GAP, rows * (height + GAP) + GAP), background)
    for i, picture in enumerate(pictures):
        at = GAP + i % columns * (width + GAP), GAP + i // columns * (height + GAP)
        out.paste(picture, at, picture)
    return out


def scene(hour, minute, ms, weather, temperature, steps):
    player.LIVE.update({69: weather, 62: temperature, 29: steps})
    return rounded(player.frame("style0.bin", hour, minute, ms))


def main():
    player.open_face(sys.argv[1])
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    dark = (22, 24, 34)

    frames = []
    for i in range(60):
        ms = i * 130
        three = [scene(9, 41, ms, 1, 16, 3120), scene(17, 28, ms, 0, 21, 8246), scene(5, 6, ms, 13, -2, 41)]
        frames.append(sheet(three, 3, dark))
    palette = sheet([f.convert("RGBA") for f in frames[::20]], 1, dark).quantize(255)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    frames[0].save(
        os.path.join(out, "live.gif"), save_all=True, append_images=frames[1:], duration=130, loop=0
    )

    hours = [scene(h, 0, 900, 0 if 7 <= h < 19 else 2, 18, 350 * h) for h in range(24)]
    sheet([h.resize((128, 201), Image.LANCZOS) for h in hours], 8, dark).save(os.path.join(out, "24_hours.png"))

    icons = []
    for kind in weather_icons.KINDS:
        tile = Image.new("RGBA", (96, 84), (48, 100, 160, 255))
        tile.alpha_composite(weather_icons.draw(kind).resize((78, 66), Image.LANCZOS), (9, 9))
        icons.append(tile)
    sheet(icons, 7, dark).save(os.path.join(out, "weather_icons.png"))
    rounded(player.frame("aod.bin", 17, 28, 0)).save(os.path.join(out, "always_on.png"))


if __name__ == "__main__":
    main()
