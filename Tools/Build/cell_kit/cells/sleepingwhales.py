"""Seven sperm whales asleep, standing on their tails round the core, with the light coming down between them.

Nobody knew that they did this until a boat drifted into some.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sleepingwhales"
SEED = 1082
NAME = "Mind You Do Not Wake Them"
DESCRIPTION = "They sleep standing up, heads towards the light, all together and perfectly still, like stones that somebody has set in a ring. It lasts about ten minutes, and that is all the sleep they get before they have to breathe. The core is in the middle with them. There is a small one. Go round slowly, close to the heads, and down past the tails, and try not to bump into anybody."
PARTS = {"nucleus": "Whalewatch", "membrane": "Whaleinside", "cytoplasm": ("Glide", "layers"), "sky": "Moonroad"}
ORIGIN = {
    "maker": "living sperm whales, and the squid that they were up all night with",
    "today": "a creature is always doing something",
    "needs": "a creature that stops: it hangs still for a while and can be flown among, as long as nobody touches it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WHALE, SEA, LIGHT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


#      degrees round the core (90 is towards the pilots), how far out, how high its middle is, how long, how far it has turned
POD = [(8, 740, 30, 1.0, 0.3), (172, 750, -40, 1.04, 2.7), (34, 850, -160, 0.80, 0.9), (147, 860, 120, 0.76, 2.0), (212, 700, 60, 1.05, 3.9), (268, 690, -70, 1.10, 4.8), (324, 720, 100, 1.0, 5.6)]


def whale(w, n, az, out, mid, size, face):
    a = math.radians(az)
    c = at(out * math.cos(a), mid, out * math.sin(a))
    F = at(math.cos(face), 0, math.sin(face))                              # the way its belly faces
    L = 1120 * size
    lean = at(0.05 * math.sin(n * 2.1), 0, 0.05 * math.cos(n * 1.7))
    U = W.unit(Y + lean)
    line = B.path(np.array([hold(c + U * L * (0.5 - s) + F * 26 * math.sin(s * 5), 480, 1105) for s in np.linspace(0, 1, 40)]))
    k = size
    b = B.Body(line, [(0, 110 * k), (0.03, 118 * k), (0.12, 118 * k), (0.34, 114 * k), (0.5, 112 * k), (0.72, 66 * k), (0.92, 26 * k), (1, 22 * k)],
               [(0, 140 * k), (0.03, 150 * k), (0.12, 148 * k), (0.34, 138 * k), (0.5, 122 * k), (0.72, 76 * k), (0.92, 38 * k), (1, 32 * k)], back=-F)

    def look(s, f, i, q):
        # wrinkled behind the head like something that has been too long in the bath
        return "whale", W.BLUE if s > 0.36 and s < 0.8 and (i % 3 == 0) and q % 3 else WHALE
    skin(w, b, int(27 * size), 45, 7, look)
    c0, z0, o0, s0 = b.frame(0.0)
    w.part = "brow"
    for r in (24, 62, 98):
        w.ring(c0 - z0 * (8 if r > 70 else 16), z0, r * k, 38, 34, 22, WHALE, face="axis")
    for j in range(9):                                                     # a jaw much too narrow for it
        s = 0.045 + 0.030 * j
        cc, z, o, s_ = b.frame(s)
        t = float(np.interp(s, [0, 0.03, 0.12, 0.32], [140, 150, 148, 138])) * k
        w.part = "jaw"
        w.plate(hold(cc - o * (t + 20), 450, 1130), -o, z, (30 * k, 26, 32 * k), W.BLUE)
    for m in (-1, 1):
        cc, z, o, s_ = b.frame(0.30)
        wd = 114 * k
        w.part = "eye"
        e = cc + s_ * m * (wd + 12) - o * 58 * k
        if n == 4 and m > 0 or n == 0 and m < 0:                           # one of them is not asleep
            w.ring(e, s_ * m, 27, 16, 22, 22, LIGHT, face="axis")
            w.plate(e + s_ * m * 6, s_ * m, z, (16, 24, 16), W.BLUE)
        else:
            w.rod([e + z * x + o * (-0.010 * x * x) for x in (-34, -12, 12, 34)], 12, 20, 20, LIGHT, normal=s_ * m)
        cc, z, o, s_ = b.frame(0.40)
        w.part = "flipper"
        for j in range(3):
            d = W.unit(s_ * m * 0.45 - o * 0.35 + z)
            w.plate(hold(cc + s_ * m * (116 * k + 14) - o * 50 * k + d * (22 + 42 * j) * k, 450, 1130), W.unit(np.cross(d, o)), d, (62 * k - 12 * j, 18, 38 * k), WHALE)
    cc, z, o, s_ = b.frame(1.0)
    for m in (-1, 1):                                                      # flukes
        for j in range(5):
            wide = (62, 74, 66, 48, 26)[j] * k
            w.part = "fluke"
            w.plate(hold(cc + z * (26 + 9 * j) * k + s_ * m * (20 + 41 * j) * k, 450, 1132), o, W.unit(s_ * m + z * 0.25), (wide, 18, 38 * k), WHALE)


def light(w):
    """Shafts, from the top, between them."""
    rng = np.random.default_rng(11)
    for i in range(17):
        a = i / 17 * math.tau + 0.2
        r = 250 + 210 * ((i * 5) % 4) / 3
        top = at(r * math.cos(a) * 1.15, 930 - 0.12 * r, r * math.sin(a) * 1.15)
        d = W.unit(at(0.22, -1, 0.10))
        L = 380 + 260 * ((i * 7) % 5) / 4
        P = [top + d * t for t in np.arange(0, L, 46)]
        P = [p for p in P if 470 < np.linalg.norm(p) < 1120]
        if len(P) > 2:
            w.part = "shaft"
            w.rod(P, 46, 40, 43, LIGHT if i % 7 else W.BLUE, normal=W.unit(at(math.cos(a), 0, math.sin(a))), taper=lambda t: 1.3 - 0.9 * t)


def surface(w):
    for row in range(9):
        r = 60 + 62 * row
        n = max(5, int(math.tau * r / 92))
        for i in range(n):
            a = (i + 0.5 * (row % 2)) / n * math.tau
            p = at(r * math.cos(a), 0, r * math.sin(a))
            h = 1062 + 20 * math.sin(4 * a + row * 1.4)
            p = at(p @ X, math.sqrt(max(0, h * h - r * r)), p @ Z)
            if (i * 3 + row * 5) % 7 < 2:
                continue
            w.part = "sea"
            w.plate(p, W.unit(p + at(60 * math.sin(3 * a), 0, 60 * math.cos(2 * a + row))), W.unit(np.cross(p, at(math.cos(a), 0.1, math.sin(a)))), (64, 14, 80), LIGHT if row < 3 and i % 3 == 0 else SEA)


def ledge(w):
    """A long way down."""
    for q, d in enumerate(W.fibonacci(700)):
        if d @ Y > -0.72:
            continue
        w.part = "deep"
        w.plate(d * (1080 + 34 * math.sin(d @ X * 9 + 2 * math.sin(d @ Z * 7))), d, W.unit(np.cross(d, X)), (78, 14, 80), W.BLUE if q % 9 == 0 else SEA)


def build(w):
    for n, (az, out, mid, size, face) in enumerate(POD):
        whale(w, n, az, out, mid, size, face)
    whale(w, 9, 96, 760, -520, 0.36, 1.2)                                  # and the small one
    light(w)
    surface(w)
    ledge(w)
    B.first(w, "eye", "jaw", "flipper", "fluke", "brow", "whale", "shaft", "sea", "deep")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "heads": {"pos": at(-420, 720, 700).tolist(), "target": at(60, 0, -60).tolist(), "fov": 112},
    "among": {"pos": at(1000, 120, 520).tolist(), "target": at(-200, 60, 0).tolist(), "fov": 112},
    "tails": {"pos": at(120, -640, 860).tolist(), "target": at(0, 40, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "SeaPen", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaFan", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Whale", "Mass"), ("Squid", "Charge"), ("Krill", "Time"), ("BigfinSquid", "Space"))]
HIVES = []
