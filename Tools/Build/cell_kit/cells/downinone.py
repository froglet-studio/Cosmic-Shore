"""How a living cell swallows: a skin over half the sky, pits sinking into it, and round each pit a cage that folds itself.

The cage is clathrin. Every piece of it has three bent legs, and the pieces will hold hands only one way, so a crowd of them on a flat skin has to
make a ball, and the skin goes with it. The core is a parcel that has just come in, with the last of its cage still to close.
"""
import math

import numpy as np
from scipy.spatial import ConvexHull

import land
import room
import setting
import world as W

KEY = "downinone"
SEED = 1277
NAME = "Down in One"
DESCRIPTION = "How a cell swallows, having no mouth. Something useful lands on the skin. Underneath, a lot of small things with three legs each come and hold hands, and they can only hold hands in fives and sixes, and if you do that for long enough you have made a football. The skin goes in with it. Then the football comes to bits and everybody goes back for the next one. Drop in at a pit from outside, out between somebody's legs, and through the big one before they find the last few pieces."
ORIGIN = {
    "maker": "a crowd of one simple piece that can only join up as a ball",
    "today": "a gyroid grows by one rule at its edge, and nothing in the world closes on what it has caught",
    "needs": "a colony that builds a cage round a loose crystal, carries it in, and comes apart to be used again",
}
CAGE, CARGO, SKIN = W.TEAMS
UP = W.unit([0.06, 1.0, 0.10])                                               # outside is up: the skin roofs that half of the cell
FRONT = W.unit([0.30, -0.06, 1.0])
LAST = W.unit([1.0, 0.05, 0.10])                                             # where the great cage is still open
ROOF = 990.0


def net():
    """The sixty corners and ninety struts of a cage of fives and sixes."""
    g = (1 + math.sqrt(5)) / 2
    V = [W.unit(v) for a in (-1, 1) for b in (-g, g) for v in ((0, a, b), (a, b, 0), (b, 0, a))]
    P = V + [W.unit(sum(V[i] for i in f)) for f in ConvexHull(np.array(V)).simplices]
    T = ConvexHull(np.array(P)).simplices
    C = [W.unit(sum(P[i] for i in t)) for t in T]
    return C, [(a, b) for a in range(len(T)) for b in range(a + 1, len(T)) if len(set(T[a]) & set(T[b])) == 2]


CORNERS, STRUTS = net()


def leg(w, a, b, out, wide, thick):
    """One strut: two shins side by side on a great cage, near enough one on a small one, and a pale knee in the middle of a great one."""
    g = b - a
    L = np.linalg.norm(g)
    s = W.unit(np.cross(out, g))
    cut = wide * 0.95 / L
    big = L > 120
    for m in (-1, 1) if big else (0,):
        o = s * m * wide * 0.56
        w.rod([a + g * cut + o, b - g * cut + o], wide if big else wide * 1.3, thick, (L - 2 * wide) / (5 if big else 2) + 0.1, (lambda k, n: W.BLUE if k == n // 2 else CAGE) if big else CAGE, normal=out, fill=0.95)


def hub(w, p, out, ways, wide, thick, dom):
    """The hip where three legs meet, standing a little proud."""
    w.plate(p + out * thick * 0.6, out, ways[0], (wide * 1.75, thick * 1.5, wide * 1.75), dom)


def cage(w, c, R, wide, thick, keep, part="cage", spin=None):
    """A cage round c, holding only the corners that `keep` says are already in place."""
    M = np.eye(3) if spin is None else W.frame(spin)
    C = [M @ q for q in CORNERS]
    on = [keep(q) for q in C]
    ways = {i: [] for i in range(len(C))}
    for a, b in STRUTS:
        ways[a].append(W.unit(C[b] - C[a]))
        ways[b].append(W.unit(C[a] - C[b]))
        w.part = part
        if on[a] and on[b]:
            leg(w, c + C[a] * R, c + C[b] * R, W.unit(C[a] + C[b]), wide, thick)
        elif on[a] or on[b]:                                                 # a leg held out for the next one to take
            i, j = (a, b) if on[a] else (b, a)
            w.rod([c + C[i] * R + (C[j] - C[i]) * R * 0.18, c + C[i] * R + (C[j] - C[i]) * R * 0.72 + C[i] * R * 0.03], wide, thick, wide * 1.7, CAGE, normal=C[i])
    for i, q in enumerate(C):
        if on[i]:
            w.part = "hip"
            hub(w, c + q * R, q, ways[i], wide, thick, CAGE)


def loose(w, c, n, size, k, wide=None):
    """One piece by itself: three legs from a hip, every knee bent the same way round, and a foot."""
    x, y = W.tangent_pair(n)
    wide = wide or size * 0.15
    w.part = "loose"
    for q in range(3):
        a = math.tau * q / 3 + 0.7 * k
        P = []
        for t in np.linspace(0, 1, 9):
            b = a + 1.05 * max(0, t - 0.42) ** 1.1
            P.append(c + (x * math.cos(b) + y * math.sin(b)) * size * (0.12 + 0.88 * t) - n * size * 0.42 * t * t)
        w.rod(P, wide, wide * 0.55, size * 0.21, CAGE, normal=n)
        w.plate(P[-1], W.unit(P[-1] - P[-2]), n, (wide * 1.7, wide * 1.1, wide * 1.7), CAGE)
    hub(w, c, n, [x * math.cos(math.tau * q / 3 + 0.7 * k) + y * math.sin(math.tau * q / 3 + 0.7 * k) for q in range(3)], wide, wide * 0.55, W.BLUE)


def goods(w, c, r, k):
    """Something worth having: a lumpy ball in two halves with a pale belt."""
    ax = W.unit(np.array([math.sin(k), 1.2, math.cos(2 * k)]))
    n = max(18, int(12.6 * r * r / 420))
    w.part = "goods"
    for i, d in enumerate(W.fibonacci(n)):
        e = r * 3.0 / math.sqrt(n)
        w.plate(c + d * r * (1.05 if i % 3 == 0 else 0.95), d, W.tangent_pair(d)[0], (e, r * 0.62, e), W.BLUE if abs(d @ ax) < 0.17 else CARGO)


SIDE, BACK = W.tangent_pair(UP)
_at = lambda t, a: W.unit(UP * math.cos(t) + (SIDE * math.cos(a) + BACK * math.sin(a)) * math.sin(t))
PITS = [(_at(math.radians(t), a), R, math.radians(deep)) for t, a, R, deep in (
    (22, 0.3, 175, 152), (62, 1.15, 178, 104), (58, 2.60, 172, 60), (60, 3.95, 180, 128), (63, 5.25, 170, 28))]


def pit(w, d, R, deep, k):
    """The skin going in, with its cage on the inside of the cell and what it has caught on the outside."""
    x, y = W.tangent_pair(d)
    s = R * 0.74                                                             # the skin's own ball, inside the cage
    c = d * (ROOF + s * math.cos(deep)) - d * (70 if deep > 2.4 else 0)
    rows = max(2, int(s * deep / 38))
    for i in range(rows):                                                    # the cup
        b = deep * (i + 0.5) / rows
        n = max(3, int(math.tau * s * math.sin(b) / 42))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            q = -d * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)
            w.part = "cup"
            w.plate(c + q * s, q, np.cross(q, d) if abs(q @ d) < 0.99 else x, (s * deep / rows * 0.88, 8, math.tau * s * math.sin(b) / n * 0.88), W.BLUE if i == rows - 1 else SKIN)
    if deep > 2.4:                                                           # a neck, with a cord winding round it to pinch it off
        for i in range(4):
            w.part = "neck"
            w.ring(c + d * (s * 0.88 + 26 * i), d, s * (0.50 + 0.03 * (i - 1) ** 2), 22, 8, 12, SKIN)
        L = [c + d * (s * 1.00 + 11 * t) + (x * math.cos(t * 1.9) + y * math.sin(t * 1.9)) * s * 0.66 * 1.12 for t in np.linspace(0, 7, 60)]
        w.part = "cord"
        w.rod(L, 18, 9, 24, CARGO, normal=lambda p: p - c - d * ((p - c) @ d))
    cage(w, c, R, 22, 12, lambda q: math.acos(max(-1, min(1, -(q @ d)))) < deep + 0.10, spin=W.unit(d + 0.3 * x))
    r = s * 0.50
    g = c - d * s * 0.34 if deep > 1 else d * (ROOF + r + 34)
    goods(w, g, r, k)
    for j, q in enumerate(W.fibonacci(16)):                                  # the hands that hold it: a stalk and a fork
        if -(q @ d) > (0.05 if deep > 1.4 else 0.55) and deep > 1:
            w.part = "hand"
            a, b = c + q * s * 0.90, g + q * r * 1.22
            if np.linalg.norm(b - a) > 22:
                w.rod([a, b], 8, 8, np.linalg.norm(b - a) * 0.5, W.BLUE)


def skin(w):
    """The skin of the cell: a roof in rows, with a pale row every fourth, dipping toward every pit."""
    step = 66
    for i in range(int(math.radians(100) * ROOF / step)):
        b = (i + 0.5) * step / ROOF
        n = max(4, int(math.tau * ROOF * math.sin(b) / 70))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            u = _at(b, a)
            if b > math.radians(88 + 9 * math.sin(3 * a) + 4 * math.sin(7 * a)):
                continue
            low, shut = 0.0, False
            for d, R, deep in PITS:
                s = R * 0.74
                rim = s * (0.62 if deep > 2.4 else math.sin(deep))
                far = math.acos(max(-1, min(1, u @ d))) * ROOF - rim
                shut |= far < 24
                low += 30 * math.exp(-max(0, far) / 60)
            if shut:
                continue
            w.part = "skin"
            p = u * (ROOF - low + 12 * math.sin(4 * a + 6 * b) * math.sin(5 * b))
            w.plate(p, u, np.cross(UP, u) if i else SIDE, (step * 0.90, 8, math.tau * ROOF * math.sin(b) / n * 0.90), W.BLUE if i % 4 == 3 else SKIN)
            if (i * 7 + j * 5) % 13 == 0:                                    # a sugar tree on the outside
                w.part = "tree"
                w.rod([p + u * 12, p + u * 58], 15, 15, 23, CARGO)
                w.ring(p + u * 78, u, 24, 21, 21, 6, CARGO, face="axis")


def build(w):
    cage(w, np.zeros(3), 545, 40, 15, lambda q: q @ LAST < 0.66, part="great cage", spin=W.unit(LAST + 0.2 * UP))
    x, y = W.tangent_pair(LAST)
    for k in range(7):                                                       # the last few, arriving
        a = math.tau * k / 7
        d = W.unit(LAST + (x * math.cos(a) + y * math.sin(a)) * (0.62 if k % 2 else 0.40))
        loose(w, d * (690 + 40 * (k % 3)), d, 120, k)
    for k, (d, R, deep) in enumerate(PITS):
        pit(w, d, R, deep, k)
    skin(w)
    for k, (v, r, gone) in enumerate((((0.95, -0.55, 0.25), 860, -2), ((-0.80, -0.70, 0.45), 850, 0.35), ((0.05, -1.0, -0.35), 850, -0.25), ((-0.35, -0.55, -1.0), 860, -2))):
        d = W.unit(v)                                                        # let go of the roof, and then of each other
        c, R = d * r, 170
        e = W.unit(np.array([math.sin(2 * k), 0.4, math.cos(3 * k)]))
        cage(w, c, R, 22, 12, lambda q: q @ e > gone, spin=e)
        for i, q in enumerate(W.fibonacci(60)):
            w.part = "cup"
            if i % 9 != 4:
                w.plate(c + q * 100, q, W.tangent_pair(q)[0], (39, 8, 39), W.BLUE if abs(q @ e) < 0.10 else SKIN)
        if gone > -1:
            for j, q in enumerate(W.fibonacci(9)):
                if q @ e < gone - 0.2:
                    loose(w, c + q * 250, q, 66, j + k)
    e = setting.Empty(w, FRONT, 330)
    for k, p in enumerate(e.places(30, 92, 190)):
        if p @ UP > 0.86 * ROOF:
            continue
        loose(w, p, W.unit(p + 400 * np.array([math.sin(3 * k), math.cos(5 * k), math.sin(7 * k + 1)])), 68 + 24 * ((k * 0.618) % 1), k)
    for k in range(26):                                                      # more of the same, waiting outside
        u = _at(math.radians(12 + 70 * ((k * 0.618) % 1)), 2.4 * k)
        if all(math.acos(max(-1, min(1, u @ d))) * ROOF > R + 70 for d, R, _ in PITS):
            goods(w, u * 1092, 42, k)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "great cage", "hip", "cage", "loose", "goods", "cup", "neck", "cord", "skin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(FRONT * 1130 - UP * 260, UP * 120, 110),
    "roof": eye(FRONT * 760 + UP * 180 - np.cross(UP, FRONT) * 330, W.unit(PITS[1][0] + PITS[0][0]) * 900, 108),
    "neck": eye(PITS[0][0] * 640 + FRONT * 560, PITS[0][0] * 860, 96),
    "apart": eye(W.unit([-0.25, -0.75, 0.95]) * 1080, W.unit([-0.80, -0.70, 0.45]) * 800, 96),
}
PARTS = {"nucleus": "Somebodysin", "membrane": "Birdcages", "cytoplasm": ("Tenfold", "even"), "sky": "Whichnumber"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "JugVine", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Sundew", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tripos", "Charge"), ("Pelican", "Mass"), ("Pike", "Space"), ("Mote", "Time"))]
HIVES = []
