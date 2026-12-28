"""Half a coconut that has come a long way by sea, with the core where the milk was, and a tree starting.

It did not ask to go anywhere. It fell off, and it floated, and here it is.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "coconut"
SEED = 2411
NAME = "Came In on the Tide"
DESCRIPTION = "It fell off a tree on a beach, and rolled, and the sea picked it up. That was in the spring. It has been past two ships and a whale and it did not see any of them, being a coconut. Then one night it bumped on something, and stopped, and in the morning it put out a root to see. There were trees here already, but not one of them had been to sea. Fly in over the hairy edge, down the white, round the core, and up the green shoot where it comes out through one of the eyes."
ORIGIN = {
    "maker": "the sea, which was not going out of its way",
    "today": "a flora in a cell grows from where it is planted",
    "needs": "a flora whose seed drifts until it touches something, and plants itself there with its own food and water",
}
U = W.unit(np.array([0.05, 0.99, -0.03]))
G = W.unit(np.array([0.71, -0.02, 0.7]) - U * (np.array([0.71, -0.02, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 930.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)


O = W.unit(G * 0.74 + U * 0.60 - S * 0.10)
A_ = W.unit(np.cross(U, O))
B_ = np.cross(O, A_)


def edge(a):
    """How far down from the mouth the break runs, in radians, at each way round it."""
    return 1.20 + 0.10 * math.sin(3 * a + 0.6) + 0.07 * math.sin(7 * a) + 0.05 * math.sin(16 * a + 1.0)


def build(w):
    leaf_, meat, husk = W.TEAMS
    def bowl(R, na, nt, dom, thick, extra=0.0, wob=0.0, name="husk"):
        w.part = name
        def f(a, t):
            b = edge(a) + extra + (math.pi - 0.03 - edge(a) - extra) * t
            r = R * (1 + wob * math.sin(23 * a + 4 * t) * math.sin(math.pi * min(1, t * 1.2))) * (1 + 0.10 * max(0, -math.cos(b)) ** 3)
            return (O * math.cos(b) + (A_ * math.cos(a) + B_ * math.sin(a)) * math.sin(b)) * r
        T.sheet(w, f, [math.tau * i / na for i in range(na + 1)], np.linspace(0, 1, nt), dom, thick=thick)
        return f
    f0 = bowl(790, 60, 17, husk, 13, wob=0.012)
    bowl(690, 52, 15, husk, 12, extra=-0.01, name="shell")
    f2 = bowl(596, 48, 14, meat, 14, extra=0.0, name="white")
    w.part = "break"                                            # the thick white edge of it, and the hairs between
    for i in range(72):
        a = math.tau * i / 72
        d = O * math.cos(edge(a)) + (A_ * math.cos(a) + B_ * math.sin(a)) * math.sin(edge(a))
        up = W.unit(O - d * (O @ d))
        w.plate(d * 640 + up * 34, up, W.unit(np.cross(up, d)), (62, 26, math.tau * 640 * math.sin(edge(a)) / 72 * 0.86), meat)
        k = 60 + 70 * ((i * 0.618) % 1)
        s = W.unit(np.cross(up, d))
        w.rod([d * 745 + up * 30, d * (752 + 10 * (i % 3)) + up * (30 + k * 0.5) + s * 14 * math.sin(3 * i), d * (770 + 18 * (i % 4)) + up * (30 + k) + s * 34 * math.sin(3 * i)], 15, 13, 40, husk)
    w.part = "hair"                                             # long strings of it, down the outside
    for i in range(30):
        a = math.tau * i / 30 + 0.05
        pts = [f0(a + 0.10 * math.sin(4 * t + i), t) * (1 + 0.042 + 0.03 * t) for t in np.linspace(0.03, 0.80 + 0.12 * math.sin(5 * i), 22)]
        w.rod(list(W.resample(pts, 44)), 17, 14, 42, husk)
    w.part = "shoot"                                            # up through the top of the husk at the back
    root = W.unit(U * 0.62 - G * 0.62 - S * 0.30)
    base, top = root * 850, P(-60, 900, -330)
    line = list(W.resample([base, base + root * 70 + U * 30, (base + top) / 2 + U * 40, top], 36))
    T.stem(w, line, lambda t: 58 - 20 * t, 9, 36, leaf_, thick=12)
    for q, (s, u, g, L, wide) in enumerate(((0.95, 0.10, 0.25, 700, 165), (-0.95, 0.05, 0.15, 660, 160), (0.55, 0.10, -0.80, 460, 140), (-0.45, 0.10, -0.90, 430, 130))):
        d = W.unit(P(s, u, g))
        sd = W.unit(np.cross(U, d))
        def paddle(v, t, d=d, sd=sd, L=L, wide=wide):
            c = top + d * L * t + U * (170 * math.sin(math.pi * 0.62 * t) - 250 * t ** 2.4)
            c = c if np.linalg.norm(c) < 1085 else c * 1085 / np.linalg.norm(c)
            wd = wide * math.sin(math.pi * (0.05 + 0.90 * t)) ** 0.7
            return c + sd * wd * v + U * (22 * abs(v) + 13 * math.cos(3 * math.pi * v)) * (1 - 0.5 * t)
        T.sheet(w, paddle, np.linspace(-1, 1, 9), np.linspace(0, 1, 15), leaf_, thick=11,
                skip=lambda i, j, f=paddle: not 440 < np.linalg.norm(f(-0.875 + 0.25 * i, (j + 0.5) / 14)) < 1118 or not clear(f(0, (j + 0.5) / 14), 230))
    w.part = "roots"                                            # to see
    for q in range(9):
        a = 2.39996 * q
        b = P(-0.1 + 0.55 * math.cos(a), -0.80, -0.25 + 0.55 * math.sin(a))
        p0 = W.unit(b) * 850
        s1, g1 = p0 @ S + 190 * math.cos(a), p0 @ G + 190 * math.sin(a)
        p1 = P(s1, land(s1, g1) + 10, g1)
        pts = [p for p in W.resample([p0, (p0 + p1) / 2 + P(math.cos(a), 0.2, math.sin(a)) * 50, p1], 36) if 440 < np.linalg.norm(p) < 1112]
        w.rod(pts, 26, 22, 34, meat)
    w.part = "faces"                                            # three eyes each; it always looks a little surprised
    for q, (s, g, r, look) in enumerate(((430, 560, 132, (0.1, 0.45, 0.9)), (-560, 420, 112, (0.5, 0.5, 0.7)), (-300, 720, 96, (-0.2, 0.6, 0.8)), (700, 180, 104, (-0.3, 0.6, 0.7)))):
        c = P(s, land(s, g) + r * 0.86, g)
        d = W.unit(P(*look))
        x = W.unit(np.cross(U, d))
        y = np.cross(d, x)
        eyes = [W.unit(d + x * 0.36 + y * 0.22), W.unit(d - x * 0.36 + y * 0.22), W.unit(d - y * 0.34)]
        g_ = lambda b, t: c + (d * math.cos(math.pi * (0.03 + 0.94 * t)) + (x * math.cos(b) + y * math.sin(b)) * math.sin(math.pi * (0.03 + 0.94 * t))) * r * (1 + 0.10 * math.cos(math.pi * t) ** 2)
        near = lambda b, t: max(W.unit(g_(b, t) - c) @ e for e in eyes) > 0.968
        T.sheet(w, g_, [math.tau * i / 20 for i in range(21)], np.linspace(0, 1, 14), husk, thick=11, skip=lambda i, j: near(math.tau * (i + 0.5) / 20, (j + 0.5) / 13))
        for e in eyes:
            w.plate(c + e * r * 0.97, e, x, (r * 0.34, 12, r * 0.34), meat)
        for m in range(9):
            a = 0.7 * m
            w.rod([c - d * r * 1.02 + (x * math.cos(a) + y * math.sin(a)) * r * 0.3, c - d * r * 1.5 + (x * math.cos(a) + y * math.sin(a)) * r * 0.55], 12, 11, 30, husk)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 920 or foot @ G > 250):
            tree(w, foot, 980, 48, meat, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 920 or p @ G > 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-150, 560, 960).tolist(), "target": P(0, 30, 0).tolist(), "fov": 122},
    "above": {"pos": P(560, 860, 480).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "side": {"pos": P(1030, 80, 480).tolist(), "target": P(0, 60, -60).tolist(), "fov": 120},
    "faces": {"pos": P(120, -190, 1110).tolist(), "target": P(60, -120, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Palms", "membrane": "Ammonites", "cytoplasm": ("Tropical", "layers"), "sky": "Mermaids"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Gecko", "Time"))]
HIVES = []
