"""Malaria in a red blood cell: the thing that got in has turned into twenty of itself round a lump of rust, and the red cell, knobbly now and sticky, is coming apart at the seam.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "allfourofthem"
SEED = 2636
NAME = "Every Two Days, on the Dot"
DESCRIPTION = "It got in by the door and shut the door behind it. It has eaten the furniture. What it cannot eat it has put in the middle in a neat brown heap. It put knobs on the outside of the house so that the house would stick to the wall, and not be taken along to be looked at. There is one of it. Then on the second day, at the same time as in all the other houses, there are twenty, and they do not use the door."
ORIGIN = {
    "maker": "a mosquito, twelve days ago, who was only thirsty",
    "today": "the second day, at about four in the afternoon",
    "needs": "a house with no back door, and furniture that can be eaten",
}
HOUSE, TENANT, RUST = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
SEAM = W.unit([-0.30, 0.42, -0.86])                                          # where it is coming apart


def skin(d):
    """How far out the wall of the house is: it was a neat dish, and now it is a lumpy bag."""
    return 830 + 34 * math.sin(4 * d[0] + 1) * math.cos(3 * d[1]) + 26 * math.sin(6 * d[2] + 2 * d[0])


def house(w):
    a, b = W.tangent_pair(SEAM)
    for d in W.fibonacci(520):
        ang = math.acos(max(-1, min(1, float(d @ SEAM))))
        f = math.atan2(d @ b, d @ a)
        rag = 0.86 + 0.20 * abs(math.sin(2.5 * f)) + 0.06 * math.sin(9 * f)
        if ang < rag:
            continue
        w.part = "house"
        p = d * skin(d)
        w.plate(p, d, W.tangent_pair(d)[0], (104, 6, 104), HOUSE if (int(1000 * (d[0] + 2)) % 4) else W.BLUE)
    for k in range(5):                                                       # the wall along the seam, rolling back on itself in flaps
        mid = math.tau * (k + 0.5) / 5
        for j in range(6):
            t = j / 5
            ang = 0.95 - 0.52 * t
            r = 850 + 250 * math.sin(t * 1.5)
            n = 5 - j // 2
            for i in range(n):
                f = mid + (i - (n - 1) / 2) * 0.225 * (1 - 0.35 * t)
                def at(an, rr, ff=f):
                    return rr * (SEAM * math.cos(an) + (a * math.cos(ff) + b * math.sin(ff)) * math.sin(an))
                p = at(ang + 0.32 * t * t, r)
                q = at(ang + 0.32 * t * t - 0.05, r + 60)
                if np.linalg.norm(p) < 1120:
                    w.part = "flaps"
                    w.plate(p, np.cross(q - p, np.cross(p, q - p)), q - p, (86, 14, 78), HOUSE if (i + j) % 4 else W.BLUE)
    for i, d in enumerate(W.fibonacci(170)):                                 # the knobs it put on, so that the house would stick
        if math.acos(max(-1, min(1, float(d @ SEAM)))) < 1.15:
            continue
        w.part = "knobs"
        w.plate(d * (skin(d) + 32), d, W.tangent_pair(d)[0], (38, 40, 38), RUST if i % 2 else W.BLUE)


def heap(w):
    """What it could not eat, put neatly in the middle: small brown bricks of rust, stacked every way."""
    for i, d in enumerate(W.fibonacci(120)):
        a, b = W.tangent_pair(d)
        f = i * 2.1
        w.part = "heap"
        w.plate(d * (458 + 26 * ((i * 0.7549) % 1)), d * 0.7 + a * 0.5 * math.sin(f), a * math.cos(f) + b * math.sin(f), (26, 24, 74), RUST if i % 5 else W.BLUE)


def tenant(w, c, nose, size, out=False):
    """One of the twenty: a small pear with a pointed end, which is the end it gets in with."""
    nose = W.unit(nose)
    a, b = W.tangent_pair(nose)
    for j in range(7):
        t = (j + 0.5) / 7
        r = size * 0.62 * math.sin(math.pi * t ** 0.72) ** 0.85 + 4
        y = size * (t * 2 - 1)
        n = max(5, int(math.tau * r / 27))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(f) + b * math.sin(f)
            w.part = "tenants"
            w.plate(c + nose * y + o * r, o + nose * (t - 0.42) * 1.4, nose - o * (t - 0.42) * 1.4, (math.tau * r / n * 0.92, 15, size * 0.27), W.BLUE if j == 5 else TENANT)
    w.part = "noses"
    w.plate(c + nose * size * 1.10, a, nose, (15, 15, size * 0.32), RUST)


def build(w):
    heap(w)
    for i, d in enumerate(W.fibonacci(19)):
        if d @ SEAM > 0.80:
            continue
        a, _ = W.tangent_pair(d)
        tenant(w, d * 655, d + a * 0.35 * math.sin(i * 2), 84)
    a, b = W.tangent_pair(SEAM)
    for i, (u, v, r) in enumerate(((0.05, 0.1, 700), (0.42, -0.25, 830), (-0.38, 0.30, 880), (-0.12, -0.42, 960), (0.30, 0.42, 1010), (-0.62, -0.10, 1040))):
        d = W.unit(SEAM + a * u + b * v)                                     # and the first ones off down the street
        tenant(w, d * r, d + a * 0.5 * math.sin(i * 1.9) + b * 0.5 * math.cos(i * 1.3), 72)
    house(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "noses", "tenants", "flaps", "heap", "knobs", "house")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-420, 470, -960], [0, 0, 0], 104),
    "in the door": eye([-100, 330, -720], [240, -230, 420], 106),
    "level": eye([420, 80, -1080], [-60, 60, 0], 104),
    "off down the street": eye([-1010, 260, -330], [60, 180, -300], 104),
}
PARTS = {"nucleus": "Nestingdolls", "membrane": "Germs", "cytoplasm": ("Solution", "globes"), "sky": "Donotlookround"}
FLORA = [
    {"species": "Mistletoe", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Charge", 5), ("Crab", "Mass", 3), ("Gecko", "Time", 3), ("Koi", "Space", 3))]
HIVES = []
