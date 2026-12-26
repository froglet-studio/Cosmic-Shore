"""A horsetail's spore, with the core for the spore: a ball with four long ribbons on it that open when it is dry and wind up when it is damp.

That is all the works it has, and it gets about on them. Every time the air changes it kicks. It can jump. It has no idea where it is going.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "walker"
SEED = 1259
NAME = "Dry Days Only"
DESCRIPTION = "Dust, off a horsetail, on a fine morning. Each speck has four ribbons wound round it, and when the air dries they let go and it stands up on them, and when somebody breathes near it they all roll up again and it falls over. It gets about like this. It has been doing it since before there were flowers. Fly out along a ribbon to the spoon at the end, across to somebody who has not quite uncurled, and under the shields they all fell out of."
ORIGIN = {
    "maker": "a seed that walks by drying and getting wet",
    "today": "motes drift on the cell's own currents (cytoplasm), and nothing in the world answers to the weather",
    "needs": "weather: a cell that is damp and dry by turns, and structures of prisms that coil and open with it",
}
RIBBON, SHIELD, SPORE = W.TEAMS
UP = W.unit([0.10, 1.0, 0.06])
KNOT = W.unit([0.30, -0.20, 1.0])
FRONT = W.unit([0.62, 0.42, 1.0])                                           # all four are fastened at one place


def ribbon(w, L, side, wide, dom, part, across, spoon=1.55, thick=9, step=44):
    """A strap in lengthwise lanes with pale edges, a barred middle, and a blade like a spoon at the end. `side` gives the way across."""
    L = W.resample(np.array(L), step)
    n = len(L) - 1
    for i in range(n):
        t = i / max(1, n - 1)
        g = W.unit(L[i + 1] - L[i])
        c = (L[i] + L[i + 1]) / 2
        s = W.unit(side(c, t) - g * (side(c, t) @ g))
        o = np.cross(g, s)
        end = max(0.0, (t - 0.78) / 0.22)
        k = wide * (0.72 + 0.28 * min(1, 4 * t)) * (1 + (spoon - 1) * math.sin(math.pi * min(1, end) * 0.62) ** 1.4) * max(0.30, (1 - max(0, (end - 0.62) / 0.38) ** 2)) ** 0.5
        for j in range(across):
            v = (j + 0.5) / across * 2 - 1
            dish = (1 - v * v) * k * (0.10 + 0.24 * end)                     # hollow, and more so at the spoon
            rim = j in (0, across - 1)
            w.part = part + " edge" if rim else part
            if not rim and i % 5 == 4 and abs(v) > 0.2:                      # slots right through it
                continue
            nrm = W.unit(o + s * v * (0.35 + 0.8 * end))
            w.plate(c + s * v * k * 0.5 - o * dish, nrm, g, (k / across * 0.90, thick * (1.7 if rim else 1), np.linalg.norm(L[i + 1] - L[i]) * 0.93), W.BLUE if (rim if across > 3 else j == 1) else dom)


def great(q):
    """One of the big four: off the knot, once a quarter round the ball, then out to the wall in a long lazy curl."""
    x, y = W.tangent_pair(KNOT)
    a = math.tau * q / 4 + 0.35
    way = x * math.cos(a) + y * math.sin(a)
    turn = np.cross(KNOT, way)
    P = []
    for t in np.linspace(0, 1, 110):
        b = 0.13 + 1.95 * t ** 0.85                                          # away from the knot, over the shoulder of the ball
        swirl = 2.3 * t ** 1.25                                              # and round it, all four the same way
        d = KNOT * math.cos(b) + (way * math.cos(swirl) + turn * math.sin(swirl)) * math.sin(b)
        r = 474 + 590 * max(0, (t - 0.12) / 0.88) ** 1.15 + 55 * math.sin(3.0 * math.pi * t + q) * t * (1 - t) * 4
        P.append(d * min(1040, r))
    return P


def ball(w, c, r, dom, n, look=None, part="spore"):
    """The spore: a coat of studs with pale seams."""
    for i, d in enumerate(W.fibonacci(n)):
        w.part = part
        e = math.sqrt(12.566 / n) * r
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (e * 0.80, max(8, r * 0.09), e * 0.80), W.BLUE if i % 9 == 0 else dom)


def small(w, c, r, open_, k):
    """Another of them, at whatever stage of getting up it has reached: open_ 0 is wound tight, 1 is standing on its toes."""
    rng = np.random.default_rng(k)
    ax = W.unit(rng.normal(size=3))
    x, y = W.tangent_pair(ax)
    ball(w, c, r, SPORE, 64)
    for q in range(4):
        a = math.tau * q / 4
        way = x * math.cos(a) + y * math.sin(a)
        turn = np.cross(ax, way)
        P = []
        for t in np.linspace(0, 1, 40):
            tight = 0.25 + (5.2 - 3.6 * open_) * t
            d = W.unit((ax * math.cos(tight * 0.45) + (way * math.cos(tight * 0.9) + turn * math.sin(tight * 0.9)) * math.sin(tight * 0.45)))
            P.append(c + d * r * (1.24 + 0.05 * q + (0.10 + 2.5 * open_) * t ** 1.4))
        P = [p for p in P if 440 < np.linalg.norm(p) < 1140]
        if len(P) > 6:
            ribbon(w, P, lambda p, t: np.cross(P[min(len(P) - 1, int(t * (len(P) - 1)) + 1)] - P[min(len(P) - 2, int(t * (len(P) - 1)))], p - c), r * 0.80, RIBBON, "strap", 3, thick=8, step=max(24, r * 0.42))


def shield(w, d, size, k):
    """What they fell out of: a six-sided shield on a stalk, with its long bags hanging round the edge, split and empty."""
    d = W.unit(d)
    x, y = W.tangent_pair(d)
    c = d * 1010
    for ring in range(4):
        n = max(1, 6 * ring)
        for j in range(n):
            f = math.tau * j / n + 0.2 * k
            hexed = math.cos(math.pi / 6) / math.cos((math.tau * j / n) % (math.pi / 3) - math.pi / 6) if ring else 1
            o = x * math.cos(f) + y * math.sin(f)
            w.part = "shield"
            w.plate(c + o * size * ring / 3.3 * hexed + d * (26 - 8 * ring), d, o, (size / 3.3 * 0.90 * (1 if ring < 2 else 1.03), 20, size / 3.3 * 0.90), W.BLUE if ring == 3 else SHIELD)
    w.part = "stem"
    for i in range(7):
        w.ring(c - d * (26 + 38 * i), d, 30 + 1.5 * i, 33, 12, 7, SHIELD if i % 3 else W.BLUE, face="out")
    for j in range(6):
        f = math.tau * (j + 0.5) / 6 + 0.2 * k
        o = x * math.cos(f) + y * math.sin(f)
        for i in range(5):
            h = c + o * size * 0.76 - d * (42 + 40 * i)
            r = size * 0.20 * math.sin(math.pi * (i + 0.9) / 6.0) ** 0.6
            w.part = "bag"
            m = 7
            for z in range(m):
                b = math.tau * z / m
                e = o * math.cos(b) + np.cross(d, o) * math.sin(b)
                if e @ o < -0.75:                                            # split down the side that faces the stalk
                    continue
                w.plate(h + e * r, e, d, (math.tau * r / m * 0.86, 9, 36), SHIELD if i != 2 else W.BLUE)


def build(w):
    x, y = W.tangent_pair(KNOT)
    for q in range(4):
        P = great(q)
        ribbon(w, P, lambda p, t: np.cross(P[min(109, int(t * 108) + 1)] - P[int(t * 108)], p), 300, RIBBON, "ribbon", 9)
    for k, r in enumerate((44, 78)):                                         # the knot
        w.part = "knot"
        w.ring(KNOT * (462 + 14 * (1 - k)), KNOT, r, 26, 22, 9 + 5 * k, SPORE if k else W.BLUE, face="axis")
    for i, d in enumerate(W.fibonacci(190)):                                 # the coat of the great one, worn in patches
        if math.sin(3.1 * d[0] + 2 * d[1]) + math.sin(3.7 * d[2] - 1.5 * d[1]) > -0.75 and d @ KNOT < 0.90:
            w.part = "coat"
            w.plate(d * 440, d, W.tangent_pair(d)[0], (70, 24, 70), W.BLUE if i % 7 == 0 else SPORE)
    for k, d in enumerate(((-0.2, 0.55, -1), (0.75, 0.75, -0.7), (-0.95, 0.35, -0.55), (0.25, -0.35, -1))):
        shield(w, d, (235, 205, 220, 190)[k], k)
    e = setting.Empty(w, FRONT, 330)
    got = e.places(13, 170, 380, low=660, high=1020)
    for k, p in enumerate(got):
        small(w, p, 58 + 16 * ((k * 0.618) % 1), (0.0, 0.42, 0.12, 0.62, 0.25)[k % 5], k)
    e = setting.Empty(w, FRONT, 300)                                         # the damp that is keeping some of them in: beads of it
    for k, p in enumerate(e.places(24, 74, 170)):
        setting.drop(w, p, UP, 24 + 12 * ((k * 0.382) % 1), SHIELD if k % 3 else SPORE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ribbon edge", "ribbon", "coat", "knot", "spore", "strap edge", "strap", "shield", "bag")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


_s = W.unit(np.cross(UP, FRONT))
SHOTS = {
    "whole": eye(FRONT * 1140, FRONT * 0, 112),
    "side": eye(_s * 1090 + UP * 260, -_s * 80, 108),
    "shields": eye(W.unit([0.9, 0.1, -0.5]) * 960, W.unit([0.1, 0.5, -1]) * 860, 104),
    "along": eye(np.array(great(1)[92]) * 0.93, np.array(great(1)[45]), 108, W.unit(great(1)[92])),
}
PARTS = {"nucleus": "Molecule", "membrane": "Stitches", "cytoplasm": ("Gull", "layers"), "sky": "Colony"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Horsetail", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "CottonGrass", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("StickInsect", "Time"), ("Harvestman", "Charge"), ("Salamander", "Mass"), ("Mote", "Space"))]
HIVES = []
