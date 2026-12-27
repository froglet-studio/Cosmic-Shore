"""A star anise as wide as a clearing, eight boats round the core and a seed in each.

It fell off a small evergreen, and the whole wood has smelled of it ever since.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "staranise"
SEED = 2273
NAME = "Smells Like December"
DESCRIPTION = "Eight little boats have tied up together, bow outward, and every one of them has carried a single seed and polished it. There should be eight. One went off with a squirrel, who did not like it. Fly in along a boat, over the seed, round the core, and out along whichever boat you please, because they all go somewhere. You will smell of it for the rest of the day, and people will ask you if you have been baking."
ORIGIN = {
    "maker": "a warm hill, and a very patient drying rack",
    "today": "a fruit in a cell is one closed thing",
    "needs": "a flora whose fruit is a wheel of pods, and which opens them one after another",
}
U = W.unit(np.array([0.05, 0.99, -0.05]))
G = W.unit(np.array([0.71, 0.0, 0.7]) - U * (np.array([0.71, 0.0, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 940.0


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



def star(w, c, up, x, k, r0, r1, wood_, lip, seed, gone=(), nt=22, nu=10, pods=8, shake=0.0):
    """A ring of split pods about c. up is the side they open to; k the size of a pod's section."""
    y = np.cross(up, x)
    part = w.part
    for q in range(pods):
        a = math.tau * q / pods + shake * math.sin(5 * q)
        d = x * math.cos(a) + y * math.sin(a)
        side = np.cross(up, d)
        L = (r1 - r0) * (1 + 0.10 * math.sin(3 * q + 1))
        lift = 0.20 * math.sin(2 * q)
        fat = lambda t: np.interp(t, [0, 0.12, 0.40, 0.70, 0.90, 1], [0.55, 0.85, 1.0, 0.72, 0.30, 0.06])
        deep = lambda t: np.interp(t, [0, 0.12, 0.40, 0.70, 0.90, 1], [0.80, 1.10, 1.25, 0.95, 0.55, 0.30])
        top = lambda t: k * (0.10 + 0.55 * t ** 3 + lift * t)
        gape = 0.92
        def hull(v, t):                                         # v from lip to lip, round the keel
            b = v * 2.45
            return c + d * (r0 + L * t) + side * k * fat(t) * (math.sin(b) if abs(b) < 1.57 else math.copysign(1 - (1 - gape) * (abs(b) - 1.57) / 0.88 * 2, b)) + up * (top(t) - k * deep(t) * (0.55 + 0.60 * math.cos(b)))
        w.part = part + " pods"
        T.sheet(w, hull, np.linspace(-1, 1, nu * 2 + 1), np.linspace(0, 1, nt), wood_, thick=9)
        w.part = part + " lips"
        for m in (-1, 1):
            pts = [hull(m, t) + up * 13 for t in np.linspace(0.02, 0.97, nt)]
            w.rod(list(W.resample(pts, max(24, 40 * (k / 150)))), max(15, 26 * k / 150), max(14, 24 * k / 150), max(23, 39 * k / 150), lip)
        if q in gone:
            continue
        w.part = part + " seeds"                                # polished
        T.turned(w, c + d * (r0 + L * 0.18) + up * (top(0.4) - k * 0.42), d,
                 lambda t: (k * 0.56 * math.sin(math.pi * (0.07 + 0.86 * t)) ** 0.75, L * 0.44 * t), max(8, nu * 2 - 4), max(5, nt // 2), seed, thick=20 if k > 100 else 12)
    w.part = part


def build(w):
    leaf_, seed, wood_ = W.TEAMS
    up = W.unit(U * 0.80 + G * 0.60)                            # propped on a root, face to the path
    x = W.unit(np.cross(up, G) + 0.12 * up)
    x = W.unit(x - up * (x @ up))
    w.part = "star"
    star(w, up * -40, up, x, 158, 455, 1085, wood_, wood_, seed, gone=(5,), nt=22, nu=8)
    w.part = "small"                                            # and all the others, down the slope
    for q, (s, g, r) in enumerate(((-560, 560, 150), (520, 640, 130), (-800, -60, 140), (690, -560, 170), (-420, -760, 150))):
        c = P(s, land(s, g) + 74, g)
        if not 700 < np.linalg.norm(c) < 1010:
            continue
        u2 = W.unit(P(0.3 * math.sin(3 * q), 1, 0.3 * math.cos(2 * q)))
        x2 = W.unit(np.cross(u2, G))
        star(w, c, u2, x2, 32, r * 0.16, r, wood_, wood_, seed, gone=(q,), nt=7, nu=3)
    w.part = "twigs"                                            # the ones still on the tree
    for q, (s, u, g) in enumerate(((-560, 700, -360), (430, 800, -400), (0, 860, -560))):
        c = P(s, u, g)
        z = W.unit(-c + 500 * G)
        star(w, c, z, W.unit(np.cross(z, U)), 34, 26, 170, wood_, wood_, seed, nt=7, nu=3)
        e = c * 1090 / np.linalg.norm(c)
        w.rod([c - z * 60, (c + e) / 2 - z * 60, e], 22, 20, 34, leaf_)
        for m in range(5):
            b = 1.2566 * m + q
            d = W.unit((S * math.cos(b) + U * math.sin(b)) - 0.3 * z)
            p = c - z * 70 + d * 60
            if np.linalg.norm(p + d * 230) < 1120:
                T.leaf(w, p, d, z, 230, 84, leaf_, fold=0.2, thick=11)
    w.part = "leaves"
    for q in range(18):
        a = 2.39996 * q + 0.9
        r = 480 + 420 * ((q * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 34, g)
        if not 640 < np.linalg.norm(c) < 1040 or not clear(c, 300):
            continue
        T.leaf(w, c, W.unit(P(math.cos(3 * q), 0.12, math.sin(3 * q))), U, 210, 92, leaf_, fold=0.2, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 880 or foot @ G > 320):
            tree(w, foot, 980, 48, seed, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 880 or p @ G > 320):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(150, 620, 940).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "low": {"pos": P(-640, 400, 830).tolist(), "target": P(0, -20, 0).tolist(), "fov": 118},
    "above": {"pos": P(330, 1020, 260).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "side": {"pos": P(960, 420, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Brambles", "cytoplasm": ("Slicing", "layers"), "sky": "Dandelions"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Space"), ("Gecko", "Time"), ("Hornet", "Charge"))]
HIVES = []
