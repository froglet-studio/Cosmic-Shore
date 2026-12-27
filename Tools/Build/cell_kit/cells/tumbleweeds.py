"""A plant that lives in one place all summer, and in the autumn snaps off at the ankle and goes to see the world.

It is a ball of its own branches, and it has to roll, because every turn shakes out a few more seeds. Then there is a fence.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "tumbleweeds"
SEED = 1091
NAME = "Tumbleweeds"
DESCRIPTION = "In the autumn they break off at the ankle and go where the wind goes, round and round the world, shaking out seeds at every bounce. Most of them have met the fence. Fly into one through the gaps. It is a round room made of twigs, and it may set off again with you."
ORIGIN = {
    "maker": "dead flora that travels",
    "today": "a withered body stays where it stood",
    "needs": "a flora whose body lets go when it dies, rolls on the cell's current, and sows itself along the way",
}
AX = W.unit(np.array([0.12, 0.30, 0.95]))                       # the wind goes round this; the fence stands across it
X, Y = W.tangent_pair(AX)
FENCE = 2.55                                                    # where it stands, as an angle round the wind


def place(lon, lat, r):
    return ((X * math.cos(lon) + Y * math.sin(lon)) * math.cos(lat) + AX * math.sin(lat)) * r


def weed(w, c, spin, R, dom, k):
    """The ball. Every branch leaves the broken stem and goes over the outside to meet the others at the far side."""
    g = W.unit(spin)
    x, y = W.tangent_pair(g)
    rng = np.random.default_rng(int(k) + 7)
    n = 12
    w.part = "stem"
    w.rod([c - g * R * (1.16 - 0.10 * j) for j in range(4)], R * 0.15, R * 0.15, R * 0.11, dom)

    def on(a, b, r):
        return c + (g * -math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)) * r
    for j in range(n):
        a0 = j * math.tau / n + rng.normal() * 0.06
        sway = rng.uniform(-0.35, 0.35)
        bough = lambda b: on(a0 + sway * math.sin(b), b, R * (0.93 + 0.05 * math.sin(3 * b + j)))
        end = 2.55 + 0.25 * (j % 2)
        w.part = "bough"
        s = max(20, R * 0.21)
        w.rod(W.resample([bough(b) for b in np.linspace(0.16, end, 30)], s), 12, 10, s, dom, normal=lambda p: p - c, taper=lambda t: 1.35 - 0.75 * t)
        for q in range(5):                                      # forks, to left and right, on the same sphere
            b = 0.62 + 0.40 * q
            z = 1 if (q + j) % 2 else -1
            L = 0.62 * math.sin(min(b + 0.25, 2.6)) ** 0.2
            f = lambda t: on(a0 + sway * math.sin(b + 0.6 * t) + z * L * t / max(0.42, math.sin(min(2.6, b + 0.5 * t))) * 0.62, b + 0.62 * t, R * (1.0 + 0.07 * t))
            w.part = "twig"
            w.rod(W.resample([f(t) for t in np.linspace(0.12, 1, 8)], s), 8, 7, s, dom, normal=lambda p: p - c)
            e, u = f(1.0), W.unit(f(1.0) - f(0.8))
            w.part = "tip"
            h = W.unit(u + W.unit(e - c) * 0.9)
            w.plate(e + h * 11, W.unit(np.cross(h, u) + 1e-3), h, (13, 5, 26), T.after(dom, 1 + j % 2))


def build(w):
    rng = np.random.default_rng(3)
    # the fence, over the hill from one pole of the wind to the other
    w.part = "post"
    lats = np.linspace(-1.12, 1.12, 13)
    tops = []
    for i, lat in enumerate(lats):
        d = place(FENCE + 0.05 * math.sin(3 * lat), lat, 1)
        lean = W.unit(np.cross(AX, d)) * (0.18 + 0.12 * math.sin(i * 2.0))
        H = 285
        q = lambda t, d=d, lean=lean: d * (T.FLOOR + 4 + H * t) + lean * H * t
        T.stem(w, [q(t) for t in np.linspace(0, 1, 6)], lambda t: 19, 5, 40, W.TEAMS[2], thick=8)
        tops.append([q(t) for t in (0.24, 0.50, 0.76, 0.95)])
    w.part = "wire"
    for z in range(4):
        for i in range(len(tops) - 1):
            a, b = tops[i][z], tops[i + 1][z]
            L = np.linalg.norm(b - a)
            sag = W.unit(a + b) * (14 if (i, z) != (7, 2) else 60)
            w.rod([a + (b - a) * t - sag * math.sin(math.pi * t) for t in np.linspace(0.14, 0.86, max(3, round(L / 36)))], 9, 9, 36, W.TEAMS[1 if z % 2 else 0])
            for q in (0.3, 0.7):                                # barbs
                p = a + (b - a) * q - sag * math.sin(math.pi * q)
                w.plate(p + W.unit(p) * 13, AX, W.unit(p) + W.unit(b - a) * 0.5, (5, 5, 18), W.TEAMS[2])
    # those that have met it, in a drift three deep
    k = 0
    put = []
    for i, (dl, lat, r, R) in enumerate((
            (0.36, -0.62, 556, 118), (0.40, -0.12, 575, 140), (0.34, 0.33, 548, 110), (0.38, 0.76, 562, 124),
            (0.70, 0.12, 560, 124), (0.72, -0.44, 545, 108), (0.56, -0.36, 735, 112), (0.55, 0.12, 770, 126), (0.62, 0.56, 742, 116))):
        lon = FENCE - dl
        c = place(lon, lat, r)
        put.append((c, R))
        weed(w, c, T.round_about(W.unit(c), i * 2.1) + W.unit(c) * math.sin(i * 1.3), R, W.TEAMS[k % 3], k)
        k += 1
    # one that has gone over, and the rest still coming, each on its own bounces
    for i in range(12):
        lon = FENCE + 0.40 + i * 0.36
        lat = 0.62 * math.sin(i * 2.4)
        hop = abs(math.sin(i * 1.27 + 0.6))
        R = (122, 98, 142, 108)[i % 4]
        r = 432 + R * 1.08 + 330 * hop
        c = place(lon, lat, r)
        weed(w, c, T.round_about(W.unit(c), i * 1.9) + W.unit(c) * math.cos(i * 2.2), R, W.TEAMS[k % 3], k)
        w.part = "seed"                                         # the arc it came along, in seeds
        for q in range(15):
            back = 0.05 * (q + 2.6)
            h = abs(math.sin(i * 1.27 + 0.6 - back * 3.4))
            p = place(lon - back - R / r, lat + 0.03 * math.sin(q * 2.4), 440 + 330 * h + 22 * math.sin(q * 1.9))
            u = W.unit(rng.normal(size=3))
            w.plate(p, u, T.round_about(u, q), (12, 7, 22), T.after(W.TEAMS[k % 3], 1 + q % 2))
        k += 1
    w.part = "ripple"                                           # the ground, combed
    for i in range(150):
        lon = i * W.GOLDEN
        lat = math.asin(-0.93 + 1.86 * (i + 0.5) / 150)
        d = place(lon, lat, 1)
        go = W.unit(np.cross(AX, d))
        w.plate(d * (T.FLOOR + 6), W.unit(d + go * 0.25), AX - d * (AX @ d), (24, 6, 104), W.TEAMS[i % 3 if i % 7 == 0 else 0])
        if i % 6 == 0:
            w.sow(d * (T.FLOOR + 2), d, W.BED)


C = place(FENCE - 0.40, -0.12, 575)
SHOTS = {
    "whole": {"pos": place(FENCE - 0.75, 0.50, 1090).tolist(), "target": place(FENCE - 0.30, 0.0, 560).tolist(), "fov": 74},
    "fence": {"pos": place(FENCE + 0.62, -0.42, 760).tolist(), "target": place(FENCE - 0.2, 0.05, 590).tolist(), "fov": 98},
    "inside": {"pos": (C + place(FENCE - 0.4, 0.9, 40)).tolist(), "target": place(FENCE - 0.9, 0.1, 640).tolist(), "fov": 112},
    "coming": {"pos": place(FENCE + 1.9, 0.75, 940).tolist(), "target": place(FENCE + 2.5, -0.1, 600).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Wheelbarrow", "membrane": "Telegraph", "cytoplasm": ("Drought", "streams"), "sky": "Sundown"}
FLORA = [
    {"species": "Saxifrage", "element": "Charge", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.8},
    {"species": "StarMoss", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Space"), ("Gecko", "Charge"), ("Hornet", "Mass"), ("Ant", "Time"), ("Wisp", "Space"))]
HIVES = []
