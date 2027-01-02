"""Guitar strings just after they were plucked, each caught in one of the ways a string can move: in one loop, in two, in three, up to six.

A real string does all of them at the same time. How much of each there is is the whole difference between a guitar and a piano.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import limb

KEY = "sixways"
SEED = 1609
NAME = "All Six at Once"
DESCRIPTION = "It is one note, and somebody has taken it to bits. A string can swing in one long loop, or in two halves, or in thirds, or in quarters, and the places in between where it does not move at all are as still as nails. When you pluck one it does every one of these together, and your ear adds them up and says guitar. Fly down the inside of a loop, slip through where the string is standing still, and come out in the next. If you go right round the core you will have done a chord."
ORIGIN = {
    "maker": "a thumb",
    "today": "everything is as far out as it will go",
    "needs": "a line between two walls that a vessel can set ringing by passing it",
}
LOW, MID, HIGH = W.TEAMS
A = W.unit([1.0, 0.16, 0.10])                                                # along the strings
UP = W.unit(np.array([0.0, 1.0, 0.0]) - A * float(A[1]))
Z = np.cross(A, UP)
HALF = 900


def string(w, k):
    """String k has k loops. Its two furthest places are drawn, the fainter ones between, and a ring round each still place."""
    a = math.tau * (k - 1) / 6 + 0.35
    o = UP * math.sin(a) + Z * math.cos(a)
    t = np.cross(A, o)
    c = o * 690
    dom = (LOW, LOW, MID, MID, HIGH, HIGH)[k - 1]
    big = (215, 200, 180, 165, 150, 138)[k - 1]
    long = math.sqrt(1105 ** 2 - (690 + 60) ** 2)
    xs = np.linspace(-long, long, 140)
    for f, wide, d in ((1.0, 40, dom), (-1.0, 40, dom), (0.52, 13, W.BLUE), (-0.52, 13, W.BLUE)):
        for side, way in ((0, t), (1, o)):
            if side and k < 5 and abs(f) < 1:
                continue
            lean = way if side == 0 else o
            P = [c + A * x + lean * f * big * (0.55 if side else 1.0) * math.sin(math.pi * k * (x + long) / (2 * long)) for x in xs]
            w.part = "string" if abs(f) == 1 else "ghost"
            w.rod(P, wide, 17 if abs(f) == 1 else 11, 56, d, normal=np.cross(A, lean))
    for j in range(k + 1):                                                   # the still places
        x = -long + 2 * long * j / k
        w.part = "node"
        for q in ((0,) if 0 < j < k else (-1, 0, 1)):
            w.ring(c + A * (x + 26 * q), A, 74 if 0 < j < k else 96, 12, 24, 20, W.BLUE if q else dom)
    return c, long


def ends(w):
    """The nut and the bridge: two great wheels that hold the strings, open in the middle, and a peg to each string."""
    for s in (-1, 1):
        for r in range(4):
            R = 560 + 86 * r
            n = int(math.tau * R / 84)
            for j in range(n):
                f = math.tau * (j + 0.5 * (r % 2)) / n
                o = UP * math.sin(f) + Z * math.cos(f)
                p = A * s * (math.sqrt(max(0.0, 1118 ** 2 - R * R)) - 6) + o * R
                w.part = "wheel"
                w.plate(p, A, o, (76, 18, 80), W.BLUE if r in (0, 3) else (LOW if s < 0 else HIGH) if (j // 3) % 2 else W.BLUE)


def build(w):
    for k in range(1, 7):
        string(w, k)
    ends(w)
    rng = np.random.default_rng(SEED)
    e = setting.Empty(w, Z, 260)
    for k, p in enumerate(e.places(44, 30, 90, low=480)):                    # dust, jumped off
        n = W.unit(rng.normal(size=3))
        w.part = "dust"
        w.plate(p, n, W.tangent_pair(n)[0], (20, 20, 20), W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "string", "node", "ghost", "wheel", "dust")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(-Z * 1000 - UP * 420 - A * 200, UP * 0, 108),
    "side": eye(Z * 1140 + UP * 240, UP * 0, 112),
    "loop": eye(A * 560 + (UP * math.sin(0.35 + math.tau / 3) + Z * math.cos(0.35 + math.tau / 3)) * 690, (UP * math.sin(0.35 + math.tau / 3) + Z * math.cos(0.35 + math.tau / 3)) * 660 - A * 600, 100),
    "back": eye(A * 1150 + UP * 60, UP * 0, 112),
}
PARTS = {"nucleus": "Andbreathe", "membrane": "Middleoftheroad", "cytoplasm": ("Recital", "beads"), "sky": "Parting"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Cicada", "Charge", 4), ("Starling", "Space", 5), ("Whale", "Mass", 1), ("Swallow", "Time", 4))]
HIVES = []
