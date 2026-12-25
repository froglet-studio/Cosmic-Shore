#!/usr/bin/env python3
"""Plants made in the plant maker, as FigureFlora species: a few limbs, each carrying the same few limbs again.

    python3 Tools/Build/limb_figures.py [Dragon ...] [--elements]      # pictures, as fungi_figures.py makes them

The plant maker is a page (https://claude.ai/artifact/GHr8NgFXBa363zgjfcVj8f, froglet-tools research/fractal-transform/flora/)
where a plant is shaped by hand, bred, or read from a picture. Its `export.js` writes one table a plant; every table in
plant_maker/ is a species here, so a new one is that file and its row in PLANTS. Unlike the drawn figures, a limb is known:
the prism it grows from comes with the table and is not searched for.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

import fungi_figures
from flora_figure import Figure

TABLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plant_maker")
SEATED = 3.0               # the crystal of a plant that only rises still stands clear of the ground
RINGS = 20                 # a plant of this many rings grows at the usual pace; one with fewer lays each more slowly

# species -> (has a front, one line, what the player reads)
PLANTS = {
    "Scroll": (True, "the Levy curve, flat: two limbs at half a right angle", "A flat scroll of curls inside curls"),
    "Dragon": (False, "a dragon curve lifted out of its plane", "A folding ribbon that turns and turns again"),
    "Coil": (False, "one long limb that winds, with a short one beside it", "A coil that widens as it climbs"),
    "Ringlet": (False, "a winding limb that throws off curls", "A long curl with smaller curls along it"),
    "Sunburst": (False, "limbs all round, nearly level", "A wide low star of forking rays"),
    "Wreath": (False, "many limbs, few forks", "A dense ring of short sprays"),
    "Spray": (False, "forks that turn as they rise", "A loose spray of rising twigs"),
    "Wing": (False, "three uneven limbs", "A lopsided wing of feathered boughs"),
    "Diadem": (False, "four limbs, level and drooping", "A crown of arching points"),
}


def matrix(q):
    """(n,4) xyzw quaternions to (n,3,3); the columns are the prism's width, face normal and length."""
    x, y, z, w = np.asarray(q, float).T
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w),
                     2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
                     2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)


def plant(name):
    with open(os.path.join(TABLES, f"{name.lower()}.json"), encoding="utf-8") as fh:
        sites = json.load(fh)["sites"]
    ring = []
    for s in sites:
        ring.append(0 if s["parent"] < 0 else ring[s["parent"]] + 1)
    order = np.argsort(ring, kind="stable")
    place = np.empty(len(order), int)
    place[order] = np.arange(len(order))
    turns = matrix([s["turn"] for s in sites])
    f = Figure()
    for i in order:
        f.add(sites[i]["at"], turns[i], sites[i]["size"], "limb", sites[i]["parent"] < 0)
    f.parent = np.array([place[sites[i]["parent"]] if sites[i]["parent"] >= 0 else -1 for i in order])
    f.wave = np.array(ring)[order]
    C, R, s = f.arrays()
    f.foot = max(SEATED, float(-(C[:, 1] - (np.abs(R[:, 1, :]) * s / 2).sum(1)).min()))
    f.faces = PLANTS[name][0]
    f.pace = round(float(np.clip(RINGS / (f.wave.max() + 1), 0.5, 3)), 2)
    return f


SPECIES = {name: ((lambda n=name: plant(n)), row[1], row[2]) for name, row in PLANTS.items()}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
