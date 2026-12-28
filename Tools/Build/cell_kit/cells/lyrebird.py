"""A lyrebird on the mound it has scratched up, with its tail thrown over and the core in the middle of the lyre.

It can do every other bird in the wood. It can also do a camera, a chainsaw and somebody calling a dog.
"""
import math

import numpy as np

import bodies as B
from birds import Bird
import detail as D
import room
import world as W


KEY = "lyrebird"
SEED = 449
NAME = "It Can Do You"
DESCRIPTION = "A lyrebird has climbed its mound and put up its tail, and the core hangs in the middle of the lyre. Fly up the long curved plumes to where they curl over, and back down behind the core through a veil of feathers as thin as thread."
PARTS = {"nucleus": "Nowtherace", "membrane": "Everyeye", "cytoplasm": ("Nesting", "layers"), "sky": "Harpists"}
ORIGIN = {
    "maker": "a living lyrebird, halfway through its list",
    "today": "every creature behaves as its own kind, wherever it is",
    "needs": "a mimic: a creature that takes on the movements of whichever kind it last met, and is answered by them",
}
Y = W.unit(np.array([-0.05, 0.99, 0.02]))
Z = W.unit(np.array([0.80, 0.0, -0.60]) - Y * (np.array([0.80, 0.0, -0.60]) @ Y))      # the open side
X = np.cross(Y, Z)
PLUME, BIRD, VEIL = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def lyre(w):
    """The two great outer plumes: an S each, barred, with the tip rolled over."""
    for m in (-1, 1):
        P = np.array([hold(at(m * x, y, z), 500, 1108) for x, y, z in B.bezier([(60, -600, -230), (980, -520, -230), (330, 330, -60), (520, 760, 10)], 60)])
        end = P[-1]
        curl = []
        for t in np.linspace(0.05, 1, 26):                                  # the roll at the tip
            a = 2.05 - 4.6 * t
            r = 150 * (1 - 0.55 * t)
            curl.append(hold(at(m * (520 + 128 - r * math.cos(a + 1.09) * 1.0), 760 + r * math.sin(a + 1.09) - 0, 10 + 60 * t), 500, 1108))
        line = W.resample(np.vstack([P, np.array(curl)]), 33)
        n = len(line)
        w.part = "quill"
        w.rod([p + Z * 16 for p in line], 25, 24, 33, W.BLUE, normal=Z, taper=lambda u: 1.25 - 0.6 * u)
        w.part = "plume"
        for i in range(1, n - 1):
            s = i / n
            g = W.unit(line[i + 1] - line[i - 1])
            x = W.unit(np.cross(Z, g))
            wd = 205 * math.sin(math.pi * min(1, 0.10 + 0.86 * s)) ** 0.6 * (1 - 0.45 * s)
            for h in (-1, 1):
                broad = wd * (0.62 if h * m > 0 else 0.42)
                d = W.unit(x * h + g * 0.42)
                bar = i % 5 == 0
                for q in range(2):
                    c = line[i] + d * (16 + broad * (q + 0.5) / 2)
                    w.plate(c, W.unit(Z - x * h * 0.22), d, (29, 24, broad / 2 * 0.93), W.BLUE if bar and q else PLUME)
        w.sow(line[n // 3] - Z * 40, -Z, W.LEDGE)


def veil(w):
    """Sixteen feathers with no vanes to speak of, falling behind the core like water."""
    n = 16
    for k in range(n):
        e = (k + 0.5) / n * 2 - 1
        side = e * 760
        P = np.array([hold(at(x, y, z), 505, 1100) for x, y, z in B.bezier([(e * 60, -600, -250), (e * 520, -330, -830), (side, 420, -760), (side * 0.92, 800 - 260 * e * e, -260)], 60)])
        line = W.resample(P, 40)
        w.part = "thread"
        w.rod(line, 17, 20, 40, BIRD, normal=W.unit, taper=lambda u: 1.2 - 0.5 * u)
        w.part = "veil"
        for i in range(4, len(line) - 1, 1):
            o, g = W.unit(line[i]), W.unit(line[i + 1] - line[i - 1])
            x = W.unit(np.cross(o, g))
            s = i / len(line)
            L = 62 * math.sin(math.pi * min(1, 0.15 + 0.8 * s))
            h = 1 if i % 2 else -1
            d = W.unit(x * h + g * 0.9)
            w.rod([line[i] + d * q for q in (12, 12 + L / 2, 12 + L)], 9, 16, L / 2 * 0.94, W.BLUE if (i + k) % 9 == 0 else BIRD, normal=o)


def mound(w):
    """Scratched-up earth, raked in rings by its feet, with the odd stick left in."""
    rm = D.Room(w)
    c = W.unit(at(0.05, -1, 0.10))
    w.part = "earth"
    n = 0
    for d in W.fibonacci(3600):
        near = math.acos(max(-1, min(1, d @ c)))
        if near > 0.98 + 0.06 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        lift = 150 * math.exp(-(near / 0.42) ** 2)
        p = d * (1136 - lift - 8 * math.sin(30 * near))
        if not rm.free(p, 24, 3):
            continue
        g = W.unit(c - d * (c @ d) + X * 1e-6)
        w.plate(p, W.unit(-d + g * (-0.25 * math.cos(30 * near) - 0.35 * math.exp(-((near - 0.35) / 0.22) ** 2))), np.cross(d, g), (52, 12, 44), W.BLUE if math.sin(30 * near) > 0.84 else VEIL)
        if n % 60 == 0:
            w.sow(p - d * 24, -d, W.CLIMB)
        n += 1


def build(w):
    o = at(-70, -985, 250)
    him = Bird(w, o, W.unit(Y - Z * 0.12), at(0.92, 0, 0.40), 0.72, BIRD, PLUME, 5)
    him.draw(at(0.80, 0.30, 0.52), False, tail=False)
    lyre(w)
    veil(w)
    mound(w)
    B.first(w, "bird eye", "bill", "wing", "bird leg", "bird head", "bird neck", "bird body", "quill", "plume", "thread")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 30, 1140).tolist(), "target": at(0, 20, 0).tolist(), "fov": 108},
    "bird": {"pos": at(120, -430, 880).tolist(), "target": at(20, -610, 200).tolist(), "fov": 84},
    "veil": {"pos": at(620, 260, -880).tolist(), "target": at(-60, 0, -300).tolist(), "fov": 104},
    "curl": {"pos": at(-150, 760, 820).tolist(), "target": at(420, 420, 0).tolist(), "fov": 96},
}
FLORA = [
    {"species": "TreeFern", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Banksia", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "FallFern", "element": "Mass", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Platypus", "Space"), ("Cicada", "Charge"), ("LeafInsect", "Time"), ("Siskin", "Mass"))]
HIVES = []
