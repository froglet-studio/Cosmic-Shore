"""One okra pod standing on end, a five-pointed tower with one side sliced away and its seeds in columns, and the core inside it.

The slices are stars. Nobody ever mentions that the slices are stars.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "okra"
SEED = 2843
NAME = "Ladies First"
DESCRIPTION = "They call it ladies' fingers. No lady has ever been found to be missing any. It has five sides, and it is a little bit furry, and people will tell you, without being asked, that it is slimy. It knows. It has heard them. It would like it pointed out that if you cut it straight across, anywhere at all, you get a perfect star with a window in every arm, and then another one, and then another one, right to the end. Name one thing you do that comes out as stars. Fly up the avenue through the middle of every slice, in where the side is cut, round the core between the hanging seeds, and out at the top."
ORIGIN = {
    "maker": "a hot garden, and a cook who kept looking at the board",
    "today": "a flora grows in one piece from its root",
    "needs": "a flora that can be cut across at any height and leaves a whole, living ring each time",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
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


def star(a, deep=0.30):                                          # how far out the wall is, 1 at a point, less in between
    d = abs((a / math.tau * 5 + 0.5) % 1 - 0.5) * 2
    return 1 - deep * math.sin(math.pi / 2 * d) ** 0.8


def wheel(w, c, ax, R, k, skin, pale, seed, deep=90):
    """One slice: a star rim, five walls that meet at a small hub, and a seed in every window."""
    x = T.round_about(ax, k)
    y = np.cross(ax, x)
    part = w.part
    w.part = part + " rims"
    def rim(a, v):
        return c + (x * math.cos(a) + y * math.sin(a)) * R * star(a) + ax * deep * v
    T.sheet(w, rim, [math.tau * i / 30 for i in range(31)], (-0.5, 0.0, 0.5), skin, thick=13)
    w.part = part + " walls"
    for q in range(5):
        a = math.tau * (q + 0.5) / 5
        o = x * math.cos(a) + y * math.sin(a)
        w.rod([c + o * (R * 0.18 + 6), c + o * (R * 0.66 - 14)], deep * 0.8, 11, R * 0.24, pale, normal=np.cross(o, ax))
        a = math.tau * q / 5
        o = x * math.cos(a) + y * math.sin(a)
        T.turned(w, c + o * R * 0.60 - ax * 20, ax, lambda t: (R * 0.12 * math.sin(math.pi * (0.14 + 0.72 * t)), 40 * t), 6, 2, seed, thick=10)
    w.part = part


def build(w):
    leaf_, pale, skin = W.TEAMS
    up = W.unit(U * 0.985 + S * 0.12 - G * 0.12)
    x = W.unit(G - up * (G @ up)); y = np.cross(x, up)
    ph = math.pi / 5                                            # a flat side to the front, and that is the one that is gone
    ok = lambda p: 440 < np.linalg.norm(p) < 1108
    out = lambda a: x * math.cos(a) + y * math.sin(a)
    hh = lambda t: -640 + 1690 * t
    rr = lambda t: 770 * min(1.0, 0.74 + 1.3 * t) * (1 if t < 0.42 else 1 - 0.93 * ((t - 0.42) / 0.58) ** 1.7)
    f = lambda a, t: up * hh(t) + out(a + ph) * rr(t) * star(a) + S * 70 * max(0, t - 0.6) ** 2 * 6
    na, nt = 50, 31
    gone = lambda a: abs((a + math.pi / 5 + math.pi) % math.tau - math.pi) < math.pi / 5 - 0.02
    A = [math.tau * i / na for i in range(na + 1)]
    V = np.linspace(0, 1, nt)
    w.part = "great wall"
    T.sheet(w, f, A, V, lambda i, j: pale if i % 10 in (0, 9) else skin, thick=12,
            skip=lambda i, j: gone((A[i] + A[i + 1]) / 2) and V[j] < 0.80 or not ok(f((A[i] + A[i + 1]) / 2, (V[j] + V[j + 1]) / 2)) or not clear(f(A[i], V[j]), 160))
    w.part = "great cut"                                        # the pale edge, where the knife went
    for a in (0.0, -math.tau / 5):
        line = [f(a, t) * 1.0 + out(a + ph) * 26 for t in np.linspace(0.02, 0.80, 40)]
        line = [p for p in W.resample(line, 38) if ok(p) and clear(p, 160)]
        w.rod(line, 40, 22, 37, pale)
    w.part = "great seeds"                                      # in columns, one to every point of the star
    for q in range(5):
        a = math.tau * q / 5
        for t in np.linspace(0.05, 0.66, 11):
            c = up * hh(t) + out(a + ph) * (rr(t) - 118)
            if not 505 < np.linalg.norm(c) < 1040 or rr(t) < 420 or not clear(c, 230):
                continue
            T.turned(w, c - up * 36, up, lambda v: (38 * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.8, 72 * v), 7, 4, pale, thick=11)
    w.part = "cap"                                              # the hat, and the stalk it hung by
    T.turned(w, up * -700, up, lambda v: (330 + 250 * v ** 0.7, 70 * v), 25, 3, leaf_, thick=13)
    w.part = "slices"                                           # an avenue of them, straight to the door
    for q, (s, u, g, R) in enumerate(((-560, -190, 640, 175), (560, -210, 640, 175), (-820, 60, 300, 190), (830, 40, 290, 190), (-520, 520, 560, 150), (540, 500, 560, 150),
                                      (-880, 330, -250, 170), (890, 320, -250, 170))):
        c = P(s, u, g)
        if np.linalg.norm(c) + R * 0.5 > 1080 or not clear(c, 430):
            continue
        wheel(w, c, W.unit(-c * 0.5 + G * 420 * (1 if q < 6 else -1)), R, q, skin, pale, pale)
    w.part = "others"                                           # still on the bush
    for q in range(9):
        a = 2.4 * q + 0.5
        s, g = 800 * math.cos(a), 800 * math.sin(a)
        b = P(s, land(s, g), g)
        h = 300 + 60 * math.sin(3 * q)
        if g > 420 or not clear(b + U * h, 300):
            continue
        T.stem(w, [b + U * h * t for t in np.linspace(0, 1, 6)], lambda t: 15, 5, 40, leaf_, thick=11)
        for m in range(3):
            z = W.unit(T.round_about(U, 2.1 * m + q) + 1.1 * U)
            p = b + U * h * (0.5 + 0.24 * m) + z * 22
            if np.linalg.norm(p + z * 170) < 1100 and np.linalg.norm(p) > 470:
                T.turned(w, p, z, lambda v: (30 * (1 - 0.9 * v ** 2), 165 * v), 10, 5, skin, thick=11, flute=lambda a: star(a, 0.24))
            T.leaf(w, b + U * h * (0.42 + 0.24 * m) - z * 10, W.unit(U * 0.4 - T.round_about(U, 2.1 * m + q)), U, 150, 92, leaf_, fold=0.2, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, pale, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 960 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-90, 200, 1110).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(1040, 300, 440).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 940, 480).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(420, -340, 990).tolist(), "target": P(0, 110, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Allotment", "membrane": "Mindbelow", "cytoplasm": ("Shelling", "layers"), "sky": "Bothsides"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Time"), ("Beetle", "Charge"), ("Butterfly", "Mass"), ("Wisp", "Space"), ("Beetle", "Space"), ("Ant", "Mass"))]
HIVES = []
