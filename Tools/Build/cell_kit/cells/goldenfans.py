"""Ginkgos on the one day they fall: every leaf is a folding fan, and the whole wood drops them within the hour.

The tree is older than flowers and has never had a relation. Its leaves have no middle rib; the veins fork, and fork, all
the way to a wavy edge with one notch. On the boughs they stand in bunches, open like hands of cards. Below they come down
turning, and the ground is already paved with them.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "goldenfans"
SEED = 661
NAME = "Golden Fans"
DESCRIPTION = "Ancient trees with leaves like folding fans, each wide enough to shelter a squadron, all letting go within the hour. Ride down between the turning fans to a floor paved with them."
ORIGIN = {
    "maker": "living trees, the last of a family older than flowers, on the one day they drop everything",
    "today": "leaves are lost one at a time to whoever hits them",
    "needs": "a tree that lets all its leaves go at once when its last crystal is taken",
}
N = 8


def fan(w, c, g, up, S, dom, k, spread=1.9, stalk=0.8, cup=0.25):
    """One leaf: c the point the veins start from, g the way it opens, up its face. A notch in the middle; the edge waves."""
    g = W.unit(g)
    up = W.unit(up - g * (up @ g))
    s = np.cross(up, g)
    m = 12
    for i in range(m):
        a = ((i + 0.5) / m - 0.5) * spread
        h = W.unit(g * math.cos(a) + s * math.sin(a) + up * cup * abs(a))
        x = W.unit(np.cross(up, h))
        n = np.cross(h, x)
        lift = (4 if i % 2 else -4)                             # pleated
        reach = S * (1.0 + 0.055 * math.sin(i * 1.9 + k)) * (0.66 if i in (5, 6) else 1.0) * (1 - 0.10 * abs(a) ** 2)
        da = spread / m
        w.part = "fan"
        for z, (p, q) in enumerate(((0.12, 0.40), (0.40, 0.70), (0.70, 1.0))):
            r = reach * (p + q) / 2
            w.plate(c + h * r + n * lift * (0.4 + p), W.unit(n + x * (0.35 if i % 2 else -0.35)), h, (r * da * 0.93, 4, reach * (q - p) * 0.95), W.BLUE if z == 2 and i == 5 and k % 3 == 0 else dom)
    if stalk:
        w.part = "stalk"
        w.rod([c - g * S * stalk * t - up * S * 0.16 * stalk * math.sin(2.2 * t) for t in np.linspace(-0.08, 1, 5)], 6, 6, S * 0.26, dom, normal=up)


def build(w):
    feet = T.spread(N, 661, jitter=0.3)
    k = 0
    for i, d in enumerate(feet):
        wood = W.TEAMS[i % 3]
        x, y = W.tangent_pair(d)
        o = T.round_about(d, i * 2.0)
        axis = lambda h: d * (T.FLOOR + h) + o * 34 * math.sin(h * 0.006 + i)
        w.part = "trunk"
        T.stem(w, [axis(h) for h in np.linspace(4, 640, 26)], lambda t: 34 - 20 * t + 26 * math.exp(-12 * t), 8, 42, wood, thick=9, stagger=0.5, furrow=0.12)
        for j in range(9):                                      # long straight boughs, a bunch of fans at every spur
            h = 215 + 50 * j
            a = j * 2.39996 + i
            g = x * math.cos(a) + y * math.sin(a)
            L = 275 - 17 * j + 18 * math.sin(j * 2.1)
            f = lambda t: axis(h) + g * (24 + L * t) + d * (0.50 * L * t - 0.12 * L * t * t)
            tip = f(1)
            if np.linalg.norm(tip) > 1090:
                L *= 0.7
            w.part = "bough"
            T.stem(w, [f(t) for t in np.linspace(0, 1, 9)], lambda t: 11 - 6 * t, 5, 32, wood, thick=5, stagger=0.5)
            for z, t in enumerate((0.42, 0.72, 1.0)):
                p = f(t)
                s = np.cross(d, g)
                for v in range(2 if t < 1 else 3):
                    b = W.unit(s * (1 if (z + v) % 2 else -1) * (0.9 if t < 1 or v else 0.05) + g * 0.55 + d * (0.35 - 0.4 * v))
                    S = 86 + 12 * math.sin(k * 1.7)
                    c = p + b * S * 0.52
                    if np.linalg.norm(c + b * S) > 1160:
                        continue
                    fan(w, c, b, W.unit(d + g * 0.3 - b * 0.2), S, T.after(wood, 1 + (i // 3 + j) % 2) if True else wood, k, stalk=0.5)
                    k += 1
        for j in range(3):
            b = T.ground(d, T.round_about(d, j * math.tau / 3 + i), 122, 2)
            w.sow(b, b, W.BED)
    rng = np.random.default_rng(661)
    air = []
    for j, c in enumerate(T.spread(46, 662, jitter=0.5)):       # coming down
        r = 560 + 480 * ((j * 0.618) % 1)
        near = max(float(c @ f) for f in feet)
        if near > math.cos(150 / r):
            continue
        g = W.unit(rng.normal(size=3))
        up = W.unit(np.cross(g, rng.normal(size=3)))
        fan(w, c * r, g, up, 112 + 26 * math.sin(j), W.TEAMS[j % 3], j, spread=2.1, stalk=0.85, cup=0.35)
    for j, c in enumerate(T.spread(58, 663, jitter=0.35)):      # and down
        if max(float(c @ f) for f in feet) > math.cos(0.20):
            continue
        g = T.round_about(c, j * 2.4)
        fan(w, c * (T.FLOOR + 14) - g * 40, g, c, 88, W.TEAMS[j % 3], j, spread=1.9, stalk=0, cup=0.02)


F = T.spread(N, 661, jitter=0.3)
D0 = F[3]
X0, Y0 = W.tangent_pair(D0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "tree": {"pos": (D0 * 780 + X0 * 520).tolist(), "target": (D0 * 850).tolist(), "fov": 86},
    "falling": {"pos": (D0 * 700 + Y0 * 330).tolist(), "target": (D0 * 640 + Y0 * 800).tolist(), "fov": 94},
    "floor": {"pos": (D0 * 640 - Y0 * 420).tolist(), "target": (D0 * 430 - Y0 * 60).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Bud", "membrane": "Roots", "cytoplasm": ("Petal", "layers"), "sky": "Hearth"}
FLORA = [
    {"species": "Ginkgo", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Ginkgo", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "StarMoss", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "Horsetail", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crane", "Time"), ("Crane", "Space"), ("Peafowl", "Charge"), ("Butterfly", "Time"), ("Hare", "Mass"), ("Raccoon", "Time"), ("Swallow", "Space"))]
HIVES = [("Bee Hive", "Time")]
