"""A tortoise beetle on a leaf, under a shell you can see through, with the core for its body.

It pulls everything in under the edge, and then you can see everything.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tortoisebeetle"
SEED = 1146
NAME = "It Thinks It Is Hidden"
DESCRIPTION = "When anything comes near it pulls in its feet, and its feelers, and its head, and lets the shell down flat on the leaf all round, and nothing can get a claw under it. It is an excellent shell. It is also completely clear. You can see its feet. Nobody has liked to say. It has not got everything in yet, so there is still a gap under the edge at the front. Go in there, round the core between the legs, and out through one of the holes it has eaten in the leaf."
PARTS = {"nucleus": "Beetleball", "membrane": "Slowtown", "cytoplasm": ("Castaway", "even"), "sky": "Ithoughtitwasfifty"}
ORIGIN = {
    "maker": "a living tortoise beetle on a bindweed leaf",
    "today": "a shell is there so that nothing can see in",
    "needs": "a creature that shuts itself in under a window",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, BEETLE, GOLD = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


CY = -400.0


def dome(th, ph):
    """The shell. A little longer than it is wide, and turned up at the very edge."""
    s, c = math.sin(th), math.cos(th)
    lift = 60 * max(0.0, (th - 1.32) / 0.25)
    return at(1010 * s * math.cos(ph), CY + 900 * c * (0.62 + 0.38 * c) + lift, 830 * s * math.sin(ph))


def shell(w):
    rows = [0.10 + 0.105 * k for k in range(15)]
    for j, th in enumerate(rows):
        a = dome(th, 0.3); r = math.hypot(a[0], a[2])
        n = max(6, int(math.tau * r / 62))
        solid = th < 0.84
        rim = j >= 13
        if not solid and not rim and j % 3 != 1:                           # clear, but for a hoop now and then
            continue
        for i in range(n):
            ph = (i + 0.5 * (j % 2)) / n * math.tau
            p = dome(th, ph)
            t1 = W.unit(dome(th, ph + 0.02) - p); t2 = W.unit(dome(th + 0.02, ph) - p)
            nn = W.unit(np.cross(t1, t2)); nn = nn if nn[1] > 0 or nn @ p > 0 else -nn
            if solid:
                seam = abs(math.cos(ph)) < 0.10 + 0.04 / max(th, 0.1)
                w.part = "gold"
                w.plate(p, nn, t2, (math.tau * r / n * 0.86, 22, 78), W.BLUE if seam or j == 6 else GOLD)
            else:
                w.part = "rim" if rim else "hoop"
                w.plate(p, nn, t1, (40 if rim else 20, 20, math.tau * r / n * 0.84), (GOLD if j == 14 or i % 4 else W.BLUE) if rim else W.BLUE)
    for k in range(12):                                                    # the ribs that hold the window up
        ph = (k + 0.5) / 12 * math.tau
        P = np.array([dome(t, ph) for t in np.linspace(0.92, 1.46, 40)])
        w.part = "rib"
        w.rod(W.resample(P, 44), 20, 18, 38, lambda i, *_: GOLD if i % 5 == 4 else W.BLUE, normal=W.unit(P[20] * at(1, 1.4, 1)))


def belly(w):
    """What is under there: a body the size of the core, because it is the core, and a belly in seven rings."""
    for k in range(7):
        t = 1.20 + 0.20 * k
        r = 520 * math.sin(t); y = 500 * math.cos(t)
        n = max(6, int(math.tau * r / 60))
        for i in range(n):
            a = i / n * math.tau
            if math.sin(a) > 0.45 and k < 5:                               # open at the front, so the core shows
                continue
            d = at(math.cos(a) * math.sin(t), math.cos(t), math.sin(a) * math.sin(t))
            w.part = "belly"
            w.plate(at(r * math.cos(a), y, r * math.sin(a)), d, W.unit(np.cross(d, Y) + X * 1e-3), (62, 24, math.tau * r / n * 0.86), W.BLUE if k % 3 == 2 else BEETLE)


def legs(w):
    for m in (-1, 1):
        for j, a in enumerate((0.78, 0.02, -0.80)):
            d = at(m * math.cos(a), 0, math.sin(a))
            P = [d * 540 - Y * 190, d * 700 - Y * 40, d * 800 - Y * 260, d * 830 - Y * 520]
            R = W.resample(np.array([hold(p, 520, 1100) for p in B.bezier(P, 40)]), 42)
            w.part = "leg"
            w.rod(R, 72, 60, 38, lambda i, *_: W.BLUE if i % 5 == 4 else BEETLE, normal=np.cross(d, Y), taper=lambda t: 1.35 - 0.6 * t)
            for q in range(3):                                             # wide flat feet, with a grip on them
                w.part = "foot"
                w.plate(hold(R[-1] + d * (24 + 50 * q) - Y * 20, 520, 1120), Y, d, (118 - 14 * q, 26, 44), BEETLE if q % 2 == 0 else W.BLUE)


def head(w):
    h = at(0, -150, 600)
    w.part = "head"
    ball(w, h, (X, Y, Z), (190, 130, 120), 130, (42, 34, 42), lambda q, d: W.BLUE if q % 7 == 0 else BEETLE)
    for m in (-1, 1):
        o = W.unit(at(m * 0.72, 0.42, 0.62))
        c = h + at(m * 118, 52, 82)
        w.part = "eye"
        w.plate(c + o * 18, o, Y, (112, 28, 112), GOLD)
        w.plate(c + o * 42, o, Y, (50, 22, 50), W.BLUE)
        P = [h + at(m * 60, 90, 90), h + at(m * 190, 170, 190), h + at(m * 460, 200, 190), h + at(m * 700, 60, 60)]
        R = W.resample(np.array(B.bezier(P, 50)), 46)
        w.part = "feeler"
        w.rod(R, 30, 28, 38, lambda i, *_: W.BLUE if i % 2 else BEETLE, normal=Y, taper=lambda t: 0.75 + 0.9 * t)
        w.part = "jaw"
        w.rod([h + at(m * (62 - 14 * j), -84 - 26 * j, 104 + 10 * j) for j in range(3)], 34, 30, 28, GOLD, normal=Z)


HOLES = ((560, 330, 150), (-520, -420, 190), (-650, 260, 120), (330, -640, 130))


def leaf(w):
    def y(x, z):
        return -720 + 0.00010 * x * x + 26 * math.sin(z * 0.007) + (34 if abs(x) < 40 else 0)
    for i in range(-14, 15):
        for q in range(-12, 13):
            x, z = i * 72, q * 74 + 37 * (i % 2)
            half = 940 * math.sqrt(max(0.0, 1 - (z / 960) ** 2)) * (1 - 0.12 * z / 960)
            p = at(x, y(x, z), z)
            if abs(x) > half or np.linalg.norm(p) > 1130:
                continue
            if any(math.hypot(x - a, z - b) < r for a, b, r in HOLES):
                continue
            near = any(math.hypot(x - a, z - b) < r + 62 for a, b, r in HOLES)
            vein = i == 0 or (abs(z + 0.55 * abs(x)) % 260) < 62
            u = W.unit(at(72, y(x + 72, z) - y(x, z), 0)); v = W.unit(at(0, y(x, z + 72) - y(x, z), 72))
            w.part = "vein" if vein else "leaf"
            w.plate(p, W.unit(np.cross(v, u)), v, (62, 26 if vein else 18, 64), W.BLUE if vein or near else LEAF)


def build(w):
    head(w)
    belly(w)
    legs(w)
    shell(w)
    leaf(w)
    B.first(w, "eye", "jaw", "feeler", "head", "foot", "leg", "belly", "gold", "rim", "rib", "hoop", "vein", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, -40, 0).tolist(), "fov": 120},
    "under": {"pos": at(420, -420, 1010).tolist(), "target": at(0, -200, 300).tolist(), "fov": 108},
    "over": {"pos": at(640, 900, 440).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
    "behind": {"pos": at(-1080, 120, -380).tolist(), "target": at(0, -120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StarMoss", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Cassida", "Mass"), ("Ladybird", "Charge"), ("Ant", "Time"), ("Shieldbug", "Space"))]
HIVES = []
