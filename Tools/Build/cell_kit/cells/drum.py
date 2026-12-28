"""A soldier's drum, put down at the edge of a beech wood by a boy who had had enough.

One skin has burst. It was the last thing anybody hit, and it was hit very hard.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "drum"
SEED = 1597
NAME = "The Drummer Went Home"
DESCRIPTION = "A boy carried it as far as this wood, put it down, and went home to his mother. The core has moved in and you can hear it from here. Go in where the skin has burst, round the core inside the painted shell, and out at the far end, where there is no skin left at all. Then run the zigzag of the cords from hoop to hoop, all the way round."
ORIGIN = {
    "maker": "a cooper, a calf, and a painter of coats of arms",
    "today": "a cell has a beat, and it cannot be heard from outside",
    "needs": "a dead flora stretched tight over nothing, that passes on every knock it is given",
}
U = W.unit(np.array([0.06, 0.99, -0.05]))
G = W.unit(np.array([0.55, 0.0, 0.83]) - U * (np.array([0.55, 0.0, 0.83]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 700.0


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
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), turf)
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
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=12)


A = W.unit(S * 0.62 + U * 0.42 + G * 0.66)                      # out through the burst skin
E = W.unit(np.cross(A, U))
B = np.cross(E, A)
R, HALF = 618.0, 480.0


def shell(a, h, r=0.0):
    return A * h + (E * math.cos(a) + B * math.sin(a)) * (R + r)


def build(w):
    green, red, brass = W.TEAMS
    out = lambda a: E * math.cos(a) + B * math.sin(a)
    n, m = 52, 13
    w.part = "shell"                                            # painted in lozenges, with a star on the side that shows
    def paint(i, j):
        return brass if (i + j) % 13 == 0 or (i - j) % 13 == 0 else red
    T.sheet(w, lambda h, a: shell(a, h), np.linspace(-HALF + 34, HALF - 34, m + 1), np.linspace(0, math.tau, n + 1), lambda i, j: paint(j, i), thick=17,
            skip=lambda i, j: 4 <= i <= 7 and j in (38, 39, 40, 41))
    w.part = "hoops"
    for z in (-1, 1):
        for q, (r, h, wd) in enumerate(((44, 0, 44), (74, -30 * z, 13), (74, 30 * z, 13))):
            for k in range(60):
                a = math.tau * (k + 0.5) / 60
                w.plate(shell(a, z * HALF + h, r), out(a), np.cross(A, out(a)), (wd * 1.8, 22, math.tau * (R + r) / 60 * 0.93), brass if q == 0 else green)
    w.part = "cords"                                            # from hoop to hoop and back, with a leather ear on each pair
    N = 14
    for k in range(N):
        for z in (0, 1):
            a0, a1 = math.tau * (k + 0.5 * z) / N, math.tau * (k + 0.5 * (1 - z)) / N if not z else math.tau * (k + 1) / N
            p, q = (shell(a0, -HALF if not z else HALF, 88), shell(a1, HALF if not z else -HALF, 88))
            path = [shell(a0 + (a1 - a0) * t, (HALF - 40) * (2 * t - 1) * (1 if not z else -1), 62) for t in np.linspace(0, 1, 12)]
            w.rod(path, 17, 17, 70, green, normal=lambda x: W.unit(x - A * (x @ A)))
        a = math.tau * (k + 0.5) / N
        w.plate(shell(a, HALF * 0.52, 88), out(a), A, (54, 17, 62), brass)
    # the burst skin, and the flaps of it
    w.part = "skin"
    for j in range(6):
        r = 590 - 52 * j
        k_ = int(math.tau * r / 66)
        for i in range(k_):
            a = math.tau * (i + 0.5 * (j % 2)) / k_
            edge = 425 + 60 * math.sin(3 * a + 1) + 44 * math.sin(7 * a)
            if r > edge:
                w.plate(A * (HALF + 40) + out(a) * r, A, np.cross(A, out(a)), (48, 14, 60), brass)
    for k in range(13):
        a = math.tau * (k + 0.3 * math.sin(5 * k)) / 13
        r = 425 + 60 * math.sin(3 * a + 1) + 44 * math.sin(7 * a)
        curl = 1 if k % 3 else -1
        T.sheet(w, lambda t, q: A * (HALF + 40 + curl * 130 * math.sin(1.3 * t) * (0.8 if curl < 0 else 1)) + out(a) * (r + 24 - (70 if curl > 0 else 20) * t + 30 * t * t) + np.cross(A, out(a)) * q * 72 * (1 - 0.75 * t),
                np.linspace(0, 1, 5), np.linspace(-1, 1, 3), brass, thick=13)
    w.part = "scraps"                                           # and what is left at the far end
    for i in range(66):
        a = math.tau * i / 66
        for j in range(3):
            if j < 1 + 1.6 * abs(math.sin(2.3 * a) * math.sin(5 * a + 1)):
                w.plate(-A * (HALF + 40) + out(a) * (586 - 52 * j), A, np.cross(A, out(a)), (48, 14, 50), brass)
    # the badge: a star with a leaf in it
    w.part = "badge"
    a = -1.25
    c, o = shell(a, 0, 22), out(a)
    for k in range(8):
        h = T.round_about(o, math.tau * k / 8)
        w.plate(c + h * 92, o, h, (54 if k % 2 else 40, 16, 150 if k % 2 == 0 else 100), brass)
    # the strap, and two sticks
    w.part = "strap"
    path = [shell(0.35 + 1.9 * t, -HALF + 2 * HALF * t, 96 + 250 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 24)]
    w.rod([p for p in path if np.linalg.norm(p) < 1130], 42, 13, 54, green, normal=lambda x: W.unit(x))
    w.part = "sticks"
    for p, q in ((P(-330, -600, 800), P(-900, -20, 560)), (P(130, -650, 850), P(-560, -640, 760))):
        d = W.unit(q - p)
        L = np.linalg.norm(q - p)
        T.stem(w, [p + d * t for t in np.linspace(0, L, 8)], lambda t: 38 - 16 * t, 8, 60, brass, thick=13)
        T.turned(w, q + d * 40, d, lambda t: (44 * math.sin(math.pi * (0.07 + 0.86 * t)), 96 * (t - 0.5)), 9, 5, red, thick=13)
        T.turned(w, p, -d, lambda t: (46 * (1 - t) + 4, 10), 8, 1, red, thick=13)
    # the edge of the wood
    w.part = "ground"
    floor(w, green, 560, 0.7)
    w.part = "beeches"
    for k, (a, r, H) in enumerate(((3.5, 940, 1040), (4.25, 960, 1000), (5.0, 950, 1050), (5.9, 960, 860), (2.75, 970, 760))):
        s, g = r * math.cos(a), r * math.sin(a)
        tree(w, P(s, land(s, g), g), H, 58, green, red, k + 5, n=26)
    w.part = "ferns"
    for m in range(24):
        a, r = m * W.GOLDEN * 1.3, 720 + 260 * ((m * 0.618) % 1)
        p = P(r * math.cos(a), land(r * math.cos(a), r * math.sin(a)) + 8, r * math.sin(a))
        if clear(p + U * 80, 330) and np.linalg.norm(p - A * (p @ A)) > 700:
            fern(w, p, W.unit(U - p / 4000), m, 170 + 40 * math.sin(m), green)
    w.part = "leaves"                                           # last year's, blown in and lying about
    for m in range(170):
        a, r = m * W.GOLDEN + 0.4, 1000 * math.sqrt((m + 0.5) / 170)
        s, g = r * math.cos(a), r * math.sin(a)
        n_ = W.unit(U + T.round_about(U, 2 * m) * 0.5)
        T.leaf(w, P(s, land(s, g) + 34, g), T.round_about(n_, m), n_, 84, 52, red if m % 3 else brass, fold=0.4, thick=12)
    for d in T.spread(14, 233, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(150, 200, 1090).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "burst": {"pos": P(900, 330, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 106},
    "cords": {"pos": P(-760, 640, 460).tolist(), "target": P(0, 30, 0).tolist(), "fov": 108},
    "empty": {"pos": P(-800, -170, -760).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Marchingband", "membrane": "Nightwood", "cytoplasm": ("Marchpast", "layers"), "sky": "Itwilltakethetuba"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Mass"), ("Wisp", "Charge"))]
HIVES = []
