"""A fish with a clear forehead, looking up through it, with the core where its thoughts would be.

The two things on the front that look like eyes are its nose.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "barreleye"
SEED = 1083
NAME = "You Can See What It Is Thinking"
DESCRIPTION = "The top of its head is glass. Its eyes are inside, two green barrels pointing straight up through its own forehead, so that it can lie in the dark and watch for something to eat going over. What look like two sad eyes at the front are its nostrils. The core is what is on its mind. Go in under the dome, round the barrels, and out along the back."
PARTS = {"nucleus": "Betterorworse", "membrane": "Drillrig", "cytoplasm": ("Uncorked", "clumps"), "sky": "Andhowdidthatmakeyoufeel"}
ORIGIN = {
    "maker": "a living barreleye, and the jelly that it steals its supper from",
    "today": "what is inside a creature cannot be seen from outside",
    "needs": "a creature that is clear in one place: whoever flies past can look in, see its crystal, and see whether it has noticed them",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SCALE, FIN, LENS = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



# the whole fish is turned, so that its face comes round towards the pilots
XX = W.unit(at(0.80, 0, -0.60))
ZZ = W.unit(at(0.60, 0, 0.80))


def lay(x, y, z):
    return XX * x + Y * y + ZZ * z


def fish(w):
    """A shell under the core and behind it. +XX is the tail, which is the left of the picture."""
    for q, d in enumerate(W.fibonacci(700)):
        x, y, z = d @ XX, d @ Y, d @ ZZ
        rim = 0.02 + 0.10 * x
        if y > rim or x > 0.80:
            continue
        r = 545 + 60 * max(0, -x) - 20 * abs(z)
        lip = y > rim - 0.13
        g = W.unit(-XX - d * (-XX @ d))
        w.part = "collar" if lip else "scale"
        w.plate(d * r, W.unit(d - XX * 0.12), g, (62, 34 if lip else 9, 62), W.BLUE if lip and q % 2 else FIN if lip else W.BLUE if q % 8 == 0 else SCALE)
    line = B.path(np.array(B.bezier([lay(470, -150, 0), lay(720, -150, 0), lay(900, -90, 0), lay(1055, -20, 0)], 40)))
    b = B.Body(line, [(0, 300), (0.35, 210), (0.75, 100), (1, 66)], [(0, 370), (0.35, 270), (0.75, 132), (1, 100)], back=Y)
    skin(w, b, 13, 60, 10, lambda s, f, i, q: ("scale", W.BLUE if (i + 2 * q) % 9 == 0 else SCALE))
    c, z, o, s_ = b.frame(1.0)
    for i in range(13):                                                    # a tail
        f = -1.05 + 2.1 * i / 12
        d = W.unit(z * math.cos(f) * 0.8 + o * math.sin(f) * 1.5)
        w.part = "tail"
        P = [hold(c + d * L, 500, 1138) for L in np.arange(40, 270, 40)]
        P = [p for j, p in enumerate(P) if j == 0 or np.linalg.norm(p - P[j - 1]) > 28]
        if len(P) > 1:
            w.rod(P, 36, 16, 37, W.BLUE if i % 4 == 0 else FIN, normal=s_)
    for m in (-1, 1):                                                      # broad fins, for staying exactly where it is
        root = lay(170, -330, 480 * m)
        for i in range(9):
            f = -0.5 + 1.5 * i / 8
            d = W.unit(lay(math.sin(f) * 0.9 + 0.1, -0.25 - 0.10 * i / 8, m * (0.35 + 0.8 * math.cos(f))))
            w.part = "fin"
            w.rod([hold(root + d * L, 500, 1135) for L in np.arange(50, 340, 45)], 26 + 8, 14, 42, W.BLUE if i % 4 == 0 else FIN, normal=W.unit(np.cross(d, XX + Y * 0.2)), taper=lambda t: 0.8 + 0.9 * t)
    for i in range(8):                                                     # one on its back
        w.part = "fin"
        base = b.frame(0.18 + 0.055 * i)
        w.rod([hold(base[0] + base[2] * (285 - 22 * i) + W.unit(base[2] + base[1] * 0.6) * L, 500, 1130) for L in np.arange(0, 190 - 12 * i, 40)], 30, 16, 37, FIN, normal=base[3])
    # the front of the face: a small mouth, and the nose that everybody takes for eyes
    w.part = "mouth"
    m0 = lay(-672, -190, 0)
    for k, r in enumerate((104, 86)):
        w.ring(m0 - XX * (6 + 34 * k), -XX, r, 40, 38, 26, FIN, face="axis")
    for m in (-1, 1):
        w.part = "nose"
        d = W.unit(lay(-0.80, -0.02, 0.46 * m))
        w.ring(d * 632, d, 54, 24, 36, 30, FIN, face="axis")
        w.ring(d * 642, d, 16, 16, 18, 30, W.BLUE, face="axis")


def eyes(w):
    """Two barrels, pointing up, with a green lens on each."""
    for m in (-1, 1):
        a = W.unit(lay(-0.12, 0.94, 0.26 * m))
        u, v = W.tangent_pair(a)
        for j in range(5):
            r = 104 - 5 * j
            n = 12
            for i in range(n):
                f = (i + 0.5 * (j % 2)) / n * math.tau
                d = u * math.cos(f) + v * math.sin(f)
                w.part = "barrel"
                w.plate(a * (458 + 41 * j) + d * r + lay(0, 0, 60 * m), d, a, (math.tau * r / n * 0.88, 20, 37), W.BLUE if j == 2 else LENS)
        for r, k in ((68, 0), (34, 18)):
            w.part = "lens"
            w.ring(a * (672 + k) + lay(0, 0, 60 * m), a, r, 34, 32, 34, LENS, face="axis")


def dome(w):
    """Hoops only: it is mostly not there."""
    c = lay(-30, 40, 0)
    for i in range(9):                                                     # from ear to ear
        a = -1.25 + 2.5 * i / 8
        P = []
        for t in np.linspace(0.06, math.pi - 0.06, 40):
            d = XX * math.sin(a) * math.sin(t) + Y * math.cos(a) * math.sin(t) + ZZ * math.cos(t)
            P.append(c + XX * (d @ XX) * 720 + Y * (d @ Y) * 800 + ZZ * (d @ ZZ) * 640)
        P = [p for p in P if p @ Y > 30]
        if len(P) > 3:
            w.part = "glass"
            w.rod(W.resample(np.array(P), 48), 15, 13, 46, W.BLUE, normal=None)
    for y in (0.30, 0.58, 0.82):
        r = math.sqrt(1 - y * y)
        w.part = "glass"
        w.rod(W.resample(np.array([c + XX * 720 * r * math.cos(t) + ZZ * 640 * r * math.sin(t) + Y * 800 * y for t in np.linspace(0.05, math.tau - 0.05, 90)]), 48), 13, 13, 44, W.BLUE)


def jelly(w):
    """It goes over, with everything that it has caught."""
    P = [hold(p, 930, 1105) for p in B.bezier([at(-900, 420, 420), at(-600, 900, 420), at(0, 1090, 300), at(560, 930, 330), at(840, 560, 420)], 90)]
    R = W.resample(np.array(P), 62)
    for i in range(1, len(R) - 1):
        g = W.unit(R[i + 1] - R[i - 1])
        o = W.unit(R[i])
        s = np.cross(g, o)
        w.part = "bell"
        for m in (-1, 1):
            w.plate(R[i] + s * m * 32, W.unit(o + s * m * 0.4), W.unit(g + s * m * 0.5), (34, 22, 46), LENS if i % 3 else W.BLUE)
        w.part = "sting"
        w.rod([hold(R[i] - o * (40 + 36 * k) + s * 16 * math.sin(k + i), 830, 1130) for k in range(3 + (i * 5) % 4)], 10, 12, 34, LENS)


def build(w):
    eyes(w)
    fish(w)
    dome(w)
    jelly(w)
    B.first(w, "lens", "barrel", "nose", "mouth", "tail", "fin", "collar", "glass", "scale", "bell", "sting")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-820, 200, 800).tolist(), "target": at(-200, 60, 0).tolist(), "fov": 108},
    "above": {"pos": at(-420, 760, 760).tolist(), "target": at(0, 260, 0).tolist(), "fov": 108},
    "tail": {"pos": at(1000, 260, 560).tolist(), "target": at(300, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "VenusBasket", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Radiolarian", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salp", "Space"), ("Lantern", "Charge"), ("Copepod", "Time"), ("Isopod", "Mass"))]
HIVES = []
