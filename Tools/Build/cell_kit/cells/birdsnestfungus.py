"""One bird's nest fungus, a shaggy cup of eggs that are not eggs, with the core among them, and the first drop of rain just in.

It is a quarter of an inch across. They are waiting for the weather.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "birdsnestfungus"
SEED = 3109
NAME = "Waiting for the Weather"
DESCRIPTION = "On the end of a rotten twig, under everything, there is a nest a quarter of an inch across with five eggs in it. There is no bird. There has never been a bird. It is a mushroom, and those are not eggs, and the whole nest is the shape it is for one reason only, which is that if a drop of rain falls in it, just right, from up in the trees, everybody goes. They go a yard. They have each got a bit of string, to catch hold of something with on the way past. They have sat there since Tuesday with their string wound up, looking at the sky. And that was a spot, just then. Did you feel that. Fly in over the lip, round the bowl between the eggs, once about the core, and up the wall, and out, with everybody else."
ORIGIN = {
    "maker": "a rotten twig, a week of drizzle, and one good drop",
    "today": "a flora sheds its seeds where it stands",
    "needs": "a flora shaped like a cup, that throws what is in it, on strings, when something heavy falls in",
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


def egg(w, c, k, up, shell, cord, big=True):
    """A flat round lentil with a dimple, and its string wound up underneath."""
    x = T.round_about(up, 0.7); y = np.cross(up, x)
    if big:
        A, V = np.linspace(0, math.tau, 17), np.linspace(0.04, 0.97, 10)
        def f(a, v):
            t = math.pi * v
            r = k * math.sin(t) ** 0.8
            return c + (x * math.cos(a) + y * math.sin(a)) * r - up * k * 0.46 * math.cos(t)
        T.sheet(w, f, A, V, lambda i, j: cord if j == 8 else shell, thick=13)
    else:
        w.plate(c, up, x, (1.5 * k, 0.7 * k, 1.5 * k), shell)


def cup(w, c, k, up, felt, lining, big=True):
    """A shaggy funnel, wide at the lip, fluted, and shining on the inside."""
    x = T.round_about(up, 0.2); y = np.cross(up, x)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    part = w.part
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    na, nv = (54, 20) if big else (9, 4)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    def f(a, v, m=1.0):
        r = (290 + 640 * v ** 0.55 + 50 * max(0.0, v - 0.86) / 0.14) * m
        return c + ((x * math.cos(a) + y * math.sin(a)) * (r + 14 * math.cos(18 * a) * v) + up * (-640 + 1010 * v)) * k
    w.part = part + " cup"
    T.sheet(w, f, A, V, (lambda i, j: lining if j == nv - 1 or i % 9 == 0 else felt) if big else felt, thick=15 if big else 11, skip=lambda i, j: not ok(f(mid(A, i), mid(V, j))))
    if big:
        w.part = part + " fringe"                               # hair, all round the lip, and down the outside
        for i in range(72):
            a = math.tau * i / 72
            p = f(a, 1.0) + up * 34
            o = W.unit((x * math.cos(a) + y * math.sin(a)) * (0.55 + 0.25 * math.sin(3.1 * i)) + up)
            L = 70 + 34 * math.sin(2.3 * i)
            if ok(p) and np.linalg.norm(p + o * L) < 1104:
                w.plate(p + o * L / 2, W.unit((x * math.cos(a) + y * math.sin(a)) - o * ((x * math.cos(a) + y * math.sin(a)) @ o)), o, (26, 12, L), lining)
        w.part = part + " felt"
        for i in range(150):
            a, v = i * W.GOLDEN, 0.12 + 0.80 * ((i * 0.7549) % 1)
            o = x * math.cos(a) + y * math.sin(a)
            p = f(a, v) + o * 40
            d = W.unit(o * 0.5 - up * 0.9)
            if ok(p) and np.linalg.norm(p + d * 90) < 1104:
                w.plate(p + d * 44, W.unit(o - d * (o @ d)), d, (24, 12, 84), felt)
    w.part = part


def build(w):
    leaf_, rim, felt = W.TEAMS
    up = W.unit(U * 0.93 + G * 0.36 + S * 0.05)                  # tipped, so that you can see in
    x = T.round_about(up, 0.2); y = np.cross(up, x)
    w.part = "great"
    cup(w, U * 0, 1.0, up, felt, rim)
    w.part = "eggs"                                             # everybody sat round
    for i in range(5):
        a = math.tau * i / 5 + 0.35
        o = x * math.cos(a) + y * math.sin(a)
        c = o * 690 + up * 40
        if clear(c, 300):
            egg(w, c, 218, W.unit(0.75 * up - o + 0.12 * T.round_about(up, 2 * i)), leaf_, rim)
    w.part = "gone"                                             # and two who have gone already, on their strings
    for (s, u, g), z in (((-560, 640, 330), 1), ((610, 690, -60), -1)):
        c = P(s, u, g)
        c = c * min(1.0, 940 / np.linalg.norm(c))
        if not clear(c, 230):
            continue
        egg(w, c, 118, W.unit(c + 300 * S * z), leaf_, rim)
        foot = W.unit(c - up * 300) * 620
        run = [c * (1 - t) + foot * t + T.round_about(W.unit(c), 9 * t) * 46 + U * 90 * math.sin(math.pi * t) for t in np.linspace(0.30, 1, 40)]
        run = [p for p in W.resample(run, 34) if clear(p, 220) and 460 < np.linalg.norm(p) < 1100]
        if len(run) > 2:
            w.rod(run, 17, 13, 32, rim)
    w.part = "drop"                                             # the rain, and the crown it threw up
    c = up * 830 - G * 60
    A, V = np.linspace(0, math.tau, 13), np.linspace(0.05, 0.96, 10)
    def d(a, v):
        r = 118 * math.sin(math.pi * v ** 0.72) ** 0.9 * (1 - 0.35 * v)
        return c + (x * math.cos(a) + y * math.sin(a)) * r + up * (-110 + 330 * v)
    if clear(c, 250):
        T.sheet(w, d, A, V, leaf_, thick=12, skip=lambda i, j: np.linalg.norm(d(A[i], V[j + 1])) > 1100)
    for i in range(18):
        a = math.tau * i / 18
        o = x * math.cos(a) + y * math.sin(a)
        run = [o * (250 + 170 * t) + up * (480 + 190 * t - 40 * t * t) for t in np.linspace(0, 1, 7)]
        run = [p for p in W.resample(run, 34) if clear(p, 220)]
        if len(run) > 2:
            w.rod(run, 24, 12, 32, leaf_, normal=o)
    w.part = "twig"                                             # rotten, and lovely
    pts = [P(-880, -520, 260), P(-420, -760, 120), P(0, -840, -20), P(460, -770, -200), P(860, -470, -330)]
    pts = [p for p in W.resample(pts, 34) if 560 < np.linalg.norm(p) < 1090 and clear(p, 260)]
    T.stem(w, pts, lambda t: 96 + 14 * math.sin(9 * t), 13, 33, rim, thick=14)
    w.part = "others"                                           # the rest of the street, one still with its lid on
    for q, (s, u, g, k) in enumerate(((-720, 40, 420, 0.21), (760, -40, 380, 0.22), (-880, 180, -160, 0.21), (840, 260, -380, 0.21), (-420, 260, -820, 0.24), (330, 330, -860, 0.23), (-640, -430, 560, 0.15), (680, -460, 520, 0.15))):
        c = P(s, u, g)
        if not clear(c, 320) or not 660 < np.linalg.norm(c) < 960:
            continue
        u2 = W.unit(U + 0.25 * T.round_about(U, 1.9 * q) + 0.20 * G)
        cup(w, c, k, u2, felt, rim, big=False)
        w.part = "others eggs"
        for i in range(4):
            egg(w, c + (T.round_about(u2, math.tau * i / 4) * 330 + u2 * 60) * k, 230 * k, u2, leaf_, rim, big=False)
        w.part = "others"
        foot = P(s * 0.98, max(land(s * 0.98, g * 0.98), u - 620), g * 0.98)
        run = [p for p in W.resample([c - u2 * 690 * k, foot], 60) if 540 < np.linalg.norm(p) < 1110]
        if len(run) > 2:
            w.rod(run, 26, 24, 58, rim)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, rim, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(40, 560, 950).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(800, 420, 650).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 480).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -200, 1010).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itwassoupwhenhesetoff", "membrane": "Doorwasopen", "cytoplasm": ("Seafront", "beads"), "sky": "Itsaideverytenminutes"}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Ant", "Space"), ("Wisp", "Charge"), ("Beetle", "Time"), ("Ant", "Charge"), ("Wisp", "Space"))]
HIVES = []
