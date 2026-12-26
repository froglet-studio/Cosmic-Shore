"""A giant clam, open, with the core lying in it for a pearl.

Two valves are hinged behind the core and gape in front of it. Each folds into deep ribs that carry rows of fluted
scales, and a patterned mantle spills over each lip. Behind the core hang the gills, and smaller pearls lie in the shell.
"""
import math

import numpy as np

import detail as D
import world as W
from lineup import surface

KEY = "pearl"
SEED = 29
NAME = "Pearl"
DESCRIPTION = "A giant clam lies open round the core, its finest pearl. Dive in over the rippled lip, circle the pearl, brush through the gills, and be gone before it closes."
PARTS = {"nucleus": "Nautilus", "membrane": "Foam", "cytoplasm": ("Jelly", "even"),
         "sky": "Lattice"}
ORIGIN = {
    "maker": "a living giant clam that has laid shell round the core, layer on layer, the way it would round a grain of sand",
    "today": "a wearer lays an outer layer on its body (BUILDERS_AND_THIEVES 10); mass does not gather round the core",
    "needs": "a creature that coats what it holds: it lays thin mass on whatever sits inside it, a layer at a time",
}
N = W.unit(np.array([0.34, 0.86, 0.38]))                         # from one valve to the other
_a, _b = W.tangent_pair(N)
OUT = W.unit(_a * 0.8 + _b * 0.6)                                # where it gapes
HINGE = np.cross(N, OUT)
TILT, EDGE = 0.34, 1.27
FOLDS = 9


def valve(m, a, v, lift=0.0):
    """a round the valve (0 toward the gape), v from its top to its lip; lift stands off the outside."""
    pole = N * m * math.cos(TILT) - OUT * math.sin(TILT)
    e = W.unit(OUT - pole * float(OUT @ pole))
    f = np.cross(pole, e)
    front = 0.5 + 0.5 * math.cos(a)                              # the folds are deep in front and die away at the hinge
    wave = math.cos(a * FOLDS * 0.92 + (0 if m > 0 else math.pi))
    th = EDGE * v * (1 + 0.10 * front * wave * v ** 3)
    r = 800 + 60 * math.sin(math.pi * v) + (64 * wave * v ** 1.5) * (0.25 + 0.75 * front) + 95 * front * v ** 3
    d = pole * math.cos(th) + (e * math.cos(a) + f * math.sin(a)) * math.sin(th)
    return d * (r + lift)


def face(m, a, v):
    x, y = valve(m, a + 0.01, v) - valve(m, a - 0.01, v), valve(m, a, v + 0.01) - valve(m, a, v - 0.01)
    n = W.unit(np.cross(x, y))
    return n if n @ valve(m, a, v) > 0 else -n


def shell(w, m):
    own = 0 if m > 0 else 1
    w.part = "shell"
    rows = 22
    for j in range(1, rows):
        v = (j + 0.5) / rows
        n = max(8, int(math.tau * math.sin(EDGE * v) * 830 / 50))
        for k in range(n):
            a = (k + 0.5 * (j % 2)) * math.tau / n
            da = math.pi / n
            x, y = valve(m, a + da, v) - valve(m, a - da, v), valve(m, a, v + 0.5 / rows) - valve(m, a, v - 0.5 / rows)
            band = j % 7
            dom = W.BLUE if band == 3 or j == rows - 1 else W.TEAMS[2] if band == 6 else W.TEAMS[1 - own] if band == 0 else W.TEAMS[own]
            w.plate(valve(m, a, v), np.cross(x, y), y, (np.linalg.norm(x) * 0.88, 5, np.linalg.norm(y) * 0.84), dom)
    w.part = "scale"
    for k in range(FOLDS):                                       # along the crest of every fold, scales like roof gutters
        a0 = (k * math.tau + (0 if m > 0 else math.pi)) / (FOLDS * 0.92)
        if a0 > math.tau - 0.2:
            continue
        for j in range(9):
            v = 0.26 + 0.078 * j
            c = valve(m, a0, v, 6)
            n, up = face(m, a0, v), W.unit(valve(m, a0, v + 0.02) - valve(m, a0, v))
            side = np.cross(n, up)
            R = 20 + 4.0 * j
            for q in range(5):
                b = (q - 2) * 0.62
                o = n * math.cos(b) + side * math.sin(b)
                w.plate(c + o * R * 0.72 + up * 6 + n * 5, W.unit(o - up * 0.6), W.unit(up + n * 0.8), (R * 0.42, 3, 24 + 2.4 * j), W.BLUE if q == 2 else W.TEAMS[(own + j) % 3])
            if j in (2, 5):
                w.sow(c + n * (R + 14), n, W.LEDGE)


def mantle(w, m):
    """Soft and patterned, pouring over the lip and back into the shell in ripples."""
    w.part = "mantle"
    own = 0 if m > 0 else 1

    def at(u, v):
        a = (u - 0.5) * 4.7
        base = valve(m, a, 0.985 - 0.30 * v, -26 - 30 * math.sin(math.pi * v))
        rip = math.sin(a * 21 + 5 * v) * 17 * (1 - 0.55 * v)
        return base - W.unit(base) * rip

    def dom(i, j):
        s = math.sin(i * 0.55 + 1.7 * math.sin(j * 0.9)) + math.sin(i * 0.21 - j)
        return W.BLUE if s > 1.05 else W.TEAMS[(own + 1) % 3] if s > -0.35 else W.TEAMS[2]
    surface(w, at, 104, 7, dom, 4, 0.85)
    for i in range(52):                                          # eyes along the edge, a bead on a short stalk
        a = (i + 0.5) / 52 * 4.7 - 2.35
        p = valve(m, a, 0.955, -78)
        d = -W.unit(p)
        w.plate(p + d * 8, HINGE, d, (4, 4, 16), W.TEAMS[2])
        w.add(p + d * 24, W.frame(d, HINGE), (10, 10, 10), W.BLUE)
    for i in range(7):
        a = (i - 3) * 0.6
        p = valve(m, a, 0.60, -14)
        w.sow(p, -p, (W.WATER, W.BASKET)[i % 2])
        p = valve(m, a + 0.3, 0.36, -10)
        w.sow(p, -p, (W.BASKET, W.WATER)[i % 2])
        p = valve(m, a, 0.30, 10)
        w.sow(p, p, W.BED)


def gills(w):
    """Four curtains of fine filaments behind the pearl, each filament bent like a W and tied to the next."""
    w.part = "gill"
    for g in range(4):
        x = (g - 1.5) * 96
        for k in range(40):
            z = (k - 19.5) * 25
            base = -OUT * (475 + 40 * math.cos(z / 260)) + HINGE * x * 1.15 + N * z
            if np.linalg.norm(base) < 470:
                continue
            deep = 150 * math.cos(z / 640) ** 0.8
            pts = [base - OUT * deep * q + HINGE * 16 * math.sin(math.tau * q + g) for q in np.linspace(0, 1, 8)]
            w.rod(pts, 9, 4, 27, W.TEAMS[(g + (k // 8)) % 3], normal=N)
            if k % 5 == 2:
                w.plate(pts[-1] - OUT * 9, N, HINGE, (6, 5, 40), W.BLUE)


def muscles(w):
    """Two great cords, one each side of the pearl, that pull the valves shut: strands wound round a hollow you can fly down."""
    w.part = "muscle"
    for m in (-1, 1):
        foot = HINGE * m * 590 - OUT * 330
        tops = []
        for g in (1, -1):
            z = max((q for q in np.linspace(200, 800, 200) if np.linalg.norm(foot + N * q) < 815), default=400)
            tops.append(z * g)
        for k in range(15):
            a0 = k * math.tau / 15
            pts = []
            for q in np.linspace(0, 1, 36):
                z = tops[1] + (tops[0] - tops[1]) * q
                r = 74 + 62 * abs(2 * q - 1) ** 2.4
                a = a0 + 1.5 * q * m
                pts.append(foot + N * z + (HINGE * math.cos(a) + OUT * math.sin(a)) * r)
            w.rod(pts, 13, 6, 30, W.BLUE if k % 5 == 4 else W.TEAMS[k % 5 % 3], normal=lambda p, foot=foot: p - foot - N * float((p - foot) @ N))
        for q in (0.3, 0.5, 0.7):
            z = tops[1] + (tops[0] - tops[1]) * q
            w.sow(foot + N * z + HINGE * m * 100, HINGE * m, W.LEDGE)


def nacre(w):
    """Mother of pearl grows in terraces that wind outward from a few points until they meet."""
    w.part = "nacre"
    seeds = W.fibonacci(14)
    for i, s in enumerate(seeds):
        x, y = W.tangent_pair(s)
        near = np.sort(np.arccos(np.clip(seeds @ s, -1, 1)))[1] * 0.5
        a, turn = i * 1.3, 1 if i % 2 else -1
        th = 0.05
        while th < near * 1.02:
            c = s * math.cos(th) + (x * math.cos(a) + y * math.sin(a)) * math.sin(th)
            t = np.cross(s, c)
            w.plate(c * (433 + 9 * (1 - th / near)), c, t, (9, 4, 27), W.BLUE if i % 4 == 3 else W.TEAMS[i % 4])
            da = 32 / (424 * math.sin(th))
            a += turn * min(da, 0.9)
            th += 0.066 * min(da, 0.9) / math.tau


def pearl(w, c, r, k):
    n = W.unit(-c)
    x, y = W.tangent_pair(n)
    b = max(5, int(r / 6.5))
    for j in range(1, b):
        th = math.pi * j / b
        m = max(4, int(math.tau * math.sin(th) * r / 17))
        for i in range(m):
            a = (i + 0.5 * (j % 2)) * math.tau / m
            o = n * math.cos(th) + (x * math.cos(a) + y * math.sin(a)) * math.sin(th)
            w.plate(c + o * r, o, np.cross(n, o), (math.pi * r / b * 0.82, 4, math.tau * math.sin(th) * r / m * 0.82), W.BLUE if j % 3 else W.TEAMS[k % 3])


def build(w):
    for m in (1, -1):
        shell(w, m)
        mantle(w, m)
    w.part = "pearl"
    for k, (m, a, v, r) in enumerate(((1, 0.5, 0.72, 52), (-1, -0.7, 0.70, 60), (1, -0.9, 0.55, 38), (-1, 0.9, 0.52, 44), (1, 1.7, 0.66, 34), (-1, -1.8, 0.64, 36), (-1, 0.1, 0.80, 30))):
        p = valve(m, a, v, 0)
        pearl(w, p - W.unit(p) * (r + 34), r, k)
    gills(w)
    muscles(w)
    nacre(w)
    w.part = "hinge"                                             # interlocking teeth and the dark ligament behind them
    for k in range(25):
        x = (k - 12) * 33
        r = math.sqrt(900 ** 2 - x * x * 0.8)
        c = -OUT * r + HINGE * x
        w.plate(c, HINGE, N * (1 if k % 2 else -1) + OUT * 0.2, (30, 12, 74), W.BLUE if k % 2 else W.TEAMS[k // 2 % 3])
        if k % 2:
            w.plate(c - OUT * 46, OUT, HINGE, (52, 9, 54), W.TEAMS[k // 2 % 3])
    a, b, c = W.TEAMS                                            # one colour to each valve, and one to what lives between them
    D.paint(w, shell=lambda at, _i: b if at @ N > 0 else a, scale=lambda at, _i: b if at @ N > 0 else a, mantle=c, muscle=c, gill=c, hinge=c, nacre=c)
    for d in W.fibonacci(40):                                    # what grows on the pearl itself
        if d @ OUT > -0.2:
            w.sow(d * 424, d, (W.CLIMB, W.BED, W.BED)[len(w.sites) % 3])


SHOTS = {
    "whole": {"pos": (OUT * 1750 + HINGE * 1150 + N * 520).tolist(), "target": [0.0, 0.0, 0.0], "fov": 50},
    "lip": {"pos": (OUT * 1130 + N * 60 + HINGE * 330).tolist(), "target": (-OUT * 100 + N * 240).tolist(), "fov": 80},
    "within": {"pos": (HINGE * 610 + OUT * 80 + N * 190).tolist(), "target": (-OUT * 560 + N * 160).tolist(), "fov": 88},
    "back": {"pos": (N * 1500 - OUT * 700 + HINGE * 600).tolist(), "target": (N * 300).tolist(), "fov": 56},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.2},
    {"species": "BrainCoral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.0},
    {"species": "StarMoss", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.7},
    {"species": "Rosette", "element": "Mass", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "Reed", "element": "Space", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Clawfish", "Time"), ("Ray", "Time"), ("Copepod", "Space"), ("Brittlestar", "Mass"), ("Salp", "Time"), ("Shark", "Charge"))]
HIVES = []
