"""Duckweed closing over a pond: one plant that made two, that made four, wrapped over the core until it has covered exactly half of everything.

A plant with no stem and no leaves to speak of. Each is a float with a pocket at one end where the next one is already coming out.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import bend, limb

KEY = "halfofit"
SEED = 1523
NAME = "There Was Only One on Sunday"
DESCRIPTION = "On Sunday there was one. It is a very small plant, with no stem and nothing you would call a leaf, only a float with a pocket at one end and another float coming out of the pocket. On Monday there were two. That is all it does. It has no plan. Now half of the pond is covered, and people are standing round the edge saying there is plenty of time. There is one day. Come up from under it, between the roots, and out through the last bit of open water."
ORIGIN = {
    "maker": "one green speck, and nobody doing the sum",
    "today": "it has covered half, which took eleven days",
    "needs": "a plant that doubles, and somebody who notices on the tenth day",
}
LEAF, OLD, ROOT = W.TEAMS
UP = W.unit([0.10, 1.0, -0.22])
Z = np.array([0.0, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)
TOP = 800


def frond(w, d, g, R, dom, root, rng):
    """One float: an oval in three courses, thick in the middle, a pale rib, a pocket, and one root straight down."""
    s = np.cross(d, g)

    def put(x, y, lift, size, dom_, part):
        q = W.unit(d * TOP + g * x + s * y)
        w.part = part
        w.plate(q * (TOP + lift), W.unit(q - (g * x + s * y) * 0.0012), W.unit(g - q * float(g @ q)), size, dom_)

    m = max(2, int(R / 26))
    for i in range(-m, m + 1):
        x = R * i / (m + 0.5)
        half = 0.72 * R * math.sqrt(max(0.0, 1 - (x / R) ** 2)) * (1 + 0.16 * x / R)
        n = max(1, int(round(2 * half / 48)))
        for j in range(n):
            y = -half + 2 * half * (j + 0.5) / n
            rib = n % 2 and j == n // 2 and i % 2 == 0
            put(x, y, 26 * (1 - (x / R) ** 2 - (y / R) ** 2), (2 * half / n * 0.90, 24, R / (m + 0.5) * 0.90), W.BLUE if rib else dom, "leaf")
    for q in (-1, 1):                                                        # the pocket
        put(-R * 0.92, q * R * 0.30, 24, (R * 0.34, 14, R * 0.26), W.BLUE, "pocket")
    if root:
        a = d * (TOP - 24)
        drop = -UP * root
        k = rng.uniform(0, 6)
        P = [a + drop * t + (X * math.sin(3 * t + k) + Z * math.cos(2 * t + k)) * 34 * t for t in np.linspace(0, 1, 14)]
        P = [p for p in P if 452 < np.linalg.norm(p) < 1120]
        if len(P) > 4:
            w.part = "root"
            w.rod(P, 14, 14, 54, ROOT, normal=X)
            limb(w, P[-3:], (20, 26, 14), 5, 34, 9, "cap", ROOT, band=0)     # the cap on the end, which nobody knows the use of


def raft(w):
    """Floats packed over the top half, the oldest in the middle; each new day's lot goes round the edge of the last."""
    rng = np.random.default_rng(SEED)
    put = []
    for d in W.fibonacci(2600):
        b = math.acos(max(-1.0, min(1.0, float(d @ UP))))
        if b > 1.56:
            continue
        put.append((b, d))
    put.sort(key=lambda t: t[0])
    kept = []
    for b, d in put:
        R = 128 - 40 * (b / 1.56) + 22 * math.sin(len(kept) * 2.4)
        if d @ Z > 0.45 and b < 1.05 and d @ Z < 0.80 and abs(d @ X) < 0.30:  # the last bit of open water
            continue
        if any(np.linalg.norm(d - e) * TOP < 0.80 * (R + r) for e, r in kept):
            continue
        kept.append((d, R))
    for k, (d, R) in enumerate(kept):
        near = min((np.linalg.norm(d - e), i) for i, (e, _) in enumerate(kept) if i != k)
        g = W.unit(np.cross(np.cross(d, W.unit(kept[near[1]][0] - d)), d))
        frond(w, d, g, R, OLD if k % 9 in (2, 6) else LEAF, rng.uniform(240, 640) if k % 2 == 0 else 0, rng)


def bed(w):
    """Under the water: the buds that sank last autumn to sit out the winter, still lying where they fell, and one or two on their way up."""
    rng = np.random.default_rng(SEED + 1)
    kept = []
    for d in W.fibonacci(420):
        if d @ UP > -0.50 or any(np.linalg.norm(d - e) < 0.24 for e in kept):
            continue
        kept.append(d)
    for k, d in enumerate(kept):
        r = 1010 - (190 if k % 7 == 3 else 0) - 24 * (k % 3)
        u, v = W.tangent_pair(d)
        for q in range(3):
            w.part = "bud"
            w.ring(d * (r - 20 * q), d, 62 - 20 * q, 22, 18, 9 - 2 * q, OLD if q != 1 else W.BLUE)
    for i in range(24):                                                      # the mud they lie on
        for j in range(24):
            x, z = (i - 11.5) * 92, (j - 11.5) * 92
            d2 = 1120 ** 2 - x * x - z * z
            if d2 < 560 ** 2:
                continue
            p = X * x + Z * z - UP * math.sqrt(d2)
            w.part = "mud"
            w.plate(p, -W.unit(p), X, (70, 10, 82), W.BLUE if (i * 5 + j * 3) % 4 else OLD)


def build(w):
    raft(w)
    bed(w)
    rng = np.random.default_rng(SEED + 2)
    e = setting.Empty(w, W.unit(Z - UP * 0.2), 300)
    for k, p in enumerate(e.places(46, 30, 90, low=470)):                    # breath, on its way up
        w.part = "bubble"
        w.ring(p, UP, 26 + 8 * (k % 3), 9, 9, 7, (ROOT, W.BLUE)[k % 2])
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "leaf", "pocket", "cap", "root", "bud", "mud")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1140 - UP * 130, UP * 160, 114),
    "over": eye(UP * 960 + Z * 640 + X * 120, UP * 200 - Z * 260, 104),
    "under": eye(-UP * 640 + X * 420 + Z * 120, UP * 700 - X * 300, 108, up=Z),
    "back": eye(-Z * 1080 - UP * 260 + X * 200, UP * 180, 108),
}
PARTS = {"nucleus": "Itwentineasilyenough", "membrane": "Cathedralworks", "cytoplasm": ("Plankton", "streams"), "sky": "Didntfeelathing"}
FLORA = [
    {"species": "WaterHyacinth", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Polliwog", "Mass", 5), ("WaterStrider", "Space", 4), ("Crayfish", "Charge", 2), ("Vorticella", "Time", 4))]
HIVES = []
