"""A tarantula getting out of its own skin, with the core where it has just been.

It does this lying on its back. The old one is left with its legs in the air.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tarantula"
SEED = 1076
NAME = "It Has Left Itself Behind"
DESCRIPTION = "Every so often a tarantula gets too big for its skin. It lies on its back, the lid comes off, and it pulls all eight legs out of all eight legs at once, like somebody getting out of eight wellingtons. The old skin stays where it was, hairs and all, with the core inside. Fly through the empty one. The full one is underneath, waiting to go hard."
PARTS = {"nucleus": "Magnifier", "membrane": "Spiders", "cytoplasm": ("Underarock", "even"), "sky": "Itwasthisbig"}
ORIGIN = {
    "maker": "a living tarantula, and all the ones that it has been before",
    "today": "a creature is one body for as long as it lives",
    "needs": "a creature that leaves its old body standing: an empty shell with every hair on it, that anything smaller can move into",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HUSK, NEW, HAIR = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def leg(w, root, out, up, L, r, dom, part, hairs=0, curl=1.0, seed=0):
    """Up, over the knee and down to a soft foot."""
    K = [root, root + out * L * 0.30 + up * L * 0.40, root + out * L * 0.72 + up * L * 0.38 * curl, root + out * L * 0.86 + up * L * (0.38 - 0.42 * curl)]
    R = W.resample(np.array([hold(p, 470, 1122) for p in B.bezier(K, 40)]), 44)
    b = B.Body(B.path(np.array([hold(p, 470, 1122) for p in B.bezier(K, 40)])), [(0, r), (0.4, r * 0.94), (0.8, r * 0.66), (1, r * 0.70)], None, back=np.cross(out, up))

    def look(s, f, i, q):
        joint = min(abs(s - j) for j in (0.22, 0.42, 0.64, 0.84)) < 0.035
        return (part, HAIR if joint else W.BLUE if (i * 3 + q) % 11 == 0 else dom)
    skin(w, b, max(6, int(len(R) * 0.95)), 34, 9, look)
    for j in range(hairs):
        s = 0.12 + 0.80 * j / max(1, hairs - 1)
        c, z, o, s_ = b.frame(s)
        f = 2.4 * j + seed
        d = W.unit(o * math.cos(f) + s_ * math.sin(f) + z * 0.45)
        w.part = "hair"
        w.plate(hold(c + d * (r + 34), 450, 1138), z, d, (10, 24, 52), HAIR)


def husk(w):
    """Open at the front, where the lid came off. The core sits in it."""
    for q, d in enumerate(W.fibonacci(520)):
        x, y, z = d @ X, d @ Y, d @ Z
        if z > 0.42 or y > 0.90:
            continue
        rim = z > 0.27
        r = 500 + 44 * abs(x)
        g = W.unit(np.cross(d, Y))
        w.part = "rim" if rim else "shell"
        w.plate(d * r, d, g, (58, 34 if rim else 7, 60), HAIR if rim else W.BLUE if q % 14 == 0 else HUSK)
    for m in (-1, 1):
        for j in range(4):                                                 # the legs that nobody is in, in the air
            a = math.radians((62, 24, -14, -52)[j])
            out = W.unit(at(m * math.cos(a), math.sin(a), 0.10))
            root = out * 560 + Z * (150 - 40 * j)
            leg(w, root, W.unit(out * 0.75 + Z * 0.25), Z, 540, 62, HUSK, "old leg", hairs=9, curl=0.55, seed=j)


def lid(w):
    """It is still on its hinge."""
    c, n = at(0, 760, 520), W.unit(at(0, 0.62, 0.78))
    a, b_ = W.tangent_pair(n)
    for ring_ in range(5):
        r = 40 + 48 * ring_
        k = max(5, int(math.tau * r / 54))
        for i in range(k):
            f = (i + 0.5 * (ring_ % 2)) / k * math.tau
            d = a * math.cos(f) + b_ * math.sin(f)
            w.part = "lid"
            w.plate(hold(c + d * r - n * 0.00080 * r * r, 520, 1130), W.unit(n + d * 0.0016 * r), d, (math.tau * r / k * 0.88, 22, 43), HAIR if ring_ == 4 else HUSK if i % 4 else W.BLUE)
    for m in (-1, 1):                                                      # with the eyes still in it
        for j in range(4):
            w.part = "eye"
            w.ring(hold(c + a * m * (22 + 30 * (j % 2)) + b_ * (-30 + 30 * (j // 2)) + n * 34, 500, 1135), n, 13, 12, 13, 18, NEW, face="axis")


def spider(w):
    """The same animal, two sizes bigger, resting on the wall behind and above its old self."""
    c = at(0, -700, -560)
    U = -W.unit(c)
    F = W.unit(at(0, 0.75, -0.62) - U * (at(0, 0.75, -0.62) @ U))
    S_ = np.cross(U, F)
    return c, U, F, S_


def fresh(w):
    c = at(20, -800, 250)
    U = -W.unit(c)
    F = W.unit(Z * 1.0 + Y * 0.0 - U * (Z @ U))
    S_ = np.cross(U, F)
    w.part = "belly"
    ball(w, c - F * 250 - U * 14, (S_, U, F), (176, 128, 210), 190, (42, 18, 42), lambda q, d: W.BLUE if d[1] > 0.5 and q % 4 == 0 else NEW)
    w.part = "chest"
    ball(w, c + F * 72, (S_, U, F), (128, 78, 128), 104, (38, 18, 38), lambda q, d: W.BLUE if q % 7 == 0 else NEW)
    for m in (-1, 1):
        w.part = "fang"
        ball(w, c + F * 218 + S_ * m * 46 + U * 14, (S_, U, F), (38, 44, 58), 24, (28, 20, 28), HAIR)
        w.plate(c + F * 280 + S_ * m * 46 - U * 34, F, U, (18, 22, 58), W.BLUE)
        for j in range(3):
            w.part = "new eye"
            w.plate(c + F * (138 - 6 * j) + S_ * m * (14 + 24 * j) + U * 92, W.unit(U + F * 0.6), S_, (17, 20, 17), HUSK)
        for j in range(5):                                                 # four legs and a feeler
            a = (1.18, 0.72, 0.16, -0.38, -0.86)[j]
            out = W.unit(S_ * m * math.cos(a) + F * math.sin(a))
            root = c + F * 60 + out * 132
            leg(w, root, out, U, (330, 520, 500, 500, 540)[j], (30, 46, 46, 46, 46)[j], NEW, "new leg", hairs=0 if j == 0 else 7, curl=1.05, seed=2 * j)


def build(w):
    husk(w)
    lid(w)
    fresh(w)
    B.first(w, "eye", "new eye", "fang", "new leg", "belly", "chest", "lid", "rim", "old leg", "hair", "shell")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "new": {"pos": at(520, -460, 960).tolist(), "target": at(0, -720, 160).tolist(), "fov": 108},
    "inside": {"pos": at(-240, 420, 860).tolist(), "target": at(0, 0, 0).tolist(), "fov": 104},
    "side": {"pos": at(-1080, 160, 320).tolist(), "target": at(-100, -160, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PricklyPear", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Stapelia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Lithops", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Trapdoor", "Mass"), ("Grasshopper", "Time"), ("Hornet", "Charge"), ("Harvestman", "Space"))]
HIVES = []
