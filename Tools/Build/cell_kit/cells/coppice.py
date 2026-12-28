"""A wood that has been cut a hundred times and is younger for it: every tree a ring of poles, every ring a different age.

Cut a hazel or an ash to the ground and it comes back as a dozen. So the woodman cuts one plot each winter and by the time
he has been round the first is ready again. Seven ages stand here side by side, from bare stumps to a tall ring you can
fly up the middle of, with the cut poles stacked, and hurdles woven to keep the deer off the new shoots.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "coppice"
SEED = 571
NAME = "The Coppice"
DESCRIPTION = "Every tree is a ring of poles, cut in a different winter. Drop into a tall ring from the top, slip out between the poles, and hop the woven fences to the next."
ORIGIN = {
    "maker": "living trees and a woodman, each keeping the other going for a thousand years",
    "today": "a plant that is shot down is gone until its crystal grows another",
    "needs": "a stump that comes back as many stems, so cutting a plant down is how you make more of it",
}
STOOLS = T.spread(19, 181, jitter=0.35)
AGE = [k * 4 % 7 for k in range(19)]
DOMS = T.share([0.4 + AGE[k] ** 1.1 for k in range(19)])


def stool(w, d, k, age, dom):
    wood = T.after(dom)
    n = (9, 15, 14, 12, 11, 10, 9)[age]
    R0 = 62 + 5 * age
    H = (34, 170, 290, 400, 500, 590, 660)[age]
    r = (15, 5.5, 7.5, 9.5, 12, 14, 16)[age]
    w.part = "stool"
    for i in range(14):
        o = T.round_about(d, i * math.tau / 14 + k)
        w.plate(T.ground(d, o, R0 - 2, 19), W.unit(o + d * 0.45), W.unit(d - o * 0.35), (R0 * math.tau / 14 * 0.86, 12, 30), wood)
    for i in range(n):
        o = T.round_about(d, i * math.tau / n + k + 0.05 * math.sin(i * 3))
        q = np.cross(d, o)
        h = H * (1 + 0.10 * math.sin(i * 2.4 + k))
        belly = (0, 96, 84, 72, 62, 54, 50)[age]
        p = lambda t: d * (T.FLOOR + 32 + h * t) + o * (R0 + belly * math.sin(t * 1.9) * (1 if t < 0.83 else 1)) + q * 9 * math.sin(4 * t + i)
        if age == 0:                                            # this winter's cut: slanted faces
            w.part = "cut"
            c = d * (T.FLOOR + 44) + o * (R0 - 2)
            for z in range(5):
                g = T.round_about(d, z * math.tau / 5)
                w.plate(c + g * 11, g, d, (12, 6, 34), wood)
            w.plate(c + d * 21, W.unit(d + o * 0.5), o, (23, 5, 23), T.after(dom, 2))
            continue
        w.part = "pole"
        if r > 11:
            T.stem(w, [p(t) for t in np.linspace(0, 1, 14)], lambda t: r * (1.15 - 0.75 * t), 5, 78, wood, thick=5, stagger=0.5)
        else:
            w.rod([p(t) for t in np.linspace(0, 1, 12)], r * 1.8, r * 1.7, 62, wood, normal=o, fill=0.95, taper=lambda t: 1.2 - 0.75 * t)
        w.part = "leaf"
        m = (0, 3, 4, 5, 6, 7, 8)[age]
        for j in range(m):
            t = 0.48 + 0.52 * (j + 0.5) / m if age > 2 else 0.25 + 0.75 * (j + 0.5) / m
            a = p(t)
            u = W.unit(p(min(1, t + 0.02)) - p(t - 0.02))
            s = 1 if j % 2 else -1
            g = W.unit(o * (0.9 if j % 3 else -0.8) + q * s + u * 0.5)
            L = 40 + 5 * age
            if age > 2:
                w.plate(a + g * 17, d, g, (4.5, 4.5, 28), wood)
            for z in (-1, 0, 1):
                b = W.unit(g + np.cross(g, d) * z * 1.1)
                T.leaf(w, a + g * (32 if age > 2 else 8) + b * (13 if z else 24), b, W.unit(d + b * 0.15), L * 0.85, L * 0.42, dom)
    if age >= 4:
        w.sow(d * (T.FLOOR + 40), d, W.BASKET)
    for i in range(2):
        b = T.ground(d, T.round_about(d, i * math.pi + k), R0 + 78, 2)
        w.sow(b, b, W.BED)


def hurdle(w, c, g, L, dom, k):
    """A woven panel: stakes, and rods that go in front of one and behind the next."""
    d = W.unit(c)
    g = W.unit(g - d * np.dot(g, d))
    f = np.cross(d, g)
    base = d * (T.FLOOR + 6)
    n = 7
    w.part = "stake"
    for i in range(n):
        x = (i / (n - 1) - 0.5) * L
        w.rod([base + g * x + d * h for h in (4, 60, 116)], 7, 7, 58, dom, normal=f)
    w.part = "weave"
    for j in range(7):
        for i in range(n):                                      # one length of rod to a stake, in front of it or behind
            c = base + g * (i / (n - 1) - 0.5) * L + d * (18 + 14 * j) + f * (9.5 if (i + j) % 2 else -9.5)
            w.plate(c, f, g, (9, 5, L / (n - 1) * 1.02), T.after(dom) if j % 3 == 1 else dom)


def cords(w, c, g, dom, k):
    """Cut poles, stacked with their round ends in a honeycomb."""
    d = W.unit(c)
    g = W.unit(g - d * np.dot(g, d))
    f = np.cross(d, g)
    w.part = "cord"
    for j in range(4):
        for i in range(6 - j):
            p = d * (T.FLOOR + 32 + 27 * j) + f * (i - (5 - j) / 2) * 31
            for z in range(5):
                o = f * math.cos(z * math.tau / 5) + d * math.sin(z * math.tau / 5)
                for x in (-0.76, 0.76):
                    w.plate(p + o * 11.5 + g * x * 50, o, g, (12.5, 5, 71), dom)
            for q in (-1, 1):
                w.plate(p + g * q * 80, g, d, (15, 4, 15), T.after(dom, 2))


def build(w):
    for k, d in enumerate(STOOLS):
        stool(w, d, k, AGE[k], DOMS[k])
    done = set()
    n = 0
    for k in range(len(STOOLS)):                                # fences across the ways between one plot and the next
        for j in np.argsort(-(STOOLS @ STOOLS[k]))[1:5]:
            e = (min(k, int(j)), max(k, int(j)))
            if e in done:
                continue
            done.add(e)
            m = W.unit(STOOLS[e[0]] + STOOLS[e[1]])
            if np.sort(STOOLS @ m)[-3] > np.sort(STOOLS @ m)[-2] - 0.02:
                continue
            go = STOOLS[e[1]] - STOOLS[e[0]]
            if n % 4 == 3:
                cords(w, m, go, W.TEAMS[n // 4 % 3], n)
            else:
                hurdle(w, m, np.cross(m, go), 182, W.TEAMS[n % 3], n)
            n += 1


TALL = [k for k in range(19) if AGE[k] == 6][0]
YOUNG = [k for k in range(19) if AGE[k] == 2][0]
D0, D1 = STOOLS[TALL], STOOLS[YOUNG]
O0, O1 = T.round_about(D0, 1.0), T.round_about(D1, 1.0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "ring": {"pos": (D0 * 730 + O0 * 400).tolist(), "target": (D0 * 740).tolist(), "fov": 88},
    "down": {"pos": (D0 * 1150).tolist(), "target": (D0 * 450).tolist(), "fov": 88},
    "fence": {"pos": (W.unit(D1 + O1 * 0.62) * 590).tolist(), "target": (D1 * 500).tolist(), "fov": 92},
}
PARTS = {"nucleus": "Twicealongthetop", "membrane": "Couldyouturnitdown", "cytoplasm": ("Wheredidiputit", "layers"), "sky": "Saplings"}
FLORA = [
    {"species": "Foxglove", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.9},
    {"species": "Gentian", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.0},
    {"species": "Morel", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Space", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Time"), ("Stag", "Space"), ("Ladybird", "Time"), ("Butterfly", "Charge"), ("WeaverBird", "Time"), ("Porcupine", "Mass"), ("Grasshopper", "Time"))]
HIVES = [("Bee Hive", "Time")]
