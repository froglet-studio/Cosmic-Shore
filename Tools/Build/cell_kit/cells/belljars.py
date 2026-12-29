"""Somebody could not take the forest home, so they took it home in jars.

Air goes round and round in a closed jar: the leaves sweat, the glass runs, the moss drinks. One like this has been shut for
sixty years. One of these was not shut properly, and one has been broken from the inside.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "belljars"
SEED = 1141
NAME = "Bell Jars"
DESCRIPTION = "A forest somebody brought home in pieces and kept under glass, each piece with its own weather. One pane has been left out of every jar, just wide enough. In one there is a storm of leaves that has never stopped. One jar is broken, and it was not broken from outside."
ORIGIN = {
    "maker": "a collector, and living flora that did not mind",
    "today": "one cell is one weather",
    "needs": "a small shut room inside a cell, with its own flora, its own current and its own clock",
}
N = 14


def jar(w, d, R, H, glass, wood, k, broken=False):
    """A turned foot, a glass bell in ribs and hoops, a knob. One bay is open."""
    x, y = W.tangent_pair(d)
    base = d * (T.FLOOR + 18)
    w.part = "foot"
    for rr, m in ((R * 1.10, 18), (R * 0.72, 12), (R * 0.34, 6)):
        for j in range(m):
            a = (j + 0.5) * math.tau / m + rr
            o = x * math.cos(a) + y * math.sin(a)
            p = W.unit(base + o * rr) * np.linalg.norm(base)
            w.plate(p, d, o, (math.tau * rr / m * 0.92, 16, R * 0.34), wood)
    dome = lambda v: (R * math.sqrt(max(0.0, 1 - max(0.0, (v - 0.58) / 0.42) ** 2)) * (1.0 + 0.05 * math.exp(-v * 16)), 34 + H * v)
    w.part = "glass"
    n = 12
    for i in range(n):
        a = i * math.tau / n + k
        o = x * math.cos(a) + y * math.sin(a)
        stop = 1.0 if not broken else 0.30 + 0.26 * abs(math.sin(i * 2.3))
        q = [base + o * dome(v)[0] + d * dome(v)[1] for v in np.linspace(0, 0.985 * stop, 26)]
        w.rod(W.resample(q, 34), 9, 6, 34, glass, normal=lambda p: p - d * (p @ d))
    for v in (0.02, 0.30, 0.58, 0.80, 0.93):
        if broken and v > 0.25:
            continue
        r, h = dome(v)
        m = max(10, round(math.tau * r / 44))
        for j in range(m):
            a = (j + 0.5) * math.tau / m + k
            if v == 0.30 and (a - k) % math.tau < math.tau / n * 1.0:
                continue
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(base + o * r + d * h, o, np.cross(d, o), (8, 6, math.tau * r / m * 0.86), glass)
    if not broken:
        w.part = "knob"
        T.turned(w, base + d * (H + 66), d, lambda v: (26 * math.sin(math.pi * (0.12 + 0.80 * v)), 27 * (2 * v - 1)), 8, 4, wood, thick=8)
    return base


def inside(w, base, d, R, H, kind, dom, acc, k):
    x, y = W.tangent_pair(d)
    ray = lambda a: x * math.cos(a) + y * math.sin(a)
    if kind == 0:                                               # a fern in a fountain
        for i in range(11):
            o = ray(i * W.GOLDEN)
            L = H * (0.86 - 0.035 * i)
            f = lambda t: base + d * (24 + L * (0.98 * t - 0.30 * t ** 3)) + o * R * 0.74 * t ** 1.7
            w.part = "fern"
            w.rod([f(t) for t in np.linspace(0.02, 1, 9)], 8, 7, L / 9, dom, taper=lambda t: 1.2 - 0.7 * t)
            s = np.cross(d, o)
            for j in range(9):
                t = 0.24 + 0.082 * j
                g = W.unit(f(t + 0.02) - f(t - 0.02))
                for z in (-1, 1):
                    h = W.unit(s * z + g * 0.45)
                    l = 46 * math.sin(math.pi * (0.16 + 0.76 * (t - 0.24) / 0.70))
                    w.plate(f(t) + h * (6 + l * 0.5), np.cross(g, s), h, (13, 4, l), dom if j % 4 else acc)
    elif kind == 1:                                             # a pine that thinks it is on a cliff
        at = lambda t: base + d * (24 + H * 0.72 * t) + ray(k) * R * 0.44 * math.sin(4.4 * t)
        w.part = "pine"
        T.stem(w, [at(t) for t in np.linspace(0, 1, 14)], lambda t: 21 - 12 * t, 6, 24, dom, thick=7)
        for j in range(6):
            t = 0.38 + 0.124 * j
            o = ray(k + j * 2.4)
            L = R * (0.66 - 0.05 * j)
            e = at(t) + o * L * 0.62 + d * 16
            w.rod([at(t) + (e - at(t)) * u for u in (0.15, 0.6, 1.0)], 9, 9, L * 0.28, dom)
            for q in range(19):                                 # a flat cloud of needles
                a, r = q * W.GOLDEN, 58 * math.sqrt((q + 0.5) / 19)
                p = e + ray(a) * r + d * (15 - r * r / 260)
                w.plate(p, W.unit(d + ray(a) * r / 90), ray(a * 1.7), (19, 9, 23), acc)
    elif kind == 2:                                             # toadstools
        for i in range(6):
            o = ray(i * W.GOLDEN + k)
            r = R * (0.0 if i == 0 else 0.52)
            h = H * (0.66 if i == 0 else 0.24 + 0.09 * (i % 4))
            c = 66 if i == 0 else 34 + 4 * (i % 3)
            foot = base + o * r + d * 20
            w.part = "stalk"
            w.rod([foot + d * h * t + o * 12 * math.sin(3 * t) for t in np.linspace(0, 1, 7)], 15 if i else 24, 15 if i else 24, h / 6, dom)
            w.part = "cap"
            top = foot + d * h + o * 2
            T.turned(w, top, d, lambda v: (c * math.sin(math.pi / 2 * min(1, 0.10 + 0.94 * (1 - v))) , c * 0.86 * math.sin(math.pi / 2 * v) - 6), 10, 4, lambda a, b: dom if (a * 2 + b) % 7 == 0 else acc, thick=8)
    elif kind == 3:                                             # weather: leaves that have never come down
        w.part = "storm"
        for i in range(120):
            t = (i + 0.5) / 120
            a = 15.0 * t + i * 0.9
            r = R * (0.24 + 0.54 * t) * (0.86 + 0.14 * math.sin(i * 2.4))
            o = ray(a)
            p = base + d * (40 + H * 0.78 * t) + o * r
            g = W.unit(np.cross(d, o) + d * 0.30 + o * 0.2 * math.sin(i))
            T.leaf(w, p, g, W.unit(d + o * math.sin(i * 1.7)), 33, 21, dom if i % 3 else acc, fold=0.35, thick=4)
    else:                                                       # one rose, on a stem with three leaves
        at = lambda t: base + d * (22 + H * 0.60 * t) + ray(k) * 16 * math.sin(3 * t)
        w.part = "stem"
        w.rod([at(t) for t in np.linspace(0, 1, 13)], 11, 11, H * 0.05, dom)
        for j in range(5):
            o = ray(k + j * 2.4)
            h = W.unit(o + d * 0.5)
            T.leaf(w, at(0.22 + 0.15 * j) + h * 7, h, d, 66, 42, dom, fold=0.3, thick=5)
        w.part = "rose"
        top = at(1.0) + d * 34
        for j in range(36):
            r = 7 + 50 * (j / 36) ** 0.8
            a = j * W.GOLDEN
            o = ray(a)
            tilt = 0.15 + 0.95 * j / 36
            g = W.unit(d * math.cos(tilt) + o * math.sin(tilt))
            w.plate(top + o * r - d * (0.34 * r) + g * 12, W.unit(o * math.cos(tilt) - d * math.sin(tilt)), g, (18 + 0.52 * r, 5, 32), acc if j % 4 else T.after(acc) if T.after(acc) != dom else T.after(acc, 2))


def build(w):
    feet = T.spread(N, SEED, jitter=0.25)
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        acc = T.after(dom, 1 + i % 2)
        R = (150, 128, 164)[i % 3]
        H = (430, 350, 500)[i % 3]
        broken = i == 4
        glass = W.TEAMS[(W.TEAMS.index(dom) + 2 - i % 2) % 3]
        base = jar(w, d, R, H, glass, dom, i * 0.7, broken)
        if not broken:
            inside(w, base, d, R, H, i % 5, dom, acc, i)
        else:                                                   # it wanted more room, and took it
            rng = np.random.default_rng(5)
            goals = [W.unit(d * 900 + T.round_about(d, j * W.GOLDEN) * 330 * math.sqrt((j + 0.5) / 44)) * rng.uniform(830, 1090) for j in range(44)]
            trunk = [base + d * 24 + d * 200 * t + T.round_about(d, 2.0) * 22 * math.sin(4 * t) for t in np.linspace(0, 1, 7)]
            wood = T.reach(rng, trunk, goals, 38, kill=1.2, hold=0.45)
            w.part = "tree"
            T.limbs(w, wood, lambda load: 9.5 * load ** 0.48, dom)
            w.part = "crownleaf"
            for p, g in T.ends(wood):
                for j in range(5):
                    h = W.unit(g + T.round_about(g, j * 1.26) * 0.9)
                    T.leaf(w, p + h * 8, h, W.unit(p), 48, 30, acc, fold=0.3, thick=5)
            w.part = "shard"                                    # and the glass is still in the air
            for j in range(34):
                a = j * W.GOLDEN
                o = T.round_about(d, a)
                p = base + o * (R * 1.35 + 5.0 * j) + d * (170 + 9.0 * j)
                u = W.unit(o + T.round_about(o, j))
                w.plate(p, u, T.round_about(u, j * 2.0), (26 + 9 * (j % 3), 5, 42 - 6 * (j % 4)), glass)
        for z in range(2):
            b = T.ground(d, T.round_about(d, i + z * 3.0), R + 96, 2)
            w.sow(b, b, W.BED)


F = T.spread(N, SEED, jitter=0.25)
SIDE = lambda i, a: T.round_about(F[i], a)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 60},
    "jar": {"pos": (F[5] * 700 + SIDE(5, 1.0) * 400).tolist(), "target": (F[5] * 680).tolist(), "fov": 84},
    "broken": {"pos": (F[4] * 850 + SIDE(4, 1.0) * 640).tolist(), "target": (F[4] * 760).tolist(), "fov": 88},
    "inside": {"pos": (F[8] * 760 + SIDE(8, 2.0) * 60).tolist(), "target": (F[8] * 560).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Vault", "membrane": "Cutlery", "cytoplasm": ("Vespers", "globes"), "sky": "Homewiththeshopping"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Mass", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.7},
    {"species": "FallFern", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Hummingbird", "Space"), ("LeafInsect", "Charge"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Wisp", "Charge"))]
HIVES = []
