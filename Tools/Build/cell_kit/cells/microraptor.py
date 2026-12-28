"""A microraptor coming down between the trees on four wings, with the core in the middle of them.

It was the size of a crow, and black, and shone.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "microraptor"
SEED = 1136
NAME = "Four Wings Seemed Like a Good Idea"
DESCRIPTION = "It had feathers on its arms, like anybody, and feathers on its legs just as long, and nowhere to put them when it was walking. Up a tree it was a different animal. It jumped, and put out everything it had, and steered with a fan on the end of a tail. Somebody tried two wings after that and it caught on. The core is what it is coming down round. Fly up between the legs, over the back, and out along an arm."
PARTS = {"nucleus": "Holdmyscarf", "membrane": "Dinoswamp", "cytoplasm": ("Feather", "streams"), "sky": "Overhang"}
ORIGIN = {
    "maker": "a living microraptor in a ginkgo wood",
    "today": "a creature that flies has two wings",
    "needs": "a creature that has a wing on every limb, and folds up whichever ones it is not using",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BODY, WING, LEAF = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def vane(w, part, P, chord, n, trail, face, tipk=1.0, coat=None):
    """A limb along P with long feathers off one side of it."""
    R = W.resample(np.array([hold(p, 500, 1085) for p in B.bezier(P, 90)]), 40)
    w.part = part + " arm"
    w.rod(R, 58, 44, 39, lambda i, *_: W.BLUE if i % 5 == 4 else BODY, normal=face, taper=lambda t: 1.35 - 0.7 * t)
    for i in range(n):
        t = (i + 0.5) / n
        j = t * (len(R) - 1); a = int(j)
        p = R[a] + (R[min(a + 1, len(R) - 1)] - R[a]) * (j - a)
        g = W.unit(R[min(a + 1, len(R) - 1)] - R[max(a - 1, 0)])
        tr = W.unit(trail - g * (trail @ g))
        tip = max(0.0, (t - 0.55) / 0.45)
        d = W.unit(tr * (1 - 0.62 * tip) + g * (0.30 + 0.85 * tip))
        nn = W.unit(np.cross(d, W.unit(np.cross(face, d))) * 1.0)
        nn = nn if nn @ face > 0 else -nn
        L = chord * (0.62 + 0.38 * math.sin(math.pi * min(1.0, 0.25 + 0.75 * t)))
        for q in range(5):
            u = (q + 0.5) / 5
            w.part = part + " feather"
            tint = LEAF if part == "hind" and q == 3 else WING
            w.plate(hold(p + d * (34 + L * u) + nn * (8 * (i % 2) - 26 * u), 480, 1134), nn, d, (np.linalg.norm(R[0] - R[-1]) / n * 1.05 * (1.0 if q < 4 else 0.7), 12, L / 5 * 0.9), W.BLUE if q == 4 or (i % 4 == 2 and q == 2) else tint)
    for i in range(n // 2):                                                # the short ones on top
        t = (i + 0.5) / (n // 2)
        a = int(t * (len(R) - 1)); g = W.unit(R[min(a + 1, len(R) - 1)] - R[max(a - 1, 0)]); tr = W.unit(trail - g * (trail @ g))
        w.part = part + " covert"
        w.plate(hold(R[a] + tr * 58 + face * 30, 480, 1134), face, tr, (56, 16, 78), BODY if i % 3 else W.BLUE)
    return R


def claws(w, e, d, s, k=1.0):
    for j in range(3):
        g = W.unit(d + s * (j - 1) * 0.5)
        w.part = "claw"
        w.rod([hold(e + g * (20 + 32 * q) * k - Z * 5 * q * q, 480, 1134) for q in range(4)], 28 * k, 24 * k, 31 * k, LEAF, normal=Z, taper=lambda t: 1.3 - 0.8 * t)


def raptor(w):
    b = B.Body(B.path([hold(p, 510, 1000) for p in (at(0, 530, -40), at(0, 610, 40), at(0, 740, 90), at(10, 850, 100), at(40, 930, 130), at(90, 985, 190))]), [(0, 74), (0.35, 118), (0.62, 128), (0.82, 70), (1, 60)], [(0, 66), (0.4, 100), (0.62, 108), (0.82, 66), (1, 58)], back=Z)
    skin(w, b, 17, 40, 17, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 3 else BODY))
    h = at(170, 985, 250)
    F = W.unit(at(0.88, -0.26, 0.40)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (80, 80, 108), 80, (34, 20, 34), lambda q, d: W.BLUE if q % 9 == 0 else BODY)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + S_ * m * 70 + V * 26 + F * 20, (S_, V, F), (34, 36, 36), 16, (22, 18, 22), LEAF)
    for dn, tilt in ((1, 0.02), (-1, -0.34)):
        d = W.unit(F + V * tilt)
        w.part = "snout"
        w.rod([hold(h + F * 84 + V * (18 * dn - 10) + d * (16 + 34 * j), 480, 1134) for j in range(5)], 66, 28, 32, BODY, normal=V, taper=lambda t: 1.1 - 0.5 * t)
        for j in range(4):
            w.part = "tooth"
            w.plate(hold(h + F * 84 + V * (18 * dn - 10 - 24 * dn) + d * (34 + 32 * j), 480, 1134), S_, V, (13, 40, 22), LEAF)
    for q in range(6):                                                     # a crest, for show
        w.part = "crest"
        w.rod([hold(h + V * 66 - F * (10 + 16 * q) + W.unit(V - F * (0.5 + 0.2 * q)) * (16 + 34 * j), 480, 1136) for j in range(3)], 26, 16, 32, WING if q % 2 else W.BLUE, normal=S_, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        R = vane(w, "fore", [at(m * 110, 830, 90), at(m * 330, 1010, 110), at(m * 640, 960, 110), at(m * 900, 660, 60), at(m * 1010, 420, 20)], 270, 24, at(-m * 0.55, -0.9, 0), W.unit(Z + Y * 0.1))
        claws(w, R[len(R) // 2] + Y * 40, W.unit(at(m * 0.5, 0.9, 0.3)), X, 1.0)
        R = vane(w, "hind", [at(m * 90, 560, 20), at(m * 460, 420, 150), at(m * 620, 60, 190), at(m * 560, -420, 170), at(m * 440, -800, 100)], 330, 22, at(m * 1.0, -0.75, 0), W.unit(Z - Y * 0.1))
        claws(w, R[-1], W.unit(at(-m * 0.3, -1, 0.3)), X, 1.3)


def rudder(w):
    P = [at(0, 530, -120), at(0, 420, -430), at(0, 0, -600), at(0, -480, -420), at(0, -760, -80), at(0, -960, 40)]
    R = W.resample(np.array([hold(p, 520, 1080) for p in B.bezier(P, 80)]), 40)
    w.part = "tail bone"
    w.rod(R, 52, 46, 39, lambda i, *_: W.BLUE if i % 4 == 3 else BODY, normal=X, taper=lambda t: 1.4 - 0.7 * t)
    e = at(0, -640, 90)
    for k in range(11):
        f = (k - 5) / 5
        d = W.unit(at(f * 1.05, -1 + 0.35 * abs(f), 0.05))
        L = 380 - 60 * abs(f)
        for j in range(6):
            w.part = "tail fan"
            w.plate(hold(e + d * (30 + L * (j + 0.5) / 6) + Z * 10 * (k % 2), 500, 1130), Z, d, (26 + 34 * math.sin(math.pi * (0.2 + 0.7 * j / 5)), 14, L / 6 * 0.9), LEAF if j == 4 else W.BLUE if j == 5 else WING)


def ginkgo(w):
    for sx, z0 in ((1, -420), (-1, -480)):
        P = [at(sx * 700, -860, z0 * 0.2), at(sx * 1000, -420, z0 * 0.6), at(sx * 940, 200, z0 * 1.2), at(sx * 520, 800, z0 * 1.2)]
        R = W.resample(np.array([hold(p, 1000, 1090) for p in B.bezier(P, 70)]), 46)
        w.part = "twig"
        w.rod(R, 40, 36, 45, LEAF, normal=Z, taper=lambda t: 1.4 - 0.8 * t)
        for i in range(2, len(R) - 1, 3):
            g = W.unit(R[i + 1] - R[i - 1]); o = W.unit(R[i])
            m = 1 if i % 2 else -1
            d = W.unit(np.cross(g, o) * m + g * 0.4 + Z * 0.2); s = np.cross(d, o)
            for r in range(3):                                             # a fan, with a slit in it
                for q in range(6):
                    f = (q - 2.5) / 2.5
                    if abs(f) < 0.25 and r == 2:
                        continue
                    a = f * 0.95
                    dd = d * math.cos(a) + s * math.sin(a)
                    w.part = "leaf"
                    w.plate(hold(R[i] + d * 60 + dd * (40 + 50 * r), 500, 1136), W.unit(o + dd * 0.2), dd, (20 + 17 * r, 20, 46), W.BLUE if r == 2 and q % 3 == 0 else LEAF)


def build(w):
    raptor(w)
    rudder(w)
    ginkgo(w)
    B.first(w, "eye", "tooth", "snout", "head", "claw", "body", "fore arm", "hind arm", "crest", "fore feather", "hind feather", "tail fan", "fore covert", "hind covert", "tail bone", "twig", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(560, 1000, 900).tolist(), "target": at(140, 860, 140).tolist(), "fov": 96},
    "wing": {"pos": at(1000, 120, 640).tolist(), "target": at(400, 240, 40).tolist(), "fov": 112},
    "behind": {"pos": at(-420, 520, -1000).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cycad", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MonkeyPuzzle", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Microraptor", "Mass"), ("Dragonfly", "Charge"), ("Lacewing", "Time"), ("Pterosaur", "Space"))]
HIVES = []
