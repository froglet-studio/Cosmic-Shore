"""A sand dollar lying on the sand with a flower drawn on it, and the core in the middle of the flower.

Nobody drew it. That is where it breathes.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sanddollar"
SEED = 1089
NAME = "Nobody Has Ever Spent It"
DESCRIPTION = "It is as round as a coin and has a flower on it, and it was alive the whole time. The five petals are where it breathes. The five holes near the edge let the water through, so that a big wave does not turn it over. It wears a coat of very short fur, which is spines. The core is in the middle of the flower. Fly round a petal, then out through a hole and back in by the next one."
PARTS = {"nucleus": "Scallops", "membrane": "Mudflat", "cytoplasm": ("Seabed", "hourglass"), "sky": "Parasols"}
ORIGIN = {
    "maker": "living sand dollars, standing on edge in the current",
    "today": "a plant and a creature are told apart by looking",
    "needs": "a creature with doors right through it, that pilots and water can use",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TEST, FLOWER, SAND = W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


R1 = 1075


def on(r, a, up=0.0):
    x, y = r * math.cos(a), r * math.sin(a)
    n = W.unit(at(-0.00112 * x, -0.00112 * y, 1.0))
    return at(x, y, -560 + 0.00056 * r * r) + n * up, n


def turn(a, k0=0.0):
    """How far this is from the middle of the nearest petal, and which one."""
    k = round((a - math.pi / 2 - k0) / (math.tau / 5))
    return a - math.pi / 2 - k0 - k * math.tau / 5, k


def hole(r, a):
    da, _ = turn(a, math.pi / 5)
    return ((r - 850) / 142) ** 2 + (da * r / 52) ** 2


def petal(t):
    """Half its width, at t of the way along."""
    return 134 * math.sin(math.pi * min(1, max(0, t)) ** 0.8) ** 0.75


def coin(w):
    for row in range(16):
        r = 442 + 41 * row
        n = int(math.tau * r / 45)
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            da, k = turn(a)
            h = hole(r, a)
            if h < 1.25:
                continue
            t = (r - 430) / 470
            if t < 1 and abs(da * r) < petal(t) + 30:
                continue
            p, nn = on(r, a, 0)
            t_ = W.unit(at(-math.sin(a), math.cos(a), 0))
            seam = abs(abs(da) - math.pi / 10) * r < 24
            w.part = "coin"
            w.plate(p, nn, t_, (math.tau * r / n * 0.90, 10, 37), W.BLUE if seam or row == 15 else TEST)


def flower(w):
    for k in range(5):
        a0 = math.pi / 2 + k * math.tau / 5
        for m in (-1, 1):
            for i in range(20):                                            # a double row of slots down each side
                t = (i + 0.5) / 20
                r = 430 + 470 * t
                wd = petal(t)
                for q, (s, L) in enumerate(((0.62, 0.62), )):
                    if wd < 34:
                        continue
                    a = a0 + m * wd * s / r
                    p, nn = on(r, a, 34 + 16 * math.sin(math.pi * t))
                    o = at(-math.sin(a0), math.cos(a0), 0) * m
                    w.part = "petal"
                    w.plate(p, nn, W.unit(o + at(math.cos(a0), math.sin(a0), 0.4) * 0.35), (15, 40, wd * L), W.BLUE if i % 5 == 2 else FLOWER)
        L = [on(450 + 50 * j, a0, 26)[0] for j in range(9)]
        w.part = "vein"
        w.rod(L, 14, 18, 44, W.BLUE)
        a1 = a0 + math.pi / 5                                              # a rim round every hole
        for j in range(18):
            f = j / 18 * math.tau
            r, a = 850 + 152 * math.cos(f), a1 + 62 * math.sin(f) / 850
            p, nn = on(r, a, 18)
            q = on(850 + 152 * math.cos(f + 0.1), a1 + 62 * math.sin(f + 0.1) / 850, 18)[0]
            w.part = "hole rim"
            w.plate(p, nn, W.unit(q - p), (24, 46, 30), FLOWER)


def coat(w):
    n = 120
    for i in range(n):
        a = (i + 0.5) / n * math.tau
        p, nn = on(R1 + 8, a, 0)
        d = W.unit(at(math.cos(a), math.sin(a), 0.9 + 0.5 * math.sin(6 * a)))
        w.part = "coat"
        w.plate(p + d * 22, nn, d, (15, 13, 58), W.BLUE if i % 6 == 0 else TEST)


def small(w):
    """Three more, on edge in the sand in front, the way they stand when there is a current."""
    for x, z, s, f in ((-560, 570, 168, 0.5), (90, 720, 138, -0.2), (600, 530, 182, -0.6)):
        c = at(x, -560 - (0 if abs(x) > 200 else 90), z)
        A = W.unit(at(math.sin(f), 0.22, math.cos(f)))
        U = W.unit(Y - A * (Y @ A))
        S_ = np.cross(U, A)
        for j, r in enumerate(np.arange(s, 40, -34)):
            m = max(5, int(math.tau * r / 36))
            for i in range(m):
                a = (i + 0.5 * (j % 2)) / m * math.tau
                d = S_ * math.cos(a) + U * math.sin(a)
                p = c + d * r + A * (24 - 24 * (r / s) ** 2)
                if p[1] < c[1] - s * 0.62:
                    continue
                star = math.cos(5 * (a - math.pi / 2)) > 0.55 and r < 0.75 * s
                w.part = "small one"
                w.plate(p, A, W.unit(np.cross(A, d)), (math.tau * r / m * 0.88, 26, 30), FLOWER if star else W.BLUE if j == 0 and i % 4 == 0 else TEST)


def bed(w):
    """Ripples, all going the same way."""
    for row in range(17):
        z = -700 + 100 * row
        for i in range(-24, 25):
            x = 46 * i
            y = -770 + 16 * math.sin(x / 130 + row) + 0.00005 * z * z
            p = at(x, y, z + 26 * math.sin(x / 210 + 0.4 * row))
            if not 560 < np.linalg.norm(p) < 1122 or z < -260:
                continue
            for q in (0, 1):
                w.part = "sand"
                w.plate(p + Z * 34 * q - Y * 20 * q, W.unit(at(0, 1, 0.75 * (1 if q else -0.2))), X, (45, 16, 36), W.BLUE if row % 4 == 0 and q == 0 else SAND)


def build(w):
    flower(w)
    coin(w)
    coat(w)
    small(w)
    bed(w)
    B.first(w, "vein", "petal", "hole rim", "small one", "coin", "coat", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "petal": {"pos": at(-420, 560, 760).tolist(), "target": at(-60, 380, -300).tolist(), "fov": 105},
    "small": {"pos": at(-820, -260, 720).tolist(), "target": at(0, -420, 300).tolist(), "fov": 108},
    "behind": {"pos": at(-420, 560, -900).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeWorm", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Starfish", "Mass"), ("Crab", "Charge"), ("Minnow", "Time"), ("Stingray", "Space"))]
HIVES = []
