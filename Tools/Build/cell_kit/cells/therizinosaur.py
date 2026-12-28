"""A therizinosaur with its claws all round the core, reaching past it for a leaf.

The claws are as long as a person. They are for salad.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "therizinosaur"
SEED = 1152
NAME = "It Is a Vegetarian"
DESCRIPTION = "When they dug up the claws, and only the claws, they were very worried. Each is as long as a person, and curved, and there are six. They drew it in the dark, with its mouth open. Then they found some more of it. It had a small head, and a large stomach, and little teeth for leaves, and the claws were for pulling the branch down. It is reaching for some now. It has not noticed that the core is in the way. Go in between any two claws, round the core, out under its arm, and up the neck."
PARTS = {"nucleus": "Hippopotamus", "membrane": "Dinoswamp", "cytoplasm": ("Longstare", "even"), "sky": "Leafcarriers"}
ORIGIN = {
    "maker": "a living therizinosaur in a ginkgo wood",
    "today": "claws are for catching what runs away",
    "needs": "a creature with the worst claws there ever were, that uses them for picking leaves",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TREE, FEATHER, CLAW = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def beast(w):
    P = curve([at(-560, -480, -300), at(-730, -300, -150), at(-790, 0, -40), at(-690, 330, 20), at(-560, 560, 40)], 640, 860)
    b = B.Body(B.path(P), [(0, 200), (0.3, 270), (0.6, 250), (1, 130)], [(0, 190), (0.3, 270), (0.6, 240), (1, 120)], back=W.unit(at(-1, 0.2, 0)))
    skin(w, b, 23, 54, 12, lambda s, f, i, q: ("body", W.BLUE if (i % 4 == 3 or abs(f) > 2.6) else FEATHER))
    N = curve([at(-560, 540, 40), at(-430, 790, 60), at(-120, 960, 90), at(210, 930, 130), at(400, 780, 190)], 600, 1000)
    n_ = B.Body(B.path(N), [(0, 125), (0.4, 78), (1, 62)], [(0, 120), (0.4, 76), (1, 62)], back=Y)
    skin(w, n_, len(N), 42, 18, lambda s, f, i, q: ("neck", W.BLUE if i % 5 == 4 else FEATHER))
    h = N[-1] + W.unit(at(0.75, -0.5, 0.25)) * 50
    F = W.unit(at(0.80, -0.42, 0.42)); V = W.unit(Y - F * (Y @ F)); S_ = np.cross(V, F)
    w.part = "head"
    ball(w, h, (S_, V, F), (96, 100, 130), 90, (38, 22, 38), lambda q, d: W.BLUE if q % 8 == 0 else FEATHER)
    for v, k in ((14, 4), (-52, 3)):                                       # a small mouth, a bit open
        w.part = "beak"
        w.rod([hold(h + F * (100 + 36 * j) + V * (v - (4 if v > 0 else 14) * j), 480, 1134) for j in range(k + 1)], 104, 34, 34, lambda j, *_: CLAW if j else W.BLUE, normal=V, taper=lambda t: 1.1 - 0.6 * t)
    for m in (-1, 1):
        c = h + S_ * m * 84 + V * 40 + F * 40; o = W.unit(S_ * m + V * 0.3 + F * 0.2)
        w.part = "eye"
        w.plate(hold(c + o * 14, 480, 1138), o, V, (62, 26, 62), CLAW)
        w.plate(hold(c + o * 36, 480, 1138), o, V, (24, 18, 24), W.BLUE)
    for i in range(3, 21):                                                 # a ruff all down its back
        s = i / 22
        for f in (-0.75, -0.25, 0.25, 0.75):
            o = b.out(s, f); g = W.unit(b.path(max(0, s - 0.03)) - b.path(s)); d = W.unit(o + g * 1.0)
            w.part = "ruff"
            w.rod([hold(b.at(s, f, 20) + d * (18 + 38 * j), 480, 1134) for j in range(4)], 40, 14, 37, lambda j, *_: W.BLUE if j == 1 else FEATHER, normal=o, taper=lambda t: 1.2 - 0.8 * t)
    for z in (-1, 1):                                                      # legs, and a tail to lean on
        R = curve([at(-600, -400, -170 + 200 * z), at(-440, -560, -120 + 250 * z), at(-600, -720, -90 + 260 * z), at(-520, -850, -60 + 270 * z)], 640, 1060)
        k = [(0, 125), (0.4, 88), (0.7, 58), (1, 62)]
        skin(w, B.Body(B.path(R), k, k, back=X), len(R), 48, 20, lambda s, f, i, q: ("leg", W.BLUE if i % 4 == 3 else FEATHER))
        for t in range(3):
            w.part = "toe"
            w.rod([hold(R[-1] + at(30 + 32 * j, -18, (t - 1) * (24 + 14 * j)), 480, 1130) for j in range(5)], 40, 34, 32, lambda j, *_: CLAW if j > 2 else FEATHER, normal=Y, taper=lambda t: 1.2 - 0.6 * t)
    T = curve([at(-560, -470, -330), at(-420, -560, -620), at(-120, -620, -800), at(240, -560, -860), at(480, -420, -840)], 640, 1080)
    k = [(0, 170), (0.5, 84), (1, 26)]
    skin(w, B.Body(B.path(T), k, k, back=Y), len(T), 48, 12, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else FEATHER))


def arms(w):
    for z in (-1, 1):
        R = curve([at(-600, 330, 190 * z), at(-690, 60, 400 * z), at(-520, 30, 560 * z), at(-370, 100, 610 * z)], 560, 1000)
        k = [(0, 110), (0.4, 78), (1, 84)]
        b = B.Body(B.path(R), k, k, back=Y)
        skin(w, b, len(R), 44, 20, lambda s, f, i, q: ("arm", W.BLUE if i % 5 == 4 else FEATHER))
        for i in range(4, len(R) - 3):                                     # sleeves
            w.part = "sleeve"
            w.rod([hold(R[i] - Y * (80 + 36 * j) - X * 10 * j, 480, 1134) for j in range(4 + i % 2)], 34, 14, 35, lambda j, *_: W.BLUE if j == 2 else FEATHER, normal=Z, taper=lambda t: 1.15 - 0.7 * t)
        for q, (y1, y2) in enumerate(((330, 210), (60, -130), (-230, -470))):   # three each, and here they are
            C = curve([R[-1] + at(20, 60 - 60 * q, 0), at(-130, y1, 640 * z), at(220, (y1 * 0.6 + y2 * 0.4) + 60, 640 * z), at(540, y2, 480 * z), at(700, y2 - 170, 230 * z)], 520, 1050, 38)
            c = B.Body(B.path(C), [(0, 34), (0.3, 30), (1, 9)], [(0, 66), (0.3, 52), (1, 12)], back=Y)
            skin(w, c, len(C), 44, 30, lambda s, f, i, q: ("claw", W.BLUE if (i % 8 == 7 or abs(f) > 2.7) else CLAW))


def ginkgo(w):
    """What all this is about."""
    R = curve([at(820, -720, -240), at(880, -350, -160), at(930, 60, -40), at(830, 420, 60), at(640, 690, 130), at(560, 800, 160)], 760, 1080)
    k = [(0, 88), (0.5, 58), (1, 26)]
    skin(w, B.Body(B.path(R), k, k, back=X), len(R), 42, 26, lambda s, f, i, q: ("bough", W.BLUE if (i * 2 + q) % 6 == 0 else TREE))
    n = 0
    for i in range(8, len(R), 2):
        for e in range(3):
            a = n * W.GOLDEN; n += 1
            d = W.unit(at(-0.3 + math.cos(a), 0.7 * math.sin(a), 0.9 * math.sin(a * 1.7)))
            c = hold(R[i] + d * 130, 560, 1080)
            fan(w, c, d, W.unit(at(math.sin(a), 0.6, math.cos(a))))
    for i in range(70):                                                    # and some on the ground
        a = i * W.GOLDEN; r = 740 * math.sqrt((i + 0.5) / 70)
        fan(w, at(r * math.cos(a), -825 + 20 * math.sin(i), r * math.sin(a)), at(math.cos(i * 2.4), 0.1, math.sin(i * 2.4)), Y)


def fan(w, c, d, n_):
    d = W.unit(d); n_ = W.unit(n_ - d * (n_ @ d) + 1e-4 * X); s_ = np.cross(d, n_)
    for q in range(5):
        a = (q - 2) * 0.42
        g = d * math.cos(a) + s_ * math.sin(a)
        w.part = "fan"
        for j in range(2):
            w.plate(hold(c + g * (46 + 42 * j), 480, 1134), n_, g, (22 + 18 * j, 13, 38), W.BLUE if (q == 2 and j) else TREE)


def build(w):
    arms(w)
    beast(w)
    ginkgo(w)
    B.first(w, "eye", "claw", "beak", "toe", "head", "neck", "arm", "leg", "body", "sleeve", "ruff", "bough", "fan")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(420, 560, 960).tolist(), "target": at(180, 820, 100).tolist(), "fov": 92},
    "claws": {"pos": at(880, -60, 720).tolist(), "target": at(100, 0, 200).tolist(), "fov": 112},
    "back": {"pos": at(-760, 520, -740).tolist(), "target": at(-120, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ginkgo", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cycad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Horsetail", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TreeFern", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Pterosaur", "Mass"), ("Dragonfly", "Charge"), ("Beetle", "Time"), ("Microraptor", "Space"))]
HIVES = []
