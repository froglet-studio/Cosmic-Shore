"""A sea squirt sitting on a rock, with the core inside it, and one of its children still swimming about.

It was going to be something. It sat down instead.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "seasquirt"
SEED = 1143
NAME = "It Used to Have a Brain"
DESCRIPTION = "When it was small it had an eye and a tail and a brain, and went about looking for somewhere to live. It found this rock. It put its head down on it, and stuck, and had no further use for a brain, and ate it. It has been very comfortable since. Water comes in at the top and goes out at the side, and nothing else is expected of it. The core got in with the water. Go in at the big spout, down past the core through the slits, and out at the other."
PARTS = {"nucleus": "SeedHead", "membrane": "Hundredstrokes", "cytoplasm": ("Spore", "streams"), "sky": "Backintheday"}
ORIGIN = {
    "maker": "a living sea squirt on a harbour wall",
    "today": "a creature has a head at one end and goes about",
    "needs": "a creature that is young and quick, and then chooses a place, and turns into a jar",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COAT, BASKET, ROCK = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


IN_ = W.unit(at(0.10, 1.0, 0.10))
OUT = W.unit(at(-0.86, 0.50, 0.18))


def coat_r(d):
    """How far out the jar is, in a direction. It rises into each of its two spouts."""
    r = 640.0 - 40 * d[1] + 16 * math.sin(5 * math.atan2(d[2], d[0]) + 3 * d[1])
    for s, w_, h in ((IN_, 0.62, 330), (OUT, 0.52, 300)):
        c = math.acos(max(-1.0, min(1.0, float(d @ s))))
        r += h * max(0.0, 1 - (c / w_)) ** 1.25
    return r


def jar(w):
    rows = 27
    for j in range(rows):                                                  # hoops, up and down
        th = (j + 0.5) / rows * math.pi
        n = max(4, int(round(math.tau * math.sin(th) * 640 / 74)))
        for i in range(n):
            ph = (i + 0.5 * (j % 2)) / n * math.tau
            d = at(math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph))
            if d @ IN_ > math.cos(0.30) or d @ OUT > math.cos(0.27):
                continue
            front = d @ W.unit(at(0.18, -0.12, 0.98))
            if front > 0.80:                                               # the coat is clear here, so leave it out
                continue
            r = coat_r(d)
            e = 0.05
            t1 = W.unit(np.cross(d, Y) if abs(d @ Y) < 0.95 else X); t2 = np.cross(d, t1)
            p = d * r
            a = W.unit(d + t1 * e); b = W.unit(d + t2 * e)
            nn = W.unit(np.cross(a * coat_r(a) - p, b * coat_r(b) - p))
            nn = nn if nn @ d > 0 else -nn
            g = W.unit(b * coat_r(b) - p)
            w.part = "coat"
            w.plate(hold(p, 520, 1110), nn, g, (math.tau * math.sin(th) * r / n * 0.84, 14, math.pi * r / rows * 0.84), W.BLUE if (i + 2 * j) % 7 == 0 else COAT)


def spouts(w):
    for s, r0, L, k in ((IN_, 236, 1, 8), (OUT, 205, 1, 6)):
        u = W.unit(np.cross(s, Z)); v = np.cross(s, u)
        for row in range(3):
            rr = r0 + 14 * row
            n = 32
            for i in range(n):
                a = i / n * math.tau
                lob = 26 * abs(math.sin(a * k / 2))
                d = u * math.cos(a) + v * math.sin(a)
                w.part = "lip"
                p = s * (838 + 52 * row + (lob if row == 2 else 0)) + d * (rr + (22 if row == 2 else 0))
                w.plate(hold(p, 520, 1130), W.unit(d + s * 0.2), s, (math.tau * rr / n * 0.86, 24, 46), W.BLUE if row == 1 and i % 2 else BASKET if row == 2 else COAT)
        for i in range(k):                                                 # and an eyespot for each lobe, from habit
            a = (i + 0.5) / k * math.tau
            d = u * math.cos(a) + v * math.sin(a)
            w.part = "spot"
            w.plate(hold(s * 1010 + d * (r0 + 66), 520, 1138), W.unit(s + d * 0.6), d, (34, 24, 34), ROCK)


def basket(w):
    """What it does all day: a sieve, the shape of a bag, round the core."""
    n = 26
    for i in range(n):
        ph = i / n * math.tau
        th = np.arange(0.62, 2.62, 0.082)
        pts = []
        for t in th:
            a = ph + 0.55 * math.sin(t * 1.6)
            pts.append(at(math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)) * (478 + 12 * math.cos(3 * t)))
        for j in range(1, len(pts)):
            g = W.unit(pts[j] - pts[j - 1])
            w.part = "basket"
            w.plate(pts[j], W.unit(pts[j]), g, (26, 24, 37), W.BLUE if j % 6 == 0 else BASKET)
    for t in (0.55, 1.18, 1.96, 2.66):
        r = 498 * math.sin(t); m = int(math.tau * r / 44)
        for i in range(m):
            a = i / m * math.tau
            d = at(math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a))
            w.part = "hoop"
            w.plate(d * 506, d, W.unit(np.cross(d, Y)), (24, 24, 38), W.BLUE if i % 4 == 0 else BASKET)


def rock(w):
    for i in range(300):
        a = i * W.GOLDEN; t = 0.66 * (i + 0.5) / 300
        c = 1 - t; s = math.sqrt(1 - c * c)
        d = at(s * math.cos(a), -c, s * math.sin(a))
        r = 905 + 70 * math.sin(3.1 * a) * s + 60 * math.sin(7 * s + 2 * a)
        if s < 0.30:
            r = 760
        w.part = "rock"
        n_ = W.unit(-d + 0.35 * at(math.sin(i * 2.1), 0, math.cos(i * 3.3)))
        w.plate(hold(d * r, 700, 1120), n_, W.unit(np.cross(n_, at(1, 0.2, 0.3))), (92, 22, 92), W.BLUE if i % 8 == 0 else ROCK)
    for k in range(9):                                                     # where it has hold of it
        a = k / 9 * math.tau
        P = [at(330 * math.cos(a), -560, 330 * math.sin(a)), at(430 * math.cos(a + 0.2), -720, 430 * math.sin(a + 0.2)), at(610 * math.cos(a + 0.5), -740, 610 * math.sin(a + 0.5))]
        w.part = "root"
        w.rod(W.resample(np.array([hold(p, 560, 1080) for p in B.bezier(P, 30)]), 40), 58, 40, 38, lambda i, *_: W.BLUE if i % 4 == 3 else COAT, normal=Y, taper=lambda t: 1.3 - 0.8 * t)


def child(w):
    """This is what it was. It has an eye. It has plans."""
    P = [at(-560, -330, 860), at(-760, -230, 690), at(-950, -330, 420), at(-1010, -220, 130), at(-1020, -260, -120)]
    R = W.resample(np.array([hold(p, 700, 1080) for p in B.bezier(P, 80)]), 38)
    b = B.Body(B.path(R), [(0, 44), (0.10, 92), (0.24, 100), (0.36, 46), (0.6, 30), (1, 16)], [(0, 44), (0.10, 88), (0.24, 92), (0.36, 42), (0.6, 28), (1, 15)], back=Y)
    skin(w, b, len(R), 38, 17, lambda s, f, i, q: ("child", W.BLUE if i % 4 == 3 else BASKET))
    for i in range(int(len(R) * 0.42), len(R) - 1):
        for m in (0, math.pi):
            s = i / (len(R) - 1); o = b.out(s, m)
            w.part = "child fin"
            w.plate(hold(b.at(s, m, 26), 520, 1138), W.unit(np.cross(o, R[i + 1] - R[i])), o, (34, 12, 48), W.BLUE if i % 2 else COAT)
    for m in (-1, 1):
        c = b.at(0.13, m * 1.1, 10); o = b.out(0.13, m * 1.1)
        w.part = "child eye"
        w.plate(hold(c + o * 14, 520, 1138), o, Y, (58, 26, 58), ROCK)
        w.plate(hold(c + o * 36, 520, 1138), o, Y, (28, 20, 28), W.BLUE)


def build(w):
    basket(w)
    spouts(w)
    child(w)
    jar(w)
    rock(w)
    B.first(w, "child eye", "spot", "lip", "child", "child fin", "hoop", "basket", "coat", "root", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "top": {"pos": at(260, 1090, 560).tolist(), "target": at(20, 300, 0).tolist(), "fov": 104},
    "child": {"pos": at(-300, 120, 1130).tolist(), "target": at(-820, -260, 420).tolist(), "fov": 100},
    "side": {"pos": at(-1080, 420, 300).tolist(), "target": at(0, 40, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Copepod", "Charge"), ("Salp", "Time"), ("Crab", "Space"))]
HIVES = []
