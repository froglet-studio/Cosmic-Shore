"""Foxgloves on a cleared hillside: towers of bells, all hanging on the side the sun comes from.

Each bell is a bee's front hall, with a lip to land on, a runway of ringed spots, and a guard of hairs. They open from the
bottom of the spire upward, so the lowest are already seed, the middle ones are open, and the top is a rope of buds nodding
over. A tall one carries eighty.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "foxglovewood"
SEED = 743
NAME = "Foxglove Spires"
DESCRIPTION = "Spires hung with bells big enough to fly into, spotted down the throat, all facing the light. Go up a spire from bell to bell, in at each lip and out again, to the nodding buds at the top."
ORIGIN = {
    "maker": "living plants that come up in a thousand where a forest has been felled, for one summer",
    "today": "a flower is a thing to pass, not a place to go in",
    "needs": "a bell that opens from the bottom of the spire upward as its crystals are collected",
}
N = 14
SUN = W.unit(np.array([0.55, 0.45, 0.70]))


def bell(w, c, g, up, S, dom, spot, k):
    """c the stalk end, g out toward the mouth, up its roof. The lower lip longer; spots inside on the floor."""
    s = np.cross(up, g)
    L = S * 1.75

    def f(a, t):                                                # a round from the roof, t from the stalk to the mouth
        r = S * (0.16 + 0.44 * math.sin(math.pi * 0.5 * min(1, 1.25 * t)) ** 0.9 + 0.10 * t + 0.13 * max(0, t - 0.82) / 0.18)
        low = (1 - math.cos(a)) / 2                             # 1 on the floor
        run = L * t * (1 + 0.24 * low * t)
        o = up * math.cos(a) + s * math.sin(a)
        return c + g * run + o * r * (1 + 0.10 * low * math.sin(math.pi * t)) - up * S * 0.16 * t * t
    us = np.linspace(0, math.tau, 12)
    w.part = "bell"
    T.sheet(w, f, us, (0, 0.17, 0.36, 0.56, 0.78, 1.0), dom, thick=5)
    w.part = "spot"
    for i in range(9):
        t = 0.36 + 0.075 * i
        a = math.pi + 0.42 * math.sin(i * 2.4)
        p = f(a, t)
        n = W.unit(c + g * L * t - p)
        w.plate(p + n * 7, n, g, (S * 0.12, 4, S * 0.12), W.BLUE if i % 3 == 0 else spot)
    w.part = "lobe"                                             # the lip, five lobes, the bottom one a landing stage
    for i in range(6):
        a = math.pi + (i - 2.5) * 0.42
        p, q = f(a, 0.9), f(a, 1.0)
        h = W.unit(q - p)
        o = up * math.cos(a) + s * math.sin(a)
        m = S * (0.36 - 0.07 * abs(i - 2.5))
        w.plate(q + W.unit(h + o * 0.55) * m * 0.55, np.cross(np.cross(h, o), W.unit(h + o * 0.55)), W.unit(h + o * 0.55), (S * 0.29, 5, m), dom)


def build(w):
    feet = T.spread(N, 743, jitter=0.4)
    k = 0
    for i, d in enumerate(feet):
        dom = W.TEAMS[i % 3]
        green = T.after(dom, 1 + (i // 3) % 2)
        sun = W.unit(SUN - d * (SUN @ d) + 1e-3)
        s = np.cross(d, sun)
        H = 700 - 40 * (i % 3)
        lean = 0.05
        axis = lambda t: d * (T.FLOOR + 6 + H * t - 34 * max(0, t - 0.86) ** 2 * 60) + sun * (H * lean * t * t + 150 * max(0, t - 0.80) ** 1.5) - s * 14 * math.sin(3 * t + i)
        w.part = "stem"
        T.stem(w, [axis(t) for t in np.linspace(0, 1, 40)], lambda t: 21 - 14 * t, 6, 34, green, thick=6, stagger=0.5)
        m = 15
        for j in range(m):
            t = 0.24 + 0.050 * j
            S = 54 * (1.06 - 0.80 * (j / m) ** 1.6)
            a = (0.0, 1.0, -1.0, 1.9, -1.9)[j * 2 % 5] * (1 - 0.15 * (j % 2))
            g0 = sun * math.cos(a) + s * math.sin(a)
            p = axis(t)
            if t < 0.33:                                        # gone to seed: a beaked capsule in its cup
                g = W.unit(g0 + d * 0.25)
                w.part = "capsule"
                T.stem(w, [p + g * z for z in (24, 44, 66, 84)], lambda u: 21 * math.sin(math.pi * (0.25 + 0.7 * u)), 6, 20, green, thick=5, stagger=0.5)
                continue
            if t > 0.86:                                        # buds, smaller and closer, nodding over
                g = W.unit(g0 - d * 0.35)
                w.part = "bud"
                T.stem(w, [p + g * z for z in np.linspace(12, 12 + S * 1.3, 4)], lambda u: S * 0.30 * math.sin(math.pi * (0.22 + 0.70 * u)), 6, S * 0.45, dom, thick=5, stagger=0.5)
                continue
            g = W.unit(g0 - d * (0.46 - 0.2 * (j / m)))          # bells hang a little down
            up = W.unit(d - g * (d @ g))
            c = p + g0 * 34
            w.part = "stalk"
            w.rod([p + g0 * 10, c], 8, 8, 24, green, normal=d)
            bell(w, c, g, up, S, dom, green, k)
            k += 1
        for j in range(9):                                      # a rosette of big soft leaves at the foot
            a = j * 2.39996 + i
            g = sun * math.cos(a) + s * math.sin(a)
            x = np.cross(d, g)
            L, B = 190 - 8 * j, 82
            lift = 0.35 + 0.11 * j
            f = lambda u, v, g=g, x=x, L=L, lift=lift: d * (T.FLOOR + 14 + 6 * j + L * (lift * v * 1.3 - 0.55 * v * v) + 0.20 * B * (2 * u - 1) ** 2 + 26 * v * v) + g * (24 + L * 0.95 * v) + x * (u - 0.5) * B * math.sin(math.pi * (0.10 + 0.82 * v)) ** 0.8
            w.part = "leaf"
            T.sheet(w, f, (0, 0.5, 1), (0.05, 0.28, 0.52, 0.76, 1), green, thick=5)
        for j in range(3):
            b = T.ground(d, T.round_about(d, j * math.tau / 3 + i), 226, 2)
            w.sow(b, b, W.BED)
    for j, c in enumerate(T.spread(30, 744, jitter=0.5)):       # what was felled: sawn stumps
        if max(float(c @ f) for f in feet) > math.cos(0.42):
            continue
        dom = W.TEAMS[j % 3]
        R = 50 + 12 * math.sin(j * 2)
        w.part = "stump"
        T.stem(w, [c * (T.FLOOR + z) for z in (10, 42, 78)], lambda t: R * (1 + 0.35 * math.exp(-4 * t)), 9, 36, dom, thick=10, stagger=0.5)
        for r in range(1, 4):
            w.ring(c * (T.FLOOR + 80), c, R * r / 3.6, 10, 7, 6 * r, dom, face="axis")
    # one team to a kind of thing, not to a plant: bark, leaf and fruit tell themselves apart from across the cell
    detail.paint(w, bell=W.TEAMS[1], lobe=W.TEAMS[1], spot=W.TEAMS[1], leaf=W.TEAMS[0], stem=W.TEAMS[2], stump=W.TEAMS[2], capsule=W.TEAMS[2], bud=W.TEAMS[2], stalk=W.TEAMS[2])


F = T.spread(N, 743, jitter=0.4)
D0 = max(F, key=lambda f: -abs(float(f @ SUN) - 0.1))
G0 = W.unit(SUN - D0 * (SUN @ D0))
S0 = np.cross(D0, G0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "spire": {"pos": (D0 * 730 + G0 * 440 + S0 * 160).tolist(), "target": (D0 * 780).tolist(), "fov": 88},
    "throat": {"pos": (D0 * 660 + G0 * 300).tolist(), "target": (D0 * 730 + G0 * 20).tolist(), "fov": 78},
    "hill": {"pos": (D0 * 560 - S0 * 420).tolist(), "target": (D0 * 780 + S0 * 120).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Oneofthegirls", "membrane": "Onetallgentleman", "cytoplasm": ("Warren", "streams"), "sky": "Hebroughtflowers"}
FLORA = [
    {"species": "Foxglove", "element": "Time", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "FallFern", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.8},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 15, "sites": W.BED, "scale": 1.0},
    {"species": "Lupin", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Time"), ("Bee", "Mass"), ("Hare", "Charge"), ("Stag", "Time"), ("Swallow", "Charge"), ("Butterfly", "Space"), ("Ladybird", "Time"))]
HIVES = [("Bee Hive", "Time")]
