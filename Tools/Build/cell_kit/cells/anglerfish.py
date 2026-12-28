"""An anglerfish with the core for her lamp, seen from where the small fish see it.

Her mouth is a bowl round the lower and back half of the core, and its rim is teeth: long, thin, and leaning in. Two small eyes look
over the top. The rod comes from between them and arches over to the light, which hangs in a tassel of threads.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "anglerfish"
SEED = 239
NAME = "The Lamp"
DESCRIPTION = "Far down, the core is a lamp, and somebody is holding it. Follow the rod back from the light, slip in between teeth as long as towers, and look round the inside of the mouth before you leave."
PARTS = {"nucleus": "Anglerfish", "membrane": "Lighthouse", "cytoplasm": ("Reef", "clumps"), "sky": "Thatisabigone"}
ORIGIN = {
    "maker": "a living fish that hung its own light in front of its mouth",
    "today": "small creatures gather at a light and are safe there",
    "needs": "a lure: a light that a creature carries and draws others to, so that not every light can be trusted",
}
Y = W.unit(np.array([-0.10, 0.99, 0.02]))
Z = W.unit(np.array([0.95, 0.0, 0.30]) - Y * (np.array([0.95, 0.0, 0.30]) @ Y))      # the way she faces
X = np.cross(Y, Z)
SKIN, TOOTH, GUM = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
N = W.unit(Z * 0.80 + Y * 0.60)                          # the way the mouth opens
U = W.unit(Y - N * (Y @ N))                              # toward the top lip


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=470.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def bowl(q, a, r):
    """q round from the throat (pi/2 is the lip), a from the top lip."""
    return (-N * math.cos(q) + (U * math.cos(a) + X * math.sin(a)) * math.sin(q)) * r


def lip(a):
    """The top lip is drawn back a little, and the corners droop."""
    return 1.56 - 0.26 * math.cos(a) - 0.06 * math.cos(2 * a)


def mouth(w):
    rows = 15
    for i in range(rows):
        t = (i + 0.5) / rows
        n = max(6, int(math.tau * math.sin(0.22 + 1.28 * t) * 860 / 62))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) / n * math.tau
            q = 0.22 + (lip(a) - 0.22) * t
            p = bowl(q, a, 860)
            g = bowl(q + 0.01, a, 860) - p
            x = 860 * math.sin(q) * math.tau / n
            ridge = i % 5 == 2
            w.part = "gum"                               # the inside, in ridges
            w.plate(p * (0.965 if ridge else 1.0), W.unit(p), g, (x * 0.88, 34 if ridge else 14, 860 * (lip(a) - 0.22) / rows * 0.88), GUM if ridge else W.BLUE)
    w.part = "throat"
    for i in range(3):
        w.ring(bowl(0, 0, 880 + 60 * i), N, 178 - 34 * i, 60, 20, 18 - 3 * i, W.BLUE if i % 2 else GUM, face="out")
    rng = np.random.default_rng(SEED)
    rows = 13
    for i in range(rows):                                # the outside: loose dark skin, plate over plate, with warts
        t = (i + 0.5) / rows
        n = max(6, int(math.tau * math.sin(0.30 + 1.2 * t) * 1040 / 84))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) / n * math.tau
            q = 0.30 + (lip(a) + 0.02 - 0.30) * t
            r = 1040 - 90 * t ** 3 + 16 * math.sin(3 * a + 5 * q)
            p = bowl(q, a, r)
            g = W.unit(bowl(q + 0.01, a, r) - p) + W.unit(p) * 0.12
            o = W.unit(p)
            g = W.unit(g)
            w.part = "skin"
            w.plate(p, W.unit(o - g * (o @ g)), g, (r * math.sin(q) * math.tau / n * 0.90, 8, r * (lip(a) - 0.30) / rows * 1.05), SKIN)
            if rng.random() < 0.16:
                w.part = "wart"
                w.plate(p + o * 34, W.unit(np.cross(o, g)), o, (26, 26, 60), GUM)
    n = 74
    for k in range(n):                                   # the lip itself
        a = (k + 0.5) / n * math.tau
        p = bowl(lip(a) + 0.03, a, 905)
        e = bowl(lip(a) + 0.03, a + 0.01, 905) - p
        w.part = "lip"
        w.plate(p, W.unit(p), e, (76, 44, 905 * math.tau / n * 0.88), GUM)


def teeth(w):
    rng = np.random.default_rng(SEED + 1)
    w.part = "tooth"
    for row, (n, r, long) in enumerate(((25, 880, 1.0), (21, 830, 0.55))):
        for k in range(n):
            a = (k + 0.5 + rng.uniform(-0.25, 0.25)) / n * math.tau
            L = long * (rng.uniform(270, 420) + 190 * abs(math.cos(a)) ** 3)
            root = bowl(lip(a) - 0.04 - 0.16 * row, a, r)
            inn = W.unit(-(U * math.cos(a) + X * math.sin(a)))
            g = W.unit(N * 0.90 + inn * (0.34 + 0.2 * row))
            P = B.path([hold(root + g * L * t + inn * L * 0.34 * t * t, 505, 1140) for t in np.linspace(0, 1, 8)] , 24)
            b = B.Body(P, [(0, 48 * long ** 0.5), (0.4, 32 * long ** 0.5), (1, 5)])
            b.lay(w, max(4, int(L / 52)), 34, TOOTH, thick=17, stagger=0.5, fill=0.9)


def lamp(w):
    brow = bowl(1.30, 0, 1000)
    A = [brow, brow + W.unit(brow) * 100 + N * 160, at(0, 1080, 250), at(0, 900, 560), at(0, 620, 330), at(0, 500, 60)]
    P = B.path([A[0]] + [hold(p, 490, 1120) for p in A[1:]], 60)
    w.part = "rod"
    B.Body(P, [(0, 60), (0.3, 34), (0.9, 22), (1, 30)]).lay(w, 34, 28, lambda s, f, i, k: W.BLUE if i % 5 == 4 else SKIN, thick=12, stagger=0.5)
    w.part = "thread"                                    # the tassel: threads that fall round the core and curl at the end
    for k in range(30):
        a = k * math.tau / 30
        L = 1.5 + 0.55 * math.sin(3 * a) + 0.35 * (k % 2)
        go = X * math.sin(a) + Z * math.cos(a)
        Q = [B.over(Y, go + np.cross(Y, go) * 0.35 * math.sin(3 * t), 0.10 + L * t, 474 + 20 * t + 70 * max(0, t - 0.8) * 5 * (t - 0.8) * 5) for t in np.linspace(0, 1, 15)]
        w.rod(Q, 16, 11, 50, TOOTH if k % 2 else GUM, normal=W.unit, taper=lambda t: 1.3 - 0.6 * t)
        w.plate(hold(Q[-1]), W.unit(Q[-1]), W.unit(Q[-1] - Q[-2]), (34, 16, 34), TOOTH)
    for m in (-1, 1):
        w.part = "eye"
        p = bowl(1.46, m * 0.52, 985)
        n = W.unit(N * 0.9 + X * m * 0.35 - W.unit(p) * 0.15)
        B.Body(lambda s: p - n * 60 + n * 120 * s, [(0, 190), (0.6, 168), (1, 138)], back=Y).lay(w, 3, 44, SKIN, thick=13, stagger=0.5)
        w.ring(p + n * 58, n, 28, 56, 20, 8, W.BLUE, face="axis")
        w.ring(p + n * 46, n, 84, 52, 18, 16, TOOTH, face="axis")
        w.ring(p + n * 28, n, 138, 48, 24, 22, GUM, face="axis")
        w.part = "fin"                                   # ragged rays behind the corner of the mouth
        for k in range(9):
            b = m * (1.75 + 0.10 * k)
            root = bowl(1.12 + 0.03 * k, b, 1030)
            g = W.unit(X * m * 0.9 - Y * (0.5 - 0.10 * k) - N * (0.1 * k))
            g = W.unit(g - W.unit(root) * (g @ W.unit(root)) * 0.9)
            L = 330 - 14 * abs(k - 4) ** 1.5
            R = [hold(root + g * L * t, hi=1140) for t in np.linspace(0, 1, 7)]
            w.rod(R, 40, 11, 54, GUM if k % 2 else SKIN, normal=W.unit(root), taper=lambda t: 1.2 - 0.6 * t)


def prey(w):
    """Small fish in one curved shoal, coming in toward the light from the side it can be seen from."""
    w.part = "prey"
    for j in range(3):
        for k in range(40):
            t = k / 39
            a = 0.5 + 2.1 * j + 1.15 * t
            q = 0.30 + 1.0 * t
            r = 1060 - 460 * t ** 1.4 + 30 * math.sin(k * 2.4)
            f = lambda t: hold((N * math.cos(0.45 + 0.75 * t) + (U * math.cos(0.4 + 2.1 * j + 1.5 * t) + X * math.sin(0.4 + 2.1 * j + 1.5 * t)) * math.sin(0.45 + 0.75 * t)) * (1030 - 440 * (1 - t) ** 1.2), 530, 1030)
            p, g = f(1 - t), W.unit(f(max(0, 0.98 - t)) - f(1 - t))
            u, v = W.tangent_pair(g)
            p = p + (u * math.sin(k * 2.4) + v * math.cos(k * 2.4)) * (26 + 34 * (1 - t))
            if np.linalg.norm(p) < 480:
                continue
            o = W.unit(np.cross(g, Y))
            w.plate(p, o, g, (17, 16, 44), GUM)
            w.plate(p + g * 27, o, g, (10, 11, 18), GUM)
            w.plate(p - g * 32, o, W.unit(Y - g * (Y @ g)), (12, 6, 32), GUM)


def build(w):
    mouth(w)
    teeth(w)
    lamp(w)
    prey(w)
    B.first(w, "lip", "eye", "tooth")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.WATER, 9, air=(560, 1080))
    B.plots(w, W.LEDGE, 6, air=(640, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1090 + Y * 390 + X * 90).tolist(), "target": (-Y * 10).tolist(), "fov": 108},
    "side": {"pos": (X * 930 + Z * 640 + Y * 130).tolist(), "target": (Y * 60 - Z * 60).tolist(), "fov": 106},
    "teeth": {"pos": (Z * 960 - Y * 160 - X * 560).tolist(), "target": (-Y * 330 - Z * 60).tolist(), "fov": 96},
    "inside": {"pos": (-N * 640 + X * 420 + U * 60).tolist(), "target": (N * 420 - X * 160).tolist(), "fov": 104},
}
FLORA = [
    {"species": "TubeWorm", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "GhostBells", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Radiolarian", "element": "Charge", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Anglerfish", "Time"), ("Anglerfish", "Mass"), ("Krill", "Time"), ("Copepod", "Charge"), ("Lantern", "Space"))]
HIVES = []
