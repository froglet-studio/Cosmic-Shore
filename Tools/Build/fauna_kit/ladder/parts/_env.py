"""What a member part file imports: the fauna kit's helpers (K) and the colony kit's `member`.

    from _env import K, member, math, staves
"""
import math  # noqa: F401
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "specs"))
import _kit as K  # noqa: E402,F401
from colony import member  # noqa: E402,F401


def staves(n, parent, shapes, prisms, plate=(0.6, 2.4, 3.6), design="rib", girth=(0.34, 0.2), sway=None, step=1.5, prefix="Stave"):
    """A barrel of staves round a member's keel: the body wall of a segment. `shapes` is a list of
    (angle offset in degrees, [(radius, z), ...], [t of each plate]) written once and turned n times, so a member
    with n = 4 and two shapes has eight staves. Returns the limbs; appends each stave's health plates to `prisms`."""
    limbs = []
    for j, (off, pts, plates) in enumerate(shapes):
        for k, a in enumerate(K.angles(n, phase=90.0 + off)):
            name = f"{prefix}{j}_{k}"
            sw = dict(sway or {"dir": "radial", "amp": 0.9, "waves": 0.4}, phase=0.6 * j)
            limb = K.grown(name, parent, [K.polar(r, a, z) for r, z in pts], girth=girth, design=design, sway=sw, step=step)
            limbs.append(limb)
            for i, t in enumerate(plates):
                at, axis = K.along(limb, t)
                prisms.append({"name": f"Plate{j}_{k}_{i}", "spindle": name, "kind": "health", "at": at, "size": list(plate), "axis": axis})
    return limbs


def skin(n, shapes, membranes, across=3, prefix="Stave", every=1, name="Skin"):
    """Membranes between neighbouring staves of a barrel made by `staves` (same n and shapes): the body wall's skin.
    `every` = 2 skins every other gap, so the wall reads as pleats with water between."""
    ring = sorted(((off + k * 360.0 / n) % 360.0, f"{prefix}{j}_{k}") for j, (off, _, _) in enumerate(shapes) for k in range(n))
    for i, (_, a) in enumerate(ring):
        if i % every == 0:
            membranes.append({"name": f"{name}{i}", "a": a, "b": ring[(i + 1) % len(ring)][1], "across": across})
    return membranes
