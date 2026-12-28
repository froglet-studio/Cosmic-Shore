"""A glass frog on the back of a leaf with the light behind it, and the core for its insides.

Seen from below you can see everything. He sits up all night with the eggs, and looks like one of them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "glassfrog"
SEED = 883
NAME = "You Can See His Supper"
DESCRIPTION = "A glass frog is green on top and clear underneath, and he is sitting on a leaf with the light on. The core is what he has inside, and you can see all of it. The eggs beside him are his, and he will be up all night with them. Fly in between the ribs and round the core, out by the elbow, then along the leaf from toe to toe."
PARTS = {"nucleus": "Everythingisfreshtoday", "membrane": "Shutthedoorplease", "cytoplasm": ("Reedbed", "even"), "sky": "Herons"}
ORIGIN = {
    "maker": "a living glass frog, a leaf and a night with no wind",
    "today": "nothing shows from outside what a creature has eaten",
    "needs": "a clear body: a creature whose skin is a few thin lines, so that a pilot can see the crystal inside it and whatever it ate last",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, SKIN, EGG = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def leaf(w):
    """Behind him. A pointed leaf with its veins showing."""
    def p(u, v):                                                           # u along, v across
        wd = 860 * math.sin(math.pi * min(1, 0.06 + 0.94 * u)) ** 0.62
        x, y = v * wd, 960 - 1950 * u
        r = math.hypot(x, y)
        return at(x, y, -560 + 0.00016 * r * r + 40 * abs(v))
    for i in range(21):
        for j in range(16):
            u, v = (i + 0.5) / 21, (j + 0.5) / 16 * 2 - 1
            c = p(u, v)
            if not 520 < np.linalg.norm(c) < 1110:
                continue
            a = p(u + 0.01, v) - p(u - 0.01, v)
            b = p(u, v + 0.01) - p(u, v - 0.01)
            vein = (i + int(abs(2 * j - 15) * 0.42)) % 4 == 0
            w.part = "leaf"
            w.plate(c, W.unit(np.cross(a, b)), W.unit(a), (np.linalg.norm(b) / 0.02 / 8 * 0.86, 10, np.linalg.norm(a) / 0.02 / 21 * 0.86), W.BLUE if vein or j in (7, 8) else LEAF)


def frog(w):
    # the clear body: hoops, wide at the shoulders and the hips
    for k, y in enumerate(np.linspace(-450, 400, 8)):
        r = math.sqrt(max(0.0, 520 ** 2 - (y * 0.86) ** 2)) + (40 if k in (1, 6) else 8)
        P = np.array([hold(at(r * 1.06 * math.sin(f), y, r * 0.98 * math.cos(f)), 500, 1100) for f in np.linspace(0, math.tau, 90)])
        R = W.resample(P, 44)
        for i in range(len(R) - 1):
            f = math.atan2(R[i][0], R[i][2])
            g = W.unit(R[(i + 1) % (len(R) - 1)] - R[i - 1 if i else len(R) - 2])
            front = abs(f) < 1.05
            if front and k in (2, 3, 4, 5):
                continue                                                   # the window
            back = abs(f) > 2.0
            if back and k in (2, 4):
                continue                                                   # the light comes in from behind
            w.part = "back" if back else "rib"
            w.plate(R[i], W.unit(R[i] - g * (R[i] @ g)), g, (56 if back else 17, 11, 39), SKIN if back else W.BLUE)
    # the head, over the top
    c = at(0, 690, 120)
    w.part = "head"
    ball(w, c, (X, Y, Z), (350, 165, 220), 170, (66, 13, 66), lambda q, d: W.BLUE if q % 9 == 0 else SKIN)
    w.part = "mouth"
    M = [at(300 * math.sin(f), 655 + 34 * math.cos(2.2 * f), 120 + 236 * math.cos(f)) for f in np.linspace(-1.2, 1.2, 30)]
    w.rod(W.resample(np.array(M), 34), 24, 22, 33, EGG, normal=Y)
    for m in (-1, 1):
        e = at(m * 225, 850, 210)
        w.part = "eye"
        ball(w, e, (X, Y, Z), (108, 108, 108), 100, (36, 24, 36), lambda q, d: LEAF if d @ W.unit(Z + X * m * 0.35) > 0.90 else EGG)
    # arms and legs, with a round pad on every toe
    for m in (-1, 1):
        arm = [at(m * 440, 360, 120), at(m * 640, 160, 330), at(m * 860, 230, 260), at(m * 850, 560, 40)]
        leg = [at(m * 380, -400, 40), at(m * 640, -160, 260), at(m * 900, -60, 220), at(m * 880, -330, 180), at(m * 620, -560, 160), at(m * 700, -780, 0)]
        for P, a, hand in ((arm, 58, at(m * 0.45, 0.85, -0.1)), (leg, 78, at(m * 0.75, -0.62, -0.1))):
            tube(w, [hold(q, 500, 1060) for q in P], [(0, a), (0.4, a * 0.74), (0.7, a * 0.60), (1, a * 0.44)], [(0, a), (0.4, a * 0.74), (0.7, a * 0.60), (1, a * 0.44)], 24, 40,
                 lambda s, f, i, q: ("limb", W.BLUE if i % 6 == 5 else SKIN), lo=490, hi=1100, thick=10)
            h = np.asarray(P[-1])
            u = W.unit(hand)
            v = np.cross(u, Z)
            for j in range(4):
                b = (j - 1.5) * 0.52
                d = u * math.cos(b) + v * math.sin(b)
                t = hold(h + d * 200 - Z * 20, 500, 1080)
                w.part = "toe"
                w.rod(W.resample(np.array([hold(h + (t - h) * x + Z * 26 * math.sin(math.pi * x), 500, 1085) for x in np.linspace(0.12, 0.86, 8)]), 32), 30, 20, 31, SKIN, normal=Z)
                w.part = "pad"
                for q in range(7):
                    f = math.tau * q / 6
                    dd = (X * math.cos(f) + Y * math.sin(f)) * (0 if q == 6 else 34)
                    w.plate(t + dd, Z, Y, (31, 34, 31), EGG)


def clutch(w):
    """His, on the leaf below him, each with somebody in it."""
    k = 0
    for i in range(7):
        for j in range(5):
            x, y = -170 + 62 * i + 31 * (j % 2), -640 - 56 * j
            if (x - 16) ** 2 / 230 ** 2 + (y + 750) ** 2 / 170 ** 2 > 1:
                continue
            p = hold(at(x * 1.5, y * 1.06, 70 - 30 * math.cos(i)), 560, 1080)
            w.part = "egg"
            ball(w, p, (X, Y, Z), (40, 40, 40), 22, (28, 17, 28), lambda q, d: W.BLUE if q % 5 == 0 else EGG)
            k += 1


def build(w):
    frog(w)
    clutch(w)
    leaf(w)
    B.first(w, "eye", "mouth", "head", "limb", "pad", "toe", "back", "rib", "egg", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 40, 1160).tolist(), "target": at(0, 10, 0).tolist(), "fov": 116},
    "face": {"pos": at(-460, 720, 960).tolist(), "target": at(0, 520, 0).tolist(), "fov": 92},
    "eggs": {"pos": at(420, -860, 780).tolist(), "target": at(0, -340, 0).tolist(), "fov": 100},
    "side": {"pos": at(-1050, 60, 420).tolist(), "target": at(0, 40, -100).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Heliconia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Mass"), ("Tadpole", "Time"), ("Firefly", "Charge"), ("LeafInsect", "Space"))]
HIVES = []
