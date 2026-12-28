"""A garden snail with the core inside its shell, and the road it has laid behind it.

The shell is one band wound five times, with daylight between the turns and an open hole on the far side. Its foot is a flat wave of
muscle under the core, its eyes are out on the ends of two long stalks, and its trail goes right round the cell in loops.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "snail"
SEED = 277
NAME = "No Hurry"
DESCRIPTION = "A snail has the core for its shell. Go in at the hole on the far side and wind out between the turns, slide under its foot, and see how far back its silver road goes."
PARTS = {"nucleus": "Hermitcrab", "membrane": "Nestingdolls", "cytoplasm": ("Afterrain", "layers"), "sky": "Stillgoing"}
ORIGIN = {
    "maker": "a living snail out for a walk after rain",
    "today": "every creature here is quick, and the slow ones are plants",
    "needs": "a road: a trail that a creature lays down and a vessel can ride, faster than it could fly beside it",
}
Y = W.unit(np.array([0.10, 0.98, 0.16]))
Z = W.unit(np.array([0.80, 0.0, 0.60]) - Y * (np.array([0.80, 0.0, 0.60]) @ Y))      # the way it is going
X = np.cross(Y, Z)
SHELL, FLESH, ROAD = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
TURNS = 4.6


def hold(p, lo=462.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def shell_at(u, v, lift=0.0):
    """u along the band from the tip of the shell to its mouth, v across it from -1 to 1. The shell winds round X."""
    a = -2.1 + math.tau * TURNS * (u - 1)
    q = 0.10 + 1.95 * u + 0.185 * v * (0.35 + 0.65 * u ** 0.5)
    r = 690 - 205 * min(1, u * 1.35) ** 0.8 + 52 * math.sqrt(max(0, 1 - 0.85 * v * v)) * (0.4 + 0.6 * u) + 120 * max(0, u - 0.93) / 0.07 * (0.5 + 0.5 * abs(v))
    d = X * math.cos(q) + (Y * math.cos(a) + Z * math.sin(a)) * math.sin(q)
    return d * (r + lift)


def shell(w):
    w.part = "shell"
    u, k = 0.012, 0
    while u < 0.998:
        step = 46 / np.linalg.norm(shell_at(u + 0.0005, 0) - shell_at(u - 0.0005, 0)) * 0.001
        wide = np.linalg.norm(shell_at(u, 0.95) - shell_at(u, -0.95))
        n = max(2, int(round(wide / 40)))
        for i in range(n):
            v = -0.95 + 1.9 * (i + 0.5) / n
            across, along = shell_at(u, v + 0.05) - shell_at(u, v - 0.05), shell_at(u + 0.0005, v) - shell_at(u - 0.0005, v)
            band = abs(v + 0.12) < 0.22 or v > 0.72
            dom = W.BLUE if k % 9 == 8 else FLESH if band else SHELL
            w.plate(shell_at(u, v), np.cross(along, across), along, (np.linalg.norm(across) / 0.1 * 1.9 / n * 0.88, 17, np.linalg.norm(along) / 0.001 * step * 0.88), dom)
        u += step
        k += 1
    w.part = "lip"
    for i in range(12):
        v = -1 + 2 * (i + 0.5) / 12
        across = shell_at(1, v + 0.05) - shell_at(1, v - 0.05)
        along = shell_at(1, v) - shell_at(0.999, v)
        w.plate(shell_at(1.003, v, 8), np.cross(along, across), across, (30, 34, np.linalg.norm(across) / 0.1 * 2 / 12 * 0.9), W.BLUE)


def foot(w):
    pts = [-Z * 1010 - Y * 330, -Z * 800 - Y * 640, -Z * 330 - Y * 800, Z * 160 - Y * 830, Z * 620 - Y * 640, Z * 860 - Y * 250, Z * 830 + Y * 130]
    body = B.Body(B.path(pts, 80), [(0, 12), (0.15, 70), (0.4, 150), (0.65, 168), (0.85, 116), (0.96, 92), (1, 58)],
                  [(0, 8), (0.15, 36), (0.4, 76), (0.65, 92), (0.85, 88), (0.96, 84), (1, 56)], back=None)
    # its back is towards the core here, so f = pi is up into the shell and f = 0 is the sole
    w.part = "skin"

    def wart(s, f, i, k):
        if abs(f) < 0.62:
            return W.BLUE if i % 5 == 2 else ROAD                          # the sole, with the waves that move it
        return W.BLUE if (i * 3 + k * 5) % 13 == 0 else FLESH
    body.lay(w, 44, 40, wart, thick=14, stagger=0.5, fill=0.88)
    w.part = "frill"
    for m in (-1, 1):
        for i in range(56):
            s = 0.05 + 0.88 * (i + 0.5) / 56
            p, o = body.at(s, m * 1.18, 10), body.out(s, m * 1.3)
            z = body.frame(s)[1]
            w.plate(p + o * 16, W.unit(np.cross(z, o)), o, (28, 10, 46 + 14 * math.sin(i * 1.1)), FLESH)
    c, z, o, b = body.frame(0.985)
    up = -o
    for m in (-1, 1):
        w.part = "eye"
        root = c + b * m * 34 + up * 30 + z * 10
        P = B.bezier([root, root + Y * 130 + b * m * 40 + z * 30, root + Y * 260 + b * m * 130 + z * 80, root + Y * 390 + b * m * 210 + z * 40], 14)
        P = [hold(p, 470, 1110) for p in P]
        w.rod(P, 40, 34, 32, FLESH, normal=b, taper=lambda t: 1.15 - 0.5 * t)
        e = P[-1] + W.unit(P[-1] - P[-2]) * 26
        g = W.unit(P[-1] - P[-2])
        for lat, n in ((-0.8, 7), (0.0, 10), (0.8, 7)):
            w.ring(e + g * 30 * math.sin(lat), g, 30 * math.cos(lat), 20, 14, n, SHELL if lat < 0.5 else W.BLUE)
        w.plate(e + g * 34, g, b, (22, 12, 22), W.BLUE)
        w.part = "feeler"
        root = body.at(0.995, m * 0.8, 8)
        w.rod([hold(root + (z * 0.8 + b * m * 0.5 + o * 0.35) * L_ + o * 30 * (L_ / 120) ** 2, 470, 1140) for L_ in np.linspace(4, 124, 5)], 26, 22, 28, FLESH, normal=b, taper=lambda t: 1.1 - 0.35 * t)
    for s in (0.10, 0.16, 0.22):
        w.sow(body.at(s, math.pi, 12), body.out(s, math.pi), W.CLIMB)
    return pts[0]


def road(w, start):
    """The silver road behind it, in slow loops round the wall, with drops of rain standing on it."""
    w.part = "road"
    d0 = W.unit(start)
    P = []
    u, v = W.unit(X - d0 * (X @ d0)), None
    v = np.cross(d0, u)
    g = -Z
    d = d0
    for i in range(190):                                                   # walk back over the wall, turning a little left and right
        t = i / 189
        g = W.unit(g - d * (g @ d))
        side = np.cross(d, g)
        turn = 0.030 + 0.115 * math.sin(i * 0.115 + 0.4) + 0.045 * math.sin(i * 0.043)
        g = W.unit(g + side * turn)
        d = W.unit(d + g * 0.050)
        P.append(d * (1072 + 26 * math.sin(i * 0.21)))
    rm = D.Room(w)
    n = 0
    for i in range(1, len(P) - 1):
        z = W.unit(P[i + 1] - P[i - 1])
        o = W.unit(P[i])
        b = np.cross(z, o)
        wide = 92 * min(1, 0.4 + i / 14)
        if not rm.free(P[i], 46, 6) or i > 14 and ((np.array(P[:i - 13]) - P[i]) ** 2).sum(1).min() < 175 ** 2:
            continue
        for q in (-1, 0, 1):
            w.plate(P[i] + b * q * wide * 0.62 - o * 10 * abs(q), W.unit(o - b * q * 0.18), z, (wide * 0.56, 10, 47), ROAD if q or i % 6 else W.BLUE)
        if i % 9 == 4:
            w.ring(P[i] - o * 26, o, 15, 18, 13, 6, W.BLUE)
            if n % 2 == 0:
                w.sow(P[i] + b * wide * 1.15 - o * 12, -o, W.LEDGE)
            n += 1


def build(w):
    shell(w)
    start = foot(w)
    road(w, start)
    B.first(w, "eye", "feeler", "lip", "shell")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.LEDGE, 5, air=(700, 1080))
    B.plots(w, W.CLIMB, 6, air=(430, 480))
    B.plots(w, W.WATER, 9, air=(560, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (X * 1040 + Z * 420 + Y * 260).tolist(), "target": (-Y * 90 + Z * 120).tolist(), "fov": 96},
    "face": {"pos": (Z * 1120 + X * 260 + Y * 200).tolist(), "target": (Z * 200 + Y * 10).tolist(), "fov": 96},
    "hole": {"pos": (-X * 1120 + Y * 180).tolist(), "target": [0, 0, 0], "fov": 92},
    "road": {"pos": (-Z * 940 + Y * 560 + X * 200).tolist(), "target": (-Z * 300 - Y * 300).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Gunnera", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Morel", "element": "Charge", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("VelvetWorm", "Mass"), ("TreeFrog", "Time"), ("Ladybird", "Space"), ("Isopod", "Charge"))]
HIVES = []
