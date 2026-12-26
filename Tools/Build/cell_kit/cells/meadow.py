"""A meadow before sunrise, from the ground: blades of grass as high as towers, bowed over by the dew on their tips.

Every blade is a keel, two halves folded along a rib, and it bends as far as the water on it asks. So the wood is all
arches, and at the end of each arch hangs a drop as big as a room. Oat heads stand above them, and one air moves it all.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "meadow"
SEED = 443
NAME = "Dew Meadow"
DESCRIPTION = "Blades of grass as tall as towers, each bowed by the drop of dew at its tip. Fly the arches, thread the hanging drops, and rise through the oat heads into the light."
ORIGIN = {
    "maker": "living grass, and a cold night that hung water on it",
    "today": "no plant in the game bends under what it carries",
    "needs": "a blade that bows as crystals gather on its tip and springs up when a pilot takes them",
}
TUFTS = T.spread(17, 97, jitter=0.35)
WIND = W.unit(np.array([0.5, 0.2, 0.85]))
DOMS = T.share([1 + 0.002 * k for k in range(17)])


def blade(w, foot, d, o, L, bow, wide, dom, k, curl=0.0):
    """Up first and then over: two halves along a rib. Returns the tip and the way it points."""
    n = max(6, round(L / 48))
    p, g = np.array(foot, float), W.unit(d + o * 0.12)
    s = np.cross(d, o)
    pts, dirs = [p], [g]
    for i in range(n):
        t = i / n
        a = bow * (0.55 + 1.0 * t) / n
        g = W.unit(g * math.cos(a) + np.cross(s, g) * -math.sin(a) + s * curl / n)
        p = p + g * L / n
        pts.append(p)
        dirs.append(g)
    w.part = "blade"
    for i in range(n):
        t = (i + 0.5) / n
        a, b, g = pts[i], pts[i + 1], dirs[i + 1]
        up = np.cross(g, s)
        r = wide * (0.50 + 1.5 * t - 1.9 * t ** 2.0)
        for q in (-1, 1):
            h = s * q * math.cos(0.42) + up * math.sin(0.42)
            w.add((a + b) / 2 + h * r * 0.29, W.frame(b - a, np.cross(g, h)), (max(5, r * 0.54), 4, np.linalg.norm(b - a) * 0.95), W.BLUE if (i * 2 + (q > 0) + k * 5) % 31 == 0 else dom)
    return pts, dirs


def dew(w, c, r, d, dom, k):
    """A drop: bands of glass with light between, drawn to a point where it hangs."""
    w.part = "dew"
    n = max(5, round(r / 6))
    rows = 5 if r > 28 else 3
    for j in range(rows):
        a, b = (j + 0.08) / rows * math.pi, (j + 0.94) / rows * math.pi
        f = lambda x: (math.sin(x) * (1 - 0.30 * max(0.0, math.cos(x))), math.cos(x) * (1.25 if math.cos(x) > 0 else 1.0))
        (r0, h0), (r1, h1) = f(a), f(b)
        for i in range(n):
            o = T.round_about(d, (i + 0.5 * (j % 2)) * math.tau / n + k)
            p, q = c + (o * r0 + d * h0) * r, c + (o * r1 + d * h1) * r
            w.add((p + q) / 2, W.frame(q - p, (p + q) / 2 - c), (max(5, (r0 + r1) / 2 * r * math.tau / n * 0.72), 4, np.linalg.norm(q - p) * 0.92), dom)


def oat(w, d, o, H, dom, k):
    """A stalk with nodes, and at the top a loose spray of husks, each hung on a thread."""
    s = np.cross(d, o)
    p = lambda t: d * (T.FLOOR + 3 + H * t) + o * 74 * t ** 3
    w.part = "culm"
    w.rod([p(t) for t in np.linspace(0, 1, 16)], 9, 9, 44, dom, normal=o, fill=0.95, taper=lambda t: 1.25 - 0.7 * t)
    for i in range(12):
        t = 0.56 + 0.44 * i / 12
        h = W.unit(T.round_about(d, i * 2.39996 + k) + d * 0.25)
        l = 104 * (1.05 - 0.7 * (t - 0.56) / 0.44)
        a, b = p(t), p(t) + h * l - d * l * 0.16
        w.part = "thread"
        w.rod([a + h * 6, (a + b) / 2 + d * 9, b], 4, 4, 40, dom, normal=d)
        w.part = "husk"
        g = W.unit(h * 0.45 - d)
        for q in (-1, 1):
            x = np.cross(g, h) * q
            w.plate(b + g * 23 + x * 7, x + h * 0.3 * q, g + x * 0.20, (15, 5, 44), T.after(dom, 2) if i % 3 else dom)


def build(w):
    rng = np.random.default_rng(SEED)
    for k, d in enumerate(TUFTS):
        dom = DOMS[k]
        lean = W.unit(WIND - d * np.dot(WIND, d))
        for i in range(9):
            o = W.unit(T.round_about(d, i * math.tau / 9 + k) + lean * 0.35)
            L = 700 + 130 * math.sin(i * 2.7 + k) if i % 2 == 0 else 470 + 70 * math.sin(i + k)
            bow = 1.95 + 0.45 * math.sin(i * 1.9 + k * 0.7) + (0.35 if i % 2 else 0)
            pts, dirs = blade(w, T.ground(d, o, 20 + 7 * (i % 3), 4), d, o, L, bow, 70 if i % 2 == 0 else 52, dom, k * 7 + i, 0.25 * math.sin(i * 3 + k))
            tip = pts[-1]
            r = 33 if i % 2 == 0 else 21
            e = W.unit(tip)
            if np.linalg.norm(tip) - 2.3 * r > 430:
                dew(w, tip - e * r * 1.38, r, e, T.after(dom), k + i)
            for j in (3, 5, 7):                                 # small beads along the edge, standing on the blade
                if j < len(pts) - 2 and (i + j + k) % 2:
                    s = np.cross(d, o) * (1 if j % 4 == 3 else -1)
                    up = np.cross(dirs[j], np.cross(d, o))
                    dew(w, pts[j] + s * 15 + up * (-1 if np.dot(up, e) < 0 else 1) * 19, 10, up * (-1 if np.dot(up, e) < 0 else 1), T.after(dom), j)
            if i % 3 == 1:
                w.sow(pts[4] + W.unit(pts[4]) * 9, W.unit(pts[4]), W.LEDGE)
        for i in range(4):
            b = T.ground(d, T.round_about(d, i * math.tau / 4 + k + 0.5), 104 + 20 * (i % 2), 2)
            w.sow(b, b, W.BED)
    gaps = [d for d in T.spread(60, 23, jitter=0.4) if (TUFTS @ d).max() < math.cos(0.235)]
    for k, d in enumerate(gaps[:12]):
        oat(w, d, W.unit(WIND - d * np.dot(WIND, d)), 610 + 40 * math.sin(k * 2), W.TEAMS[k % 3], k)


D0 = TUFTS[2]
O0 = W.unit(WIND - D0 * np.dot(WIND, D0))
S0 = np.cross(D0, O0)
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 20, "radius": 1080, "distance": 0.82, "centreOrigin": True, "fov": 48},
    "arch": {"pos": (D0 * 560 + S0 * 390).tolist(), "target": (D0 * 690).tolist(), "fov": 92},
    "drop": {"pos": (D0 * 730 + O0 * 430 + S0 * 60).tolist(), "target": (D0 * 700 + O0 * 180).tolist(), "fov": 86},
    "above": {"pos": (D0 * 1110 + O0 * 180).tolist(), "target": (D0 * 640 - O0 * 40).tolist(), "fov": 86},
}
PARTS = {"nucleus": "SeedHead", "membrane": "Butterflies", "cytoplasm": ("Butterfly", "even"), "sky": "Pencil"}
FLORA = [
    {"species": "Groundsel", "element": "Mass", "count": 10, "cap": 15, "sites": W.BED, "scale": 0.7},
    {"species": "Allium", "element": "Charge", "count": 14, "cap": 20, "sites": W.BED, "scale": 0.9},
    {"species": "Gentian", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.0},
    {"species": "FrostFlower", "element": "Time", "count": 10, "cap": 15, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mantid", "Time"), ("Mantid", "Mass"), ("Ant", "Time"), ("Butterfly", "Charge"), ("Butterfly", "Space"), ("PeacockSpider", "Time"), ("Firefly", "Time"))]
HIVES = [("Bee Hive", "Time")]
