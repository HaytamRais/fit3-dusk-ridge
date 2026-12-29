"""Builds the Dusk Ridge watch face and checks it.

usage: python face/build.py

Writes build/Dusk_Ridge.bin and build/preview_*.png.
"""

import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
BUILD = os.path.join(os.path.dirname(HERE), "build")
RELEASED = os.path.join(os.path.dirname(HERE), "downloads", "Dusk_Ridge.bin")


def path(name):
    return os.path.join(BUILD, name)


def run(script, *arguments):
    print("\n>", script, flush=True)
    subprocess.run([sys.executable, os.path.join(SRC, script), *arguments], check=True)


def sha256(name):
    with open(name, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    os.makedirs(BUILD, exist_ok=True)
    face = path("Dusk_Ridge.bin")
    run("sky.py", os.path.join(HERE, "base", "base.bin"), path("sky.bin"), path("sky_sheet.png"))
    # The thumbnail inside the face is a picture of the face, so it is built twice.
    run("life.py", path("sky.bin"), path("first_pass.bin"))
    run("player.py", path("first_pass.bin"), path("preview"))
    run("life.py", path("sky.bin"), face, path("preview_face.png"))
    run("validate.py", face)
    run("check_hours.py", face)
    same = os.path.exists(RELEASED) and sha256(face) == sha256(RELEASED)
    print("\nbuilt", face)
    print("identical to downloads/Dusk_Ridge.bin" if same else "differs from downloads/Dusk_Ridge.bin")


if __name__ == "__main__":
    main()
