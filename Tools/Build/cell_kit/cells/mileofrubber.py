"""An old golf ball that somebody has sawn open: a dimpled cover, and inside it a mile of rubber thread wound round the core and trying to get out.

The thread was wound on stretched to ten times its length. Every cut end has sprung back into a curl.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "mileofrubber"
SEED = 1697
NAME = "You Were Told Not To"
DESCRIPTION = "Every child who has ever found an old golf ball has been told not to cut it open, and has been told why, and the reason was not true. It does not explode. It does not blind you. What it does is much better. There is a white coat with dimples in it, and under that there is a mile of rubber thread, wound so tight that it has been waiting since 1962 to be let go of, and now somebody has gone through it with a bread knife in the shed. Go in where the cover is off. Mind the loose ends. They have only just started."
ORIGIN = {
    "maker": "a winding machine, a golfer with a slice, and a bread knife",
    "today": "the knife has just been put down",
    "needs": "a ball made of one line that is always trying to be shorter",
}
COVER, THREAD, LOOSE = W.TEAMS
DOOR = W.unit([-0.30, 0.34, 0.90])
UP = np.array([0.0, 1.0, 0.0])
S = W.unit(np.cross(UP, DOOR))


def cover(w):
    """The coat: six-sided dimples, each a shallow dish of plates round a floor, cut off along a ragged line."""
    D = W.fibonacci(150)
    R = 1010.0
    for k, d in enumerate(D):
        edge = 0.18 + 0.07 * math.sin(5 * math.atan2(float(d @ S), float(d[1])))
        if float(d @ DOOR) > edge:
            continue
        u, v = W.tangent_pair(d)
        w.part = "cover"
        w.plate(d * (R - 34), d, u, (92, 12, 92), W.BLUE)
        for j in range(6):
            a = math.tau * j / 6
            o = u * math.cos(a) + v * math.sin(a)
            t = np.cross(d, o)
            w.plate(d * (R - 6) + o * 82, W.unit(d - o * 0.55), t, (52, 12, 84), COVER)
    for ring in range(2):                                                    # the sawn edge
        n = 84
        for j in range(n):
            f = math.tau * j / n
            o = S * math.cos(f) + np.cross(DOOR, S) * math.sin(f)
            c = 0.25 + 0.07 * math.sin(5 * math.atan2(float(o @ S), float(o[1])))
            d = DOOR * c + o * math.sqrt(1 - c * c)
            w.part = "edge"
            w.plate(d * (R - 14 - 46 * ring), W.unit(DOOR - d * c), np.cross(DOOR, o), (40, 20, 66), COVER if ring else W.BLUE)


def winding(w):
    """The thread: bands that go right round the core on great circles, every one at a new slant, each lying over the last."""
    rng = np.random.default_rng(SEED)
    for k in range(32):
        r = 500 + 12.4 * k
        n = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(n)
        m = int(math.tau * r / 70)
        lines = 3 if k % 3 else 4
        for q in range(lines):
            off = (q - (lines - 1) / 2) * 27
            rr = math.sqrt(r * r - off * off)
            for j in range(m):
                f = math.tau * (j + 0.33 * q) / m
                o = u * math.cos(f) + v * math.sin(f)
                p = o * rr + n * off
                if float(W.unit(p) @ DOOR) > 0.92 - 0.72 * (r - 500) / 400:   # the saw went in here, further out than in
                    continue
                w.part = "thread"
                w.plate(p, W.unit(p), np.cross(n, o), (20, 7, math.tau * rr / m * 0.94), W.BLUE if (k % 6 == 0 or q == 1 and k % 2) else THREAD)


def ends(w):
    """The cut ends: curls that have jumped out of the opening, tighter towards the tip."""
    rng = np.random.default_rng(SEED + 1)
    for k in range(34):
        f = k * 2.39996
        c = 0.52 + 0.30 * ((k * 7) % 10) / 10
        o = S * math.cos(f) + np.cross(DOOR, S) * math.sin(f)
        d = DOOR * c + o * math.sqrt(1 - c * c)
        r0 = 560 + 420 * (0.92 - c)
        way = W.unit(d + o * 0.35 + rng.normal(size=3) * 0.22)
        u, v = W.tangent_pair(way)
        ln, turns = rng.uniform(260, 460), rng.uniform(1.6, 3.4)
        P = [d * r0 + way * ln * t + (u * (math.cos(math.tau * turns * t ** 1.3) - 1) + v * math.sin(math.tau * turns * t ** 1.3)) * 62 * (0.35 + 0.9 * t) for t in np.linspace(0, 1, 60)]
        L = W.resample(np.array(P), 44)
        for i in range(len(L) - 1):
            p = (L[i] + L[i + 1]) / 2
            if 470 < np.linalg.norm(p) < 1125:
                g = W.unit(L[i + 1] - L[i])
                a = P[0] + way * float((p - P[0]) @ way)
                q = p - a
                q = W.unit(q - g * float(q @ g) + 1e-6)
                w.part = "end"
                w.plate(p, q, g, (30, 15, 41), W.BLUE if k % 6 == 5 else LOOSE)


def build(w):
    ends(w)
    cover(w)
    winding(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "end", "edge", "cover", "thread")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(DOOR * 1160, UP * 0, 112),
    "side": eye(S * 1130 + DOOR * 560 + UP * 100, DOOR * 100, 110),
    "ends": eye(DOOR * 900 + S * 420 - UP * 200, DOOR * 420 - S * 200, 104),
    "back": eye(-DOOR * 1120 + S * 500, UP * 0, 110),
}
PARTS = {"nucleus": "Helterskelter", "membrane": "Workbasket", "cytoplasm": ("Burr", "streams"), "sky": "Seamstress"}
FLORA = [
    {"species": "Thistle", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "LeafSpray", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 2), ("Isopod", "Mass", 3), ("Skua", "Space", 3), ("Grasshopper", "Charge", 4))]
HIVES = []
