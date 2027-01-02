"""Six water wheels on one stream: it runs along a wooden flume, pours over a wheel, and races away along the ground to the next.

A wheel is two rims, spokes, and a row of buckets between the rims. The buckets on the falling side are full and those on the rising side are
empty, which is the whole reason that it turns.
"""
import math

import numpy as np

import land
import world as W

KEY = "millrace"
SEED = 701
NAME = "Mill Race"
DESCRIPTION = "One stream turns six great wheels on its way round the world. Ride the flume until it runs out, drop with the water over the buckets, and slip out between the spokes."
ORIGIN = {
    "maker": "something fixed in a current that turns because it is heavier on one side, and pays for its keep by lifting",
    "today": "currents push creatures along and nothing makes use of them (ECOSYSTEM 41.3)",
    "needs": "a form that a current can turn",
}
F = W.frame([0.38, 0.62, 0.69], [0.8, -0.6, 0.1])
SITES = [F[:, 0], F[:, 1], F[:, 2], -F[:, 0], -F[:, 1], -F[:, 2]]
NEXT = [1, 2, 3, 4, 5, 0]
HUB, R, HALF = 742.0, 196.0, 44.0


def site(k):
    """(up, the way the water runs, across) at wheel k."""
    d = SITES[k]
    e = SITES[NEXT[k]]
    go = W.unit(e - d * (e @ d))
    return d, go, np.cross(d, go)


def wheel(w, k):
    d, go, x = site(k)
    c = d * HUB
    team, trim, water = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    way = lambda a: d * math.cos(a) + go * math.sin(a)          # a turns from the top, down the side the water falls on
    n = 24
    for s in (-1, 1):
        w.part = "rim"
        for i in range(n):
            o = way(math.tau * (i + 0.5) / n)
            w.plate(c + o * R + x * s * HALF, x, np.cross(x, o), (30, 9, math.tau * R / n * 0.95), team)
        w.part = "spoke"
        for i in range(8):
            o = way(math.tau * i / 8 + 0.2)
            w.rod([c + o * 34 + x * s * HALF, c + o * (R - 18) + x * s * HALF], 13, 8, 50, trim, normal=lambda _c: x)
        w.part = "hub"
        for i in range(8):
            o = way(math.tau * (i + 0.5) / 8)
            w.plate(c + o * 24 + x * s * HALF, o, x, (19, 9, 24), team)
    w.part = "hub"
    w.rod([c - x * 116, c + x * 116], 16, 16, 58, trim)
    for i in range(n):                                           # the buckets, and what is in them
        a = math.tau * i / n
        o, t = way(a), np.cross(x, way(a))
        w.part = "bucket"
        w.plate(c + o * (R + 2), W.unit(t + 0.55 * o), x, (34, 6, 2 * HALF - 14), team)
        if 0.05 < a < 2.3:
            w.part = "water"
            w.plate(c + o * (R + 4) + t * 15, W.unit(d + 0.2 * t), x, (15, 14, 2 * HALF - 18), water)
    for s in (-1, 1):                                            # the frame it hangs in
        w.part = "frame"
        for g in (-1, 1):
            w.rod([d * 462 + x * s * 128 + go * g * 96, c + x * s * 108 + go * g * 12], 15, 15, 48, trim, normal=lambda _c: x)
        w.plate(d * 566 + x * s * 122, x, go, (15, 12, 108), trim)
        w.plate(c + x * s * 108, d, go, (30, 22, 40), team)
    w.sow(c + d * (R + 24) - go * 10, d, W.BASKET)
    w.sow(d * 460 + x * 178, d, W.BED)
    w.sow(d * 460 - x * 178, d, W.LEDGE)


def flume(w, k):
    """The wooden channel that brings the water to the top of the wheel, on trestles, and the fall off the end of it."""
    d, go, x = site(k)
    trim, water = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    top = HUB + R + 46
    at = lambda f: W.unit(d * math.cos(f) - go * math.sin(f)) * top
    ends = np.linspace(0.03, 0.62, 14)
    for a, b in zip(ends[:-1], ends[1:]):
        p, q = at(a), at(b)
        m, u = (p + q) / 2, W.unit(p + q)
        L = np.linalg.norm(q - p)
        w.part = "flume"
        w.plate(m, u, q - p, (56, 7, L * 0.95), trim)
        for s in (-1, 1):
            w.plate(m + x * s * 33 + u * 14, x, q - p, (34, 7, L * 0.95), trim)
        w.part = "water"
        w.plate(m + u * 11, u, q - p, (46, 9, L * 0.9), water)
    w.part = "trestle"
    for f in (0.30, 0.56):
        u = W.unit(at(f))
        for s in (-1, 1):
            w.rod([u * 462 + x * s * 74, u * (top - 14) + x * s * 26], 12, 12, 54, W.BLUE, normal=lambda _c: x)
        for r in (560, 700, 840):
            w.plate(u * r, np.cross(u, x), x, (11, 9, 2 * (74 - 48 * (r - 462) / (top - 476)) - 18), trim)
        w.sow(u * 460, u, W.CLIMB)


def race(w):
    """The stream on the ground from wheel to wheel, with a bank each side, and the meadow it cuts through."""
    lines = []
    for k in range(6):
        d, go, x = site(k)
        e = SITES[NEXT[k]]
        turn = math.acos(np.clip(d @ e, -1, 1))
        pts = [W.unit(d * math.cos(f) + go * math.sin(f) + x * 0.13 * math.sin(math.tau * f / turn)) for f in np.linspace(0.02, turn - 0.02, 34)]
        lines += pts
        w.part = "stream"
        for s in (-1, 0, 1):
            side = []
            for i, p in enumerate(pts):
                q = pts[min(i + 1, 33)] - pts[max(i - 1, 0)]
                side.append(p * 455 + W.unit(np.cross(p, q)) * 21 * s)
            w.rod(np.array(side), 19, 7, 44, W.TEAMS[(k + 2) % 3] if s else W.BLUE, normal=lambda c: c)
        for i in (9, 17, 25):
            q = W.unit(np.cross(pts[i], pts[i + 1] - pts[i]))
            w.sow(pts[i] * 460 + q * 56, pts[i], W.WATER)
    L = np.array(lines)
    w.part = "meadow"
    H = W.frame([0.1, 0.9, 0.42], [1, 0, 0])
    rows = 27
    for j in range(rows):
        b = math.pi * (j + 0.5) / rows
        m = max(4, round(math.tau * 450 * math.sin(b) / 58))
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            c = H @ np.array([math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b)])
            near = math.acos(np.clip((L @ c).max(), -1, 1))
            if near < 0.115:
                continue
            w.plate(c * 450, c, np.cross(H[:, 2], c), (42, 5, math.tau * 450 * math.sin(b) / m * 0.92), W.TEAMS[0] if near < 0.21 else W.BLUE)


def build(w):
    for k in range(6):
        wheel(w, k)
        flume(w, k)
    race(w)
    land.first(w, "rim", "bucket", "spoke", "flume")


def by(k, a, g, z, ta, tg, tz, fov=86):
    d, go, x = site(k)
    return {"pos": (d * z + x * a + go * g).tolist(), "target": (d * tz + x * ta + go * tg).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "wheel": by(0, 470, 190, 800, 0, 0, 740, 84),
    "over": by(1, 40, -330, 1080, 0, 60, 860, 90),
    "through": by(2, 0, 20, 640, 0, -30, 900, 104),
    "race": by(4, 90, 360, 560, 0, 0, 700, 90),
}
PARTS = {"nucleus": "Meander", "membrane": "Bigcoaster", "cytoplasm": ("Boat", "streams"), "sky": "Highwheelers"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.7},
    {"species": "Willow", "element": "Mass", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Calla", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Time", 5), ("Swallow", "Space", 5), ("Spoonbill", "Space", 3), ("Hippo", "Mass", 2), ("Firefly", "Charge", 5), ("Hare", "Mass", 4))]
HIVES = []
