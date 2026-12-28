"""A badger at its own front door with the core in its paws, wondering who is going to clean this up.

Badgers carry their bedding out to air on dry mornings, and take the old straw away. This one has just finished.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import Bigger, ball, skin
import room
import world as W

KEY = "badger"
SEED = 653
NAME = "It Had Just Swept"
DESCRIPTION = "Something round has rolled down the hill and stopped in a badger's front door, just after it had swept. It has both paws on the core and is looking at you. Fly in past the claws, over the stripes from nose to neck, and round the tunnel behind, where the clean straw is."
PARTS = {"nucleus": "Everythingisfreshtoday", "membrane": "Itgoesonlikethat", "cytoplasm": ("Hibernation", "even"), "sky": "Onetoplease"}
ORIGIN = {
    "maker": "a living badger, its hundred year old front door, and somebody at the top of the hill",
    "today": "no creature has a place that is its own",
    "needs": "a home: a creature that digs one, keeps it clean, carries out whatever does not belong there, and comes to the door when anything arrives",
}
Y = W.unit(np.array([0.0, 0.99, 0.12]))
Z = W.unit(np.array([0.12, 0.0, -0.99]) - Y * (np.array([0.12, 0.0, -0.99]) @ Y))
X = np.cross(Y, Z)
WHITE, DARK, EARTH = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def head(w):
    """The mask: white, with a black stripe through each eye from the nose to the back of the head."""
    c = at(0, 720, 290)
    w = Bigger(w, c, 1.32)
    look = W.unit(Z * 0.66 - Y * 0.75)
    up = W.unit(Y - look * (Y @ look))
    ax = (X, up, look)
    nose = c + look * 330 - up * 40
    for m in (-1, 1):
        w.part = "eye"
        e = c + X * m * 104 + up * 74 + look * 150
        o = W.unit(X * m * 0.45 + up * 0.55 + look * 0.7)
        w.plate(e + o * 30, o, up, (42, 16, 42), W.BLUE)
        w.ring(e + o * 14, o, 46, 24, 18, 10, EARTH, face="axis")
        w.part = "ear"
        q = c + X * m * 190 + up * 96 + look * 20
        n = W.unit(Z * 0.9 - Y * 0.25 + X * m * 0.3)
        w.ring(q, n, 50, 34, 20, 11, DARK, face="axis")
        w.plate(q + n * 12, n, X, (46, 14, 46), WHITE)
    w.part = "nose"
    ball(w, nose, ax, (56, 40, 40), 34, (28, 14, 26), DARK, lambda d: d[2] > -0.35)
    muzzle = B.Body(B.path([c + look * 60 - up * 20, c + look * 190 - up * 34, c + look * 316 - up * 44], 20), [(0, 176), (0.5, 104), (1, 60)], [(0, 150), (0.5, 88), (1, 50)], back=up)
    def snout(s, f, i, q):
        stripe = 0.42 < abs(f) < 1.12
        return ("stripe", DARK) if stripe else ("chin", EARTH if i % 3 == 1 else DARK) if abs(f) > 2.2 else ("mask", WHITE)
    skin(w, muzzle, 9, 34, 17, snout)
    w.part = "mask"
    for q, d in enumerate(W.fibonacci(330)):
        if d[2] > 0.62 or d[1] < -0.8:
            continue
        p = c + X * d[0] * 220 + up * d[1] * 184 + look * d[2] * 190
        out = W.unit(X * d[0] / 220 + up * d[1] / 184 + look * d[2] / 190)
        stripe = 0.26 < abs(d[0]) < 0.66 and d[1] > -0.25
        w.part = "stripe" if stripe or d[1] < -0.45 else "mask"
        w.plate(p, out, W.unit(up - out * (up @ out) + X * 1e-3), (40, 17, 42), DARK if stripe or d[1] < -0.45 else WHITE)
    w.part = "whisker"
    for m in (-1, 1):
        for j in range(4):
            g = W.unit(X * m + up * 0.24 * (j - 1.5) + look * 0.15)
            w.rod([c + look * 262 - up * 40 + X * m * 78 + g * e for e in (10, 60, 110)], 10, 9, 46, W.BLUE, normal=look)


def paws(w):
    """Five long claws on each. It could have the hill down by Thursday."""
    for m in (-1, 1):
        arm = B.Body(B.path(B.bezier([at(m * 330, 470, -120), at(m * 760, 330, 80), at(m * 760, -60, 330), at(m * 500, -190, 420)], 40), 30), [(0, 150), (0.4, 130), (0.8, 100), (1, 92)], [(0, 150), (0.4, 130), (0.8, 100), (1, 84)], back=Z)
        w.part = "arm"
        B.tufts(w, arm, 20, 48, lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else DARK, along=1, out=0.12, long=1.5, thick=17, seed=4 + m)
        c = at(m * 440, -215, 455)
        g0 = W.unit(-X * m * 0.80 + Y * 0.10 + Z * 0.30)
        o = W.unit(c)
        o = W.unit(o - g0 * (o @ g0))
        s_ = np.cross(o, g0)
        w.part = "paw"
        ball(w, c, (s_, o, g0), (112, 52, 92), 64, (40, 18, 40), DARK)
        for j in range(5):
            u = (j - 2) * 0.30
            g = W.unit(g0 * math.cos(u) + s_ * math.sin(u))
            r = c + s_ * (j - 2) * 46 + g * 82
            w.part = "paw"
            w.rod([r, r + g * 38], 42, 40, 40, DARK, normal=o)
            w.part = "claw"
            w.rod([hold(r + g * e + o * (26 * math.sin(e / 60)), 476, 1120) for e in (74, 116, 158, 196)], 25, 23, 41, WHITE, normal=o, taper=lambda v: 1.25 - 0.75 * v)
    back_ = B.Body(B.path([at(0, 540, -240), at(0, 300, -620), at(0, -200, -760)], 30), [(0, 300), (0.5, 380), (1, 300)], [(0, 170), (0.5, 160), (1, 130)], back=Y)
    w.part = "back"
    B.tufts(w, back_, 18, 58, lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 13 == 0 else DARK, along=1, out=0.12, long=1.5, thick=17, seed=9)


def door(w):
    """The mouth of the tunnel, worn smooth at the bottom, and the heap outside that a hundred years of digging leaves."""
    for i in range(6):
        z = -470 + 88 * i
        r = 905 + 24 * i - (70 if i == 0 else 0)
        n = int(2 * math.pi * r / 74)
        for j in range(n):
            f = 2 * math.pi * (j + 0.5 * (i % 2)) / n
            d = X * math.sin(f) + Y * math.cos(f)
            rr = r + 40 + 34 * math.sin(f * 5 + i) + 20 * math.sin(f * 11)
            p = d * rr + Z * z
            if np.linalg.norm(p) > 1130:
                p = p * 1130 / np.linalg.norm(p)
            if (i * 5 + j * 3) % 17 == 0:
                continue
            w.part = "earth"
            w.plate(p, W.unit(-d + Z * 0.35 + X * 0.2 * math.sin(j)), np.cross(Z, d), (62, 21, 74), W.BLUE if (i + j) % 7 == 0 else EARTH)
    rng = np.random.default_rng(3)
    for k in range(13):                                                    # roots over the door
        f = -1.2 + 2.4 * k / 12
        d = X * math.sin(f) + Y * math.cos(f)
        P = B.bezier([d * 1040 + Z * 60, d * 960 + Z * 190, d * rng.uniform(800, 930) + Z * rng.uniform(170, 260) - Y * rng.uniform(40, 170) + X * rng.uniform(-60, 60)], 14)
        w.part = "root"
        w.rod(W.resample(np.array([hold(p, 500, 1130) for p in P]), 40), 22, 20, 38, EARTH if k % 3 else W.BLUE, normal=Z, taper=lambda u: 1.3 - 0.9 * u)
    for k in range(110):                                                   # and the straw, put out to air
        a = k * W.GOLDEN
        r = 640 * math.sqrt((k + 0.5) / 110)
        p = at(r * math.sin(a), -800 + 0.00020 * r * r - 60 * (k % 3), 300 + 0.62 * r * math.cos(a))
        if not 560 < np.linalg.norm(p) < 1110:
            continue
        g = W.unit(X * math.cos(k * 1.9) + Z * math.sin(k * 1.9) + Y * 0.18 * math.sin(k * 3.1))
        w.part = "straw"
        w.rod([p + g * e for e in (-84, -42, 0, 42, 84)], 22, 19, 40, WHITE if k % 4 else EARTH, normal=Y)


def build(w):
    head(w)
    paws(w)
    door(w)
    B.first(w, "eye", "nose", "claw", "ear", "whisker", "stripe", "mask", "chin", "paw", "arm", "back", "root", "straw", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1160).tolist(), "target": at(0, 40, 0).tolist(), "fov": 110},
    "face": {"pos": at(120, 330, 1100).tolist(), "target": at(0, 560, 380).tolist(), "fov": 96},
    "claws": {"pos": at(-560, 160, 980).tolist(), "target": at(-300, -200, 400).tolist(), "fov": 92},
    "straw": {"pos": at(420, -480, 1000).tolist(), "target": at(-120, -700, 200).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Foxglove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Earthstar", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Badger", "Mass"), ("Badger", "Time"), ("Hedgehog", "Space"), ("Weevil", "Charge"))]
HIVES = []
