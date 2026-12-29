"""Checks that a .bin is a well-formed Fit3 watch face.

usage: python validate.py face.bin

Written from the published format notes (see docs/HOW_IT_WORKS.md). Passing means the file
is consistent. It does not prove that a band will accept it.
"""

import binascii
import re
import struct
import sys

HEADER, RECORD, LIMIT = 32, 74, 4 * 1024 * 1024
MAGIC = 0x12345678
BYTES_PER_PIXEL = {0x80: 3, 0x82: 2}  # RGB565 with alpha, RGB565
PALETTE = 0x88  # 256 BGRA colours, then one byte per pixel


def crc(data):
    return binascii.crc_hqx(data, 0xFFFF)


def need(ok, message):
    if not ok:
        raise SystemExit("INVALID: " + message)


def u32(data, at):
    return struct.unpack_from("<I", data, at)[0]


def check_container(data):
    """Return {name: bytes} for the files inside."""
    need(data[:4] == b"oppo" and u32(data, 4) == 4, "not a Fit3 face")
    need(len(data) <= LIMIT, "larger than 4 MiB")
    need(u32(data, 8) == len(data) - HEADER, "wrong length in the header")
    need(struct.unpack_from("<H", data, 16)[0] == crc(data[HEADER:]), "wrong checksum")
    count = u32(data, 12)
    files, at, faces = {}, HEADER + count * RECORD, set()
    for i in range(count):
        path, offset, size, check = struct.unpack_from("<64sIIH", data, HEADER + i * RECORD)
        path = path.split(b"\0")[0].decode("ascii")
        match = re.fullmatch(r"\./SM-R390_(\d{5})_256x402/([\w.-]+)", path)
        need(match, "unexpected path " + path)
        need(offset == at, path + " is not packed after the previous file")
        need(crc(data[offset : offset + size]) == check, path + " has a wrong checksum")
        files[match[2]] = data[offset : offset + size]
        faces.add(match[1])
        at += size
    need(at == len(data), "extra bytes at the end")
    need(len(faces) == 1, "more than one face number")
    need({"setting.bin", "preview.bin", "style0.bin", "aod.bin"} <= set(files), "a file is missing")
    return faces.pop(), files


def picture_ends(data, start):
    """Return the offsets where pictures begin, checking each one."""
    begins, at = set(), start
    while at < len(data):
        width, height, kind, zero, size = struct.unpack_from("<HHHHI", data, at)
        pixels = width * height
        need(pixels and not zero, "bad picture header")
        need(kind == PALETTE or kind in BYTES_PER_PIXEL, "unknown picture type %#x" % kind)
        expected = 1024 + pixels if kind == PALETTE else pixels * BYTES_PER_PIXEL[kind]
        need(size == expected + 4, "picture size does not match its dimensions")
        begins.add(at - start)
        at += 12 + size
    need(at == len(data), "last picture is cut short")
    return begins


def check_style(name, data):
    need(u32(data, 0) == MAGIC, name + " has a wrong marker")
    widgets, widget_bytes, picture_bytes, pictures = u32(data, 4), u32(data, 8), u32(data, 12), u32(data, 20)
    need(pictures == 24 + widget_bytes and pictures + picture_bytes == len(data), name + " sizes disagree")
    begins, at = picture_ends(data, pictures), 24
    for i in range(widgets):
        size, index = struct.unpack_from("<HH", data, at + 12)
        need(index == i and 36 <= size <= 512, "%s widget %d is damaged" % (name, i))
        kind = u32(data, at)
        if kind == 1:
            first, count = 32, 1
        elif kind == 3:
            first, count = 36, u32(data, at + 32)
        elif kind == 4:
            first, count = 40, data[at + 36]
        else:
            first, count = 0, 0
        for k in range(count):
            need(u32(data, at + first + 4 * k) in begins, "%s widget %d points at no picture" % (name, i))
        at += size
    need(at == pictures, name + " widgets do not end where pictures begin")
    return widgets, len(begins)


def main():
    with open(sys.argv[1], "rb") as f:
        data = f.read()
    face, files = check_container(data)
    print("face", face, "-", len(data), "bytes,", LIMIT - len(data), "free")
    for name in ("style0.bin", "aod.bin"):
        print("%s: %d widgets, %d pictures" % (name, *check_style(name, files[name])))
    print("VALID")


if __name__ == "__main__":
    main()
