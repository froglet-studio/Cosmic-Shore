"""A strawberry bed in June, from underneath, where the good ones are.

What we call the fruit is a swollen stalk, and the seeds on the outside are the fruits. The plant walks: it throws a
runner over the ground, puts down a new plant where the runner lands, and then lets go of it. Slugs open the ripe ones.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "strawberries"
SEED = 859
NAME = "Strawberry Bed"
DESCRIPTION = "Strawberries the size of balloons, hung on bent stalks under toothed leaves, every one studded with seeds. Slugs have opened some of them, so go in and look. Follow a runner to find the next plant."
ORIGIN = {
    "maker": "a living plant that walks across the garden on its hands",
    "today": "a plant spreads by seed, to a place it does not choose",
    "needs": "a plant that reaches out an arm and sets down its child where a pilot can cut it off",
}
N = 11


def berry(w, c, up, R, dom, seed, k, bitten):
    """Heart shaped, point down (`up` is toward the stalk), a seed sunk between every four cells."""
    x, y = W.tangent_pair(up)
    n, m = 16, 9

    def f(a, v):                                                # v 0 the shoulder, 1 the tip
        r = R * (math.sin(math.pi * min(1, 0.10 + 0.52 * v / 0.45)) if v < 0.38 else 1.0) ** 0.6
        r = R * (0.42 + 0.58 * math.sin(min(1, v / 0.34) * math.pi / 2)) if v < 0.34 else R * (1 - ((v - 0.34) / 0.66) ** 1.9 * 0.86)
        dent = 1 + 0.03 * math.cos(3 * a + k)
        return c + (x * math.cos(a) + y * math.sin(a)) * r * dent + up * R * (0.86 - 2.15 * v)
    us, vs = [math.tau * i / n for i in range(n + 1)], [j / m for j in range(m + 1)]
    gone = (lambda i, j: (i + k) % n < 5 and 2 <= j <= 6 and not ((i + k) % n in (0, 4) and j in (2, 6))) if bitten else None
    w.part = "flesh"
    T.sheet(w, f, us, vs, dom, skip=gone, thick=10, fill=0.93)
    w.part = "seed"
    for j in range(1, m):
        for i in range(n):
            if (i + j) % 2 or (gone and (gone(i, j) or gone(i, j - 1))):
                continue
            p = f(us[i], vs[j])
            o = W.unit(p - c + up * R * 0.2)
            t = W.unit(f(us[i], vs[j] + 0.03) - f(us[i], vs[j] - 0.03))
            w.plate(p + W.unit(np.cross(np.cross(t, o), t)) * 10, W.unit(np.cross(np.cross(t, o), t)), t, (R * 0.10, 9, R * 0.17), seed)


def calyx(w, c, up, R, dom, k):
    x, y = W.tangent_pair(up)
    w.part = "calyx"
    for i in range(9):
        a = i * math.tau / 9 + k
        o = x * math.cos(a) + y * math.sin(a)
        s = np.cross(up, o)
        L = R * (0.86 if i % 2 else 0.68)
        T.sheet(w, lambda u, v: c + up * R * (1.00 + 0.26 * math.sin(2.6 * v)) + o * (R * 0.10 + L * v) + s * (u - 0.5) * R * 0.36 * math.sin(math.pi * (0.24 + 0.68 * v)), (0, 1), (0, 0.36, 0.70, 1), dom, thick=6)


def trefoil(w, c, g, up, L, dom, k):
    """Three leaflets, pleated along their veins, toothed at the edge."""
    s = np.cross(up, g)
    for q in (-1, 0, 1):
        h = W.unit(g * math.cos(q * 1.35) + s * math.sin(q * 1.35))
        t = np.cross(up, h)
        B = L * 0.80
        f = lambda u, v: c + h * L * (0.08 + 0.92 * v - 0.12 * abs(2 * u - 1)) + t * (u - 0.5) * B * math.sin(math.pi * (0.10 + 0.70 * v)) ** 0.8 + up * L * (0.22 * abs(2 * u - 1) - 0.26 * v * v + (0.035 if int(round(u * 6)) % 2 else 0))
        w.part = "leaf"
        T.sheet(w, f, np.linspace(0, 1, 7), (0, 0.30, 0.64, 1.0), dom, thick=5)
        w.part = "tooth"
        for z in range(3):
            for e in (0, 1):
                v = 0.42 + 0.22 * z
                n = W.unit(t * (2 * e - 1) + h * 0.8)
                w.plate(f(e, v) + n * L * 0.05, up, n, (L * 0.10, 5, L * 0.12), dom)


def build(w):
    feet = T.spread(N, 859, jitter=0.3)
    fruit = T.share([1 + 0.1 * (i % 3) for i in range(N)])
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        red = T.after(dom)
        crown = d * (T.FLOOR + 30)
        w.part = "crown"
        T.stem(w, [d * h for h in np.linspace(T.FLOOR + 4, T.FLOOR + 74, 4)], lambda t: 36 - 6 * t, 7, 26, dom, thick=9, stagger=0.5)
        for j in range(4):                                      # leaves on stalks
            a = j * math.pi / 2 + i
            o = T.round_about(d, a)
            H = 330 + 90 * math.sin(j * 1.9 + i)
            e = lambda t: crown + d * H * math.sin(1.45 * t) + o * 165 * t ** 1.6
            w.part = "stem"
            w.rod([e(t) for t in np.linspace(0.12, 1, 11)], 13, 12, 34, dom, normal=o)
            up = W.unit(d - o * 0.25)
            trefoil(w, e(1), W.unit(o + d * 0.1 - up * ((o + d * 0.1) @ up)), up, 132, dom, j)
        for j in range(3):                                      # fruit on stalks bent double
            a = j * math.tau / 3 + i + 0.8
            o = T.round_about(d, a)
            R = (88, 62, 76)[(i + j) % 3]
            top = (430, 330, 380)[j]
            e = lambda t: crown + d * top * math.sin(math.pi * 0.66 * t) / 1.0 + o * 240 * t ** 1.3
            w.part = "stem"
            w.rod([e(t) for t in np.linspace(0.10, 1, 14)], 12, 11, 34, dom, normal=o)
            up = W.unit(e(0.97) - e(1.0) + d * 0.02)
            c = e(1.0) - up * R * 1.22
            if np.linalg.norm(c) - R * 1.4 > T.FLOOR:
                berry(w, c, up, R, red, T.after(dom, 2), i + j * 5, (i + j) % 3 == 0)
                calyx(w, c, up, R, dom, j)
        if i % 2 == 0:                                          # a flower
            o = T.round_about(d, i + 2.6)
            p = crown + d * 470 + o * 60
            w.part = "stem"
            w.rod([crown + (p - crown) * t + o * 30 * math.sin(3 * t) for t in np.linspace(0.12, 1, 11)], 9, 9, 38, dom, normal=o)
            n = W.unit(d + o * 0.4)
            x, y = W.tangent_pair(n)
            w.part = "petal"
            for z in range(5):
                g = x * math.cos(z * math.tau / 5) + y * math.sin(z * math.tau / 5)
                m = np.cross(n, g)
                T.sheet(w, lambda u, v: p + g * (16 + 58 * v) + m * (u - 0.5) * 66 * math.sin(math.pi * (0.18 + 0.60 * v)) + n * 12 * v * v, (0, 0.5, 1), (0, 0.5, 1), T.after(dom, 2), thick=5)
            for z in range(6):
                g = x * math.cos(z * math.tau / 6) + y * math.sin(z * math.tau / 6)
                w.plate(p + n * 9 + g * 9, n, g, (9, 9, 9), red)
        near = sorted((q for q in range(N) if q != i), key=lambda q: -float(d @ feet[q]))
        for q in near[:2]:                                      # runners, looping over the ground, with a child half way
            if q < i and i in sorted((z for z in range(N) if z != q), key=lambda z: -float(feet[q] @ feet[z]))[:2]:
                continue
            f = lambda t: W.unit(d + (feet[q] - d) * t) * (T.FLOOR + 22 + 95 * abs(math.sin(math.tau * t)))
            w.part = "runner"
            w.rod([f(t) for t in np.linspace(0.06, 0.94, 40)], 12, 11, 34, dom, normal=W.unit)
            m = f(0.5)
            u = W.unit(m)
            for z in range(3):
                o = T.round_about(u, z * math.tau / 3)
                trefoil(w, m + u * (62 + 18 * z) + o * 24, W.unit(o), u, 46, dom, z)
        for j in range(3):
            b = T.ground(d, T.round_about(d, i + 0.3 + j * math.tau / 3), 120, 2)
            w.sow(b, b, W.BED)


D0 = T.spread(N, 859, jitter=0.3)[3]
A0 = 3 + 0.8
O0 = T.round_about(D0, A0)
S0 = np.cross(D0, O0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "berry": {"pos": (D0 * 660 + O0 * 480 + S0 * 160).tolist(), "target": (D0 * 660 + O0 * 180).tolist(), "fov": 84},
    "under": {"pos": (D0 * 500 + S0 * 430).tolist(), "target": (D0 * 720 + O0 * 60).tolist(), "fov": 96},
    "bed": {"pos": (D0 * 1050 - O0 * 430).tolist(), "target": (D0 * 620).tolist(), "fov": 90},
}
PARTS = {"nucleus": "Nineofthem", "membrane": "Antcity", "cytoplasm": ("Bee", "layers"), "sky": "Dawn"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.0},
    {"species": "Marram", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Poppy", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Thistledown", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ladybird", "Charge"), ("Ladybird", "Space"), ("Rootvole", "Mass"), ("Hare", "Time"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Raccoon", "Space"))]
HIVES = [("Bee Hive", "Mass")]
