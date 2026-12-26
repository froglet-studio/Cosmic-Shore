#!/usr/bin/env python3
"""Does the sky the kit draws agree with the sky the game ships?

    python3 Tools/Build/cell_kit/sky_proof.py                 # every sky
    python3 Tools/Build/cell_kit/sky_proof.py Aurora Elder --out /tmp/proof.png
    python3 Tools/Build/cell_kit/sky_proof.py --since HEAD~1  # and is the shared sky the same picture as it was then?

HyperSeaSkybox.shader is compiled as C++ (bake_static_skybox.py's way, so a slip in the HLSL shows here with no Unity) and drawn
all round for each sky; sky_look.py draws the same directions in numpy. Run it after any change to the shader. A few texels always
differ: the hashes are 32 bit in one and 64 bit in the other, which moves a star or a line by a hair."""
import argparse
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "Tools/Build"), str(ROOT / "Tools/Build/cell_kit")]
import bake_static_skybox as bake  # noqa: E402
import sky_look  # noqa: E402
from parts import skies  # noqa: E402

W, H = 512, 256
MEAN = 2.0        # of 255: the most the two may differ by, over a whole sky


def shipped(shader, material):
    """The sky all round, drawn by the shader's own code with this material's numbers."""
    real = bake.read
    bake.read = lambda p: {bake.SHADER: shader, bake.MATERIAL: material}.get(p) or real(p)
    try:
        return np.frombuffer(bake.render(W, H, 1), np.uint8).reshape(H, W, 3).astype(int)
    finally:
        bake.read = real


def ours(name):
    m = sky_look.numbers(name)
    for key in sky_look.HDR:       # the bake makes light of every colour, the [HDR] ones too: the same is done here, to compare
        m[key] = np.array([bake.srgb_to_linear(c) for c in m[key]])
    row, col = np.mgrid[0:H, 0:W]
    lon, lat = (0.5 - (col + 0.5) / W) * 2 * np.pi, (row + 0.5) / H * np.pi
    d = np.stack([np.sin(lat) * np.cos(lon), np.cos(lat), np.sin(lat) * np.sin(lon)], -1).reshape(-1, 3)
    c = np.clip(sky_look.whole(m, d), 0, 1)
    return (np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255).reshape(H, W, 3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*")
    ap.add_argument("--since", help="a commit: the shared sky must be the same picture now as it was there")
    ap.add_argument("--out", help="write the pairs as a picture: the game's on the left, the kit's on the right")
    a = ap.parse_args()
    shader, material = bake.read(bake.SHADER), bake.read(bake.MATERIAL)
    bad = 0
    if a.since:
        then = [subprocess.check_output(["git", "show", f"{a.since}:{p.relative_to(ROOT)}"], text=True, cwd=ROOT) for p in (bake.SHADER, bake.MATERIAL)]
        moved = int((shipped(shader, material) != shipped(*then)).any(-1).sum())
        print(f"the shared sky: {moved} of {W * H} texels differ from {a.since}")
        bad += moved > 0
    rows = []
    for name in a.names or skies.SKIES:
        game, kit = shipped(shader, skies.material(material, name, skies.SKIES[name])), ours(name)
        off = np.abs(game - kit).mean()
        print(f"{name:10} {off:5.2f} of 255{'  NOT THE SAME SKY' if off > MEAN else ''}")
        bad += off > MEAN
        rows.append(np.hstack([game, kit]).astype(np.uint8))
    if a.out:
        from PIL import Image
        Image.fromarray(np.vstack(rows)).save(a.out)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
