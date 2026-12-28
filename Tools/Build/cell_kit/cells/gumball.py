"""A gumball machine in a wood, with the core in the globe among the last of the gumballs.

It takes one penny. It has never said what it would give you for two.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "gumball"
SEED = 2153
NAME = "One Each"
DESCRIPTION = "It stood outside a shop, and the shop went, and the street went after it. There is still some left. Put in a penny and turn the handle, and something comes down the little slide, and it is never the colour you were hoping for. Fly in between the bands of the globe, round the core, which is the big one that everybody wants, and out down the slide. The squirrels have a penny between them. They have been taking it in turns."
ORIGIN = {
    "maker": "a man with a warehouse full of sugar",
    "today": "a cell gives every pilot the same",
    "needs": "a dead flora full of loose rounds in three teams, that lets one out for a pilot who turns it, and does not say which",
}
U = W.unit(np.array([-0.03, 0.99, 0.05]))
G = W.unit(np.array([0.7, -0.05, 0.71]) - U * (np.array([0.7, -0.05, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 900.0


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



def build(w):
    leaf_, blue, red = W.TEAMS
    R = 640.0
    dirn = lambda a, b: S * math.sin(a) * math.cos(b) + G * math.cos(a) * math.cos(b) + U * math.sin(b)
    w.part = "globe"                                            # glass, so only the bands that hold it can be seen
    for k in range(10):
        a = math.tau * (k + 0.5) / 10
        w.rod(W.resample([dirn(a, b) * R for b in np.linspace(-0.62, 1.12, 24)], 42), 26, 14, 40, leaf_)
    for b in (0.0, 0.62):
        w.ring(U * R * math.sin(b), U, R * math.cos(b) + 14, 22, 13, int(R * math.cos(b) / 6.6), leaf_)
    w.part = "gumballs"
    k, laid = 0, []
    while len(laid) < 74 and k < 4000:                          # heaped at the bottom, as many as have not been had
        k += 1
        a, b = 2.39996 * k, -0.78 + 1.05 * ((k * 0.7548777) % 1) ** 1.7
        r = 52.0
        c = dirn(a, b) * (528 + 26 * math.sin(7 * k))
        if any(np.linalg.norm(c - q) < 118 for q in laid):
            continue
        laid.append(c)
        T.turned(w, c - U * r, U, lambda t: (r * math.sin(math.pi * (0.07 + 0.86 * t)), r * (1 - math.cos(math.pi * (0.07 + 0.86 * t)))), 10, 6, (red, blue, leaf_, red, blue)[len(laid) % 5], thick=10)
    A = [math.tau * i / 60 for i in range(61)]
    w.part = "lid"
    prof = lambda t: (np.interp(t, [0, 0.12, 0.5, 0.85, 1], [420, 410, 330, 170, 60]), np.interp(t, [0, 0.12, 0.5, 0.85, 1], [560, 610, 690, 740, 756]))
    T.sheet(w, lambda a, t: (S * math.sin(a) + G * math.cos(a)) * prof(t)[0] + U * prof(t)[1], A, np.linspace(0, 1, 11), red, thick=12)
    w.ring(U * 566, U, 436, 34, 34, 60, blue)
    T.turned(w, U * 752, U, lambda t: (74 * math.sin(math.pi * (0.10 + 0.82 * t)), 130 * t), 14, 6, blue, thick=12)
    w.part = "body"                                             # red, and square at the shoulders
    pr = lambda t: (np.interp(t, [0, 0.10, 0.24, 0.80, 0.9, 1], [540, 590, 520, 520, 610, 620]), np.interp(t, [0, 0.10, 0.24, 0.80, 0.9, 1], [-420, -450, -510, -770, -800, -838]))
    front = lambda i: min(i, 60 - i) < 4
    T.sheet(w, lambda a, t: (S * math.sin(a) + G * math.cos(a)) * pr(t)[0] + U * pr(t)[1], A, np.linspace(0, 1, 13), red, skip=lambda i, j: front(i) and 7 <= j <= 10, thick=12)
    w.ring(U * -448, U, 612, 30, 28, 74, blue)
    w.ring(U * -806, U, 634, 26, 24, 76, blue)
    w.part = "coin"                                             # where the penny goes, and what you turn
    c = P(0, -590, 556)
    for r, m, dom in ((30, 6, blue), (66, 13, leaf_), (100, 19, blue)):
        for h in range(m):
            a = math.tau * h / m
            d = S * math.cos(a) + U * math.sin(a)
            w.plate(c + d * r, G, np.cross(G, d), (31, 15, math.tau * r / m * 0.92), dom)
    d = W.unit(P(1, 0.8, 0))
    w.rod([c + G * 40 + d * v for v in np.linspace(-84, 84, 5)], 42, 26, 40, blue)
    w.part = "slide"                                            # it comes out here
    for i in range(5):
        for j in range(3):
            w.plate(P(48 * (i - 2), -742 - 14 * j, 540 + 46 * j), W.unit(P(0, 1, 0.3)), S, (45, 12, 45), blue)
    for z in (-1, 1):
        w.rod([P(z * 128, -716 - 14 * j, 540 + 46 * j) for j in range(3)], 52, 13, 45, blue)
    c = P(150, land(150, 860) + 52, 760)
    for s, g, dom in ((30, 742, red), (-210, 800, leaf_), (260, 800, blue)):
        c = P(s, land(s, g) + 60, g)
        if np.linalg.norm(c) < 1110:
            T.turned(w, c - U * 50, U, lambda t: (52 * math.sin(math.pi * (0.07 + 0.86 * t)), 52 * (1 - math.cos(math.pi * (0.07 + 0.86 * t)))), 11, 6, dom, thick=11)
    w.part = "penny"                                            # they have put it down for a moment
    c = P(-430, land(-430, 660) + 30, 660)
    o = W.unit(P(0.2, 0.9, 0.35))
    x = W.unit(np.cross(o, S))
    y = np.cross(o, x)
    for r, m in ((22, 5), (54, 10), (84, 16)):
        for h in range(m):
            a = math.tau * h / m
            d = x * math.cos(a) + y * math.sin(a)
            w.plate(c + d * r, o, np.cross(o, d), (28, 14, math.tau * r / m * 0.92), leaf_ if r == 54 else blue)
    w.part = "squirrels"
    for k in range(3):
        s, g = -590 - 40 * k, 560 - 190 * k
        c = P(s, land(s, g) + 10, g)
        d = W.unit(P(1, 0, 0.25 + 0.3 * k))
        T.turned(w, c, W.unit(U + d * 0.12), lambda t: (54 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.8, 140 * t), 11, 6, blue, thick=11)
        T.turned(w, c + U * 150 + d * 6, W.unit(d + U * 0.15), lambda t: (38 * math.cos(1.35 * t ** 1.5), 78 * t), 10, 4, blue, thick=11)
        for z in (-1, 1):
            w.plate(c + U * 202 + np.cross(U, d) * z * 22, d, U, (17, 11, 34), blue)
        w.rod([c - d * (52 + 46 * math.sin(v)) + U * (10 + 74 * v) for v in np.linspace(0, 2.7, 7)], 60, 26, 36, leaf_, taper=lambda t: 0.6 + 0.7 * math.sin(math.pi * t))
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 780 or foot @ G > 330):
            tree(w, foot, 980, 48, blue, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 780 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, 60, 1120).tolist(), "target": P(0, -60, 0).tolist(), "fov": 120},
    "squirrels": {"pos": P(-960, -200, 560).tolist(), "target": P(0, -80, 0).tolist(), "fov": 116},
    "lid": {"pos": P(560, 900, 380).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "slide": {"pos": P(470, -420, 960).tolist(), "target": P(0, -200, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Hecandoverbs", "membrane": "Robot", "cytoplasm": ("Spore", "layers"), "sky": "Edge"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Ant", "Time"), ("Butterfly", "Space"), ("Dragonfly", "Mass"))]
HIVES = []
