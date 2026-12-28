"""A cowfish, which is a fish in a box with horns on, and the core is what is in the box.

Nobody has explained it to the fish either.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cowfish"
SEED = 1091
NAME = "It Came in the Box"
DESCRIPTION = "It is square. It has horns in front and horns behind, a small round mouth that is always about to ask something, and only the ends of it stick out. The box is bone and does not bend, so it gets about by waving a very small fin very fast. The core is inside. Go in through one of the six-sided windows and out by another."
PARTS = {"nucleus": "Koi", "membrane": "Thirdonedown", "cytoplasm": ("Eelgrass", "streams"), "sky": "Sheissittingstill"}
ORIGIN = {
    "maker": "living cowfish over a coral garden",
    "today": "a creature is its bones and what goes round them",
    "needs": "a creature with a hard box round it that can be flown into and not broken",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BOX, FINS, CORAL = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


H = (560, 470, 490)


def boxed(p):
    """From the side of a cube to the side of the fish."""
    k = 1 / (abs(p[0]) ** 7 + abs(p[1]) ** 7 + abs(p[2]) ** 7) ** (1 / 7)
    q = p * k
    n = np.sign(q) * np.abs(q) ** 6 / np.array(H)
    return at(q[0] * H[0], q[1] * H[1], q[2] * H[2]), W.unit(at(*n))


def six(a, b, s):
    """0 in the middle of a six-sided plate and 1 on its edge."""
    best = [9e9, 9e9]
    r = round(b / (s * 0.866))
    for j in (r - 1, r, r + 1):
        o = 0.5 * s * (j % 2)
        c = round((a - o) / s)
        for i in (c - 1, c, c + 1):
            d = math.hypot(a - o - i * s, b - j * s * 0.866)
            if d < best[0]:
                best = [d, best[0]]
            elif d < best[1]:
                best[1] = d
    return 1 - (best[1] - best[0]) / s


def crate(w):
    N = 25
    for ax in range(3):
        for sg in (-1, 1):
            for i in range(N):
                for j in range(N):
                    u, v = -1 + 2 * (i + 0.5) / N, -1 + 2 * (j + 0.5) / N
                    p = np.zeros(3)
                    p[ax] = sg
                    p[(ax + 1) % 3] = u
                    p[(ax + 2) % 3] = v
                    q, n = boxed(p)
                    p2 = p.copy(); p2[(ax + 1) % 3] += 0.05
                    t = boxed(p2)[0] - q
                    L = [H[(ax + 1) % 3], H[(ax + 2) % 3]]
                    e = six(u * L[0], v * L[1], 380)
                    edge = max(abs(u), abs(v)) > 0.86
                    if ax == 0 and sg > 0 and math.hypot(u * L[0] + 60, v * L[1]) < 120:   # his mouth is here
                        continue
                    window = ax in (2, ) or ax == 1 and sg < 0
                    if window and e < 0.74 and not edge:
                        continue
                    spot = not window and e > 0.80
                    w.part = "box"
                    w.plate(q, n, t - n * (t @ n), (2 * L[1] / N * 0.92, 7, 2 * L[0] / N * 0.92), W.BLUE if spot else BOX)


def horn(w, root, d, bend, L, part="horn"):
    P = [root, root + d * L * 0.5, root + d * L + bend]
    R = W.resample(np.array([hold(p, 480, 1135) for p in B.bezier(P, 24)]), 36)
    b = B.Body(B.path(R), [(0, 54), (0.5, 34), (1, 9)], None)
    skin(w, b, max(6, len(R)), 28, 30, lambda s, f, i, q: (part, W.BLUE if i % 3 == 0 else FINS))


def fan(w, c, d, n, L, half, rays, part, rows=None):
    s = np.cross(n, d)
    rows = rows or int(L / 42)
    for k in range(rays):
        a = -half + 2 * half * (k + 0.5) / rays
        e = d * math.cos(a) + s * math.sin(a)
        for q in range(rows):
            r = 34 + L * (q + 0.5) / rows
            w.part = part
            w.plate(hold(c + e * r + n * 16 * math.sin(4 * a + 0.02 * r), 480, 1138), n, e, (max(12, 2 * half * r / rays * 0.84), 34, L / rows * 0.90), W.BLUE if q == rows - 1 and k % 2 == 0 else FINS)


def ends(w):
    for m in (-1, 1):
        horn(w, at(470, 420, 330 * m), W.unit(at(0.85, 0.55, 0.12 * m)), at(40, 120, 0), 390)
        horn(w, at(-470, -420, 330 * m), W.unit(at(-0.92, -0.38, 0.10 * m)), at(-20, 60, 0), 380)
        e, n = boxed(np.array([0.70, 0.52, 1.0 * m]))                      # eyes high up on the corners
        w.part = "eye"
        ball(w, e + n * 26, (X, Y, Z), (112, 112, 70), 84, (36, 20, 36), lambda q, d: W.BLUE if math.hypot(d[0], d[1]) < 0.42 else CORAL, keep=lambda d: d[2] * m > -0.2)
        w.ring(e + n * 40, W.unit(Z * m), 136, 30, 28, 28, FINS, face="axis")
        c, n = boxed(np.array([-0.42, -0.42, 1.0 * m]))
        fan(w, c + n * 20, W.unit(at(-0.80, 0.10, 0.62 * m)), W.unit(at(0.62, 0, 0.80 * m)), 250, 0.62, 7, "side fin")
    c = at(560, -60, 0)
    for k, (r, d) in enumerate(((104, 20), (92, 62), (84, 104), (100, 140))):   # lips
        w.part = "lips"
        w.ring(c + X * d, X, r, 40, 36, 36, W.BLUE if k == 2 else CORAL if k == 3 else BOX)
    L = [at(-540 - 38 * i, 20, 0) for i in range(8)]
    b = B.Body(B.path(np.array(L)), [(0, 118), (0.5, 70), (1, 60)], None)
    skin(w, b, 7, 34, 16, lambda s, f, i, q: ("stalk", W.BLUE if i % 3 == 0 else BOX))
    fan(w, at(-800, 20, 0), -X, Z, 270, 0.80, 9, "tail")
    fan(w, at(-430, 480, 0), W.unit(at(-0.45, 1, 0)), Z, 190, 0.55, 6, "top fin")
    fan(w, at(-430, -490, 0), W.unit(at(-0.35, -1, 0)), Z, 170, 0.55, 6, "under fin")


def coral(w):
    rng = np.random.default_rng(1091)

    def grow(p, d, L, r, depth):
        q = hold(p + d * L, 640, 1120)
        n = max(2, int(L / 40))
        w.part = "coral"
        w.rod([p + (q - p) * t for t in np.linspace(0, 1, n + 1)], r * 2.6, r * 2.6, L / n * 0.96, W.BLUE if depth == 0 else CORAL)
        if depth:
            k = 3 if depth > 1 else 2
            for i in range(k):
                e = W.unit(d + rng.normal(size=3) * 0.55 - W.unit(q) * 0.35)
                grow(q, e, L * 0.74, r * 0.78, depth - 1)
    for x, z in ((-560, 420), (-120, 520), (330, 470), (640, 120), (-760, -60), (120, -480), (-360, -520), (560, -420)):
        p = W.unit(at(x, -900, z)) * 1105
        grow(p, W.unit(-p + Y * 200 + rng.normal(size=3) * 160), 150, 24, 3)


def little(w, c, F, g):
    """And one that came in a smaller box."""
    U = W.unit(Y - F * (Y @ F))
    S_ = np.cross(U, F)
    for sg in (-1, 1):
        for A, B_, C in ((S_, F, U), (U, F, S_)):
            for i in (-1, 1):
                for j in (-1, 1):
                    w.part = "little one"
                    w.plate(c + A * sg * 72 * g + B_ * i * 40 * g + C * j * 34 * g, A, B_, (62 * g, 18, 74 * g), BOX if i * j > 0 else W.BLUE)
    for m in (-1, 1):
        w.rod([c + F * 84 * g + S_ * m * 50 * g + U * 72 * g + (F + U * 0.6) * q for q in (0, 34 * g, 68 * g)], 20, 18, 34 * g, FINS, normal=U)
        w.plate(c - F * 118 * g + U * m * 22 * g, S_, W.unit(-F + U * m * 0.7), (24 * g, 14, 60 * g), FINS)


def build(w):
    ends(w)
    crate(w)
    little(w, at(-560, 600, 480), W.unit(at(0.9, -0.1, 0.2)), 1.0)
    little(w, at(-300, 790, 420), W.unit(at(0.8, 0.2, -0.3)), 0.8)
    coral(w)
    B.first(w, "eye", "lips", "horn", "side fin", "top fin", "under fin", "stalk", "tail", "little one", "box", "coral")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(1000, 120, 560).tolist(), "target": at(260, 40, 0).tolist(), "fov": 110},
    "behind": {"pos": at(-980, 330, 520).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
    "under": {"pos": at(330, -560, 940).tolist(), "target": at(0, -120, 0).tolist(), "fov": 110},
}
FLORA = [
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Seahorse", "Space"), ("Starfish", "Mass"), ("Minnow", "Time"), ("Crab", "Charge"))]
HIVES = []
