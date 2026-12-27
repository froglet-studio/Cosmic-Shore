"""The inside of a fig, which is a garden turned outside in.

A fig is not a fruit. It is a meadow rolled up with its flowers on the inside and one door, and the door is shut with scales. A
wasp who has lost her wings getting through it is the only visitor the flowers will ever have.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "insidefig"
SEED = 1013
NAME = "Inside a Fig"
DESCRIPTION = "A meadow rolled up into a ball with all its flowers on the inside. There is no ground and no sky, only flowers from every side, and one way in, stopped with scales like a spiral stair. The wasps who squeezed through it left their wings at the door."
ORIGIN = {
    "maker": "a living fig, and the one creature it opens for",
    "today": "plants grow on the core and look outward",
    "needs": "a flora that seeds on the membrane and flowers toward the middle, so a cell can be a garden with no outside",
}
N = 620
DOOR = W.unit(np.array([0.44, 0.52, 0.73]))
X, Y = W.tangent_pair(DOOR)


def floret(w, d, L, kind, dom, face, k):
    """A stalk from the wall and a small flower at the end of it, looking at the core."""
    lean = T.round_about(d, k * 2.4)
    foot = d * 1150
    e = lambda t: foot - d * L * t + lean * 0.17 * L * t * t
    g = W.unit(e(1.0) - e(0.8))
    w.part = "stalk"
    n = max(2, round(L / 62))
    w.rod([e(t) for t in np.linspace(0, 1, n + 1)], 14, 14, L / n, dom, taper=lambda t: 1.3 - 0.5 * t)
    c = e(1.0)
    x, y = W.tangent_pair(g)
    w.part = "floret"
    m = (5, 5, 6)[kind]
    for j in range(m):                                          # a cup, a star or a brush
        a = j * math.tau / m + k
        o = x * math.cos(a) + y * math.sin(a)
        h = W.unit(g * (1.1, 0.35, 1.6)[kind] + o)
        S = (50, 58, 54)[kind]
        w.plate(c + o * (16, 12, 12)[kind] + h * S * 0.55, np.cross(h, np.cross(g, o)), h, ((36, 36, 15)[kind], 7, S), face)
    w.part = "seed"
    if kind != 1:
        w.plate(c + g * 22, o, g, (17, 17, 32 if kind else 22), T.after(face) if T.after(face) != dom else T.after(face, 2))


def wasp(w, c, go, up, S, dom, wing, winged):
    s = np.cross(up, go)
    w.part = "wasp"
    T.turned(w, c - go * S * 0.52, go, lambda v: (S * 0.20 * math.sin(math.pi * (0.07 + 0.84 * v)), S * (-0.48 + 0.80 * v)), 9, 7, lambda i, j: wing if j % 3 == 1 else dom, thick=7)
    T.turned(w, c + go * S * 0.14, go, lambda v: (S * 0.17 * math.sin(math.pi * (0.10 + 0.80 * v)), S * (-0.20 + 0.42 * v)), 8, 4, dom, thick=7)
    T.turned(w, c + go * S * 0.52, go, lambda v: (S * 0.13 * math.sin(math.pi * (0.10 + 0.80 * v)), S * (-0.13 + 0.26 * v)), 7, 3, dom, thick=6)
    w.rod([c - go * S * (1.02 + 0.2 * t) - up * S * 0.12 * t for t in (0, 1, 2)], 6, 6, S * 0.2, dom)
    for z in (-1, 1):
        for j in range(3):
            a = c + go * S * (0.26 - 0.16 * j) + s * z * S * 0.17
            b = a + s * z * S * 0.24 + up * S * 0.10
            e = b + s * z * S * 0.12 - up * S * 0.34 + go * S * 0.10 * (1 - j)
            w.rod([a, b, e], S * 0.045, S * 0.045, S * 0.26, dom)
        h = [c + go * S * 0.64 + s * z * S * 0.06 + go * S * 0.34 * t + s * z * S * 0.22 * t + up * S * 0.16 * math.sin(2.4 * t) for t in (0, 0.5, 1)]
        w.rod(h, S * 0.04, S * 0.04, S * 0.2, dom)
        if winged:
            w.part = "wing"
            g = W.unit(-go * 0.55 + s * z)
            f = lambda u, v: c + go * S * 0.12 + up * S * 0.16 + g * S * 0.98 * v + np.cross(up, g) * z * S * 0.40 * (u - 0.5) * math.sin(math.pi * (0.12 + 0.76 * v)) + up * S * 0.14 * v
            T.sheet(w, f, np.linspace(0, 1, 4), np.linspace(0, 1, 6), wing, thick=4)
            w.part = "wasp"


def build(w):
    rows = W.unit(np.array([[math.cos(i * W.GOLDEN) * math.sqrt(1 - (1 - 2 * (i + 0.5) / N) ** 2), 1 - 2 * (i + 0.5) / N, math.sin(i * W.GOLDEN) * math.sqrt(1 - (1 - 2 * (i + 0.5) / N) ** 2)] for i in range(N)]))
    # the door: scales that lap one another in a spiral, a tunnel you go round to get through
    a0, a1, a2 = W.TEAMS
    w.part = "scale"
    for j in range(66):
        v = j / 65
        a = j * W.GOLDEN
        o = X * math.cos(a) + Y * math.sin(a)
        r = 270 - 150 * v
        z = 1105 - 300 * v
        g = W.unit(-DOOR * 0.75 - o * (0.45 - 0.2 * v))
        w.plate(DOOR * z + o * r + g * 25, np.cross(g, np.cross(DOOR, o)), g, (92 - 34 * v, 10, 118 - 30 * v), W.TEAMS[j % 3])
    bend = lambda d: 0.5 + 0.5 * math.sin(3 * d[0] + 2 * d[1] * 1.7 + 1)
    for i, d in enumerate(rows):
        c = float(d @ DOOR)
        if c > 0.955:
            continue
        kind = 2 if c > 0.62 else (0 if (i % 5) else 1)         # those with pollen stand near the door, where she leaves
        q = bend(d)
        L = 95 + 190 * q + (40 if kind == 2 else 0)
        band = int((math.atan2(d @ Y, d @ X) + math.pi) / math.tau * 3 + 0.7 * math.sin(4 * c)) % 3
        dom = W.TEAMS[band]
        floret(w, d, L, kind, dom, T.after(dom, 1 + (i % 7 == 0)), i)
        if i % 9 == 4:
            w.sow(d * 1140, -d, W.WATER)
    # the flesh they stand in: low folds along the wall, pole to pole from the door
    w.part = "flesh"
    for j in range(15):
        a = j * math.tau / 15
        for k in range(17):
            b = 0.36 + 2.62 * (k + 0.5) / 17
            aa = a + 0.18 * math.sin(3 * b + j)
            d = DOOR * math.cos(b) + (X * math.cos(aa) + Y * math.sin(aa)) * math.sin(b)
            t = -DOOR * math.sin(b) + (X * math.cos(aa) + Y * math.sin(aa)) * math.cos(b)
            w.plate(d * 1163, d, t, (58 * math.sin(b) + 12, 9, 170), W.TEAMS[j % 3])
    # the visitors, and what they paid at the door
    for i, d in enumerate(T.spread(7, 5, jitter=0.3)):
        g = T.round_about(d, i * 1.9)
        wasp(w, d * (640 + 40 * (i % 3)), g, d, 150, W.TEAMS[i % 3], T.after(W.TEAMS[i % 3]), i % 3 == 0)
    w.part = "shed"
    for j in range(8):
        a = j * math.tau / 8
        o = X * math.cos(a) + Y * math.sin(a)
        c = DOOR * (770 - 26 * (j % 3)) + o * (235 + 30 * (j % 2))
        g = W.unit(o * 0.5 + np.cross(DOOR, o) + DOOR * 0.3 * math.sin(j))
        f = lambda u, v: c + g * 120 * (v - 0.5) + np.cross(DOOR, g) * 48 * (u - 0.5) * math.sin(math.pi * (0.12 + 0.76 * v))
        T.sheet(w, f, np.linspace(0, 1, 4), np.linspace(0, 1, 5), W.TEAMS[j % 3], thick=4)
    for i, d in enumerate(T.spread(24, 63, jitter=0.4)):
        w.sow(d * (T.FLOOR + 2), d, W.BED)


SHOTS = {
    "whole": {"pos": (X * 800 - DOOR * 80).tolist(), "target": (-X * 300 + DOOR * 180 + Y * 420).tolist(), "fov": 104},
    "meadow": {"pos": (-DOOR * 560 + X * 240).tolist(), "target": (-DOOR * 1000 - X * 380).tolist(), "fov": 96},
    "door": {"pos": (DOOR * 470 + X * 90).tolist(), "target": (DOOR * 1050).tolist(), "fov": 92},
    "wasp": {"pos": (T.spread(7, 5, jitter=0.3)[3] * 800 + T.round_about(T.spread(7, 5, jitter=0.3)[3], 5.0) * 300).tolist(), "target": (T.spread(7, 5, jitter=0.3)[3] * 670).tolist(), "fov": 84},
}
PARTS = {"nucleus": "Butterflybush", "membrane": "Monkeyvines", "cytoplasm": ("Perry", "clumps"), "sky": "Veil"}
FLORA = [
    {"species": "GlowThreads", "element": "Space", "count": 7, "cap": 10, "sites": W.WATER, "scale": 0.7},
    {"species": "Protea", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Saxifrage", "element": "Charge", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hornet", "Time"), ("Hornet", "Space"), ("Ant", "Charge"), ("Spore", "Mass"), ("Beetle", "Time"), ("Wisp", "Space"))]
HIVES = []
