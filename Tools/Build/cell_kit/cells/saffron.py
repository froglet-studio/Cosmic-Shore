"""One saffron crocus open on the ground, six pointed petals round the core and three long red threads falling right out of it, with a picker's basket and a very small heap.

There are three to a flower. They have to come out by hand, before breakfast.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "saffron"
SEED = 2909
NAME = "A Hundred and Forty-Nine to Go"
DESCRIPTION = "She has done one. She was up at four. You go along the row in the dark, bent double, and you pick the flower before the sun gets to it, and you carry it home, and you sit at the kitchen table with all your aunts and you take out the three red threads, one, two, three, and you put them on the plate. And you look at the plate. It takes a hundred and fifty of those to make a spoonful. Somebody will put it in some rice. It had better be good rice. Fly in between two of the petals, round the core, and out along one of the red threads, all the way to the end, and if you see another one down there, mention it."
ORIGIN = {
    "maker": "a dry field, a cold morning, and everybody's aunts",
    "today": "a flora gives one crystal, and it comes out whole",
    "needs": "a flora whose worth is in three thin threads, that a pilot can take one at a time and leave the flower standing",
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


def crocus(w, c, k, up, x, skin, vein, red, big=True):
    y = np.cross(up, x)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1106 and clear(p, 260)) if big else (lambda p: np.linalg.norm(p) < 1106)
    part = w.part
    for q in range(6):
        a = math.tau * (q + 0.5) / 6
        o = x * math.cos(a) + y * math.sin(a); s = np.cross(up, o)
        inner = q % 2
        def f(v, t):                                            # out of the throat, round, and away flat like a star
            if t < 0.45:
                b = math.pi - 0.50 - 1.15 * t / 0.45
                r = 560 + 40 * inner
                m = up * math.cos(b) * r + o * math.sin(b) * r
            else:
                z = (t - 0.45) / 0.55
                b = math.pi - 1.65
                r = 560 + 40 * inner
                m = up * (math.cos(b) * r + (330 + 90 * inner) * math.sin(math.pi * 0.55 * z)) + o * (math.sin(b) * r + 490 * z)
            wd = 285 * math.sin(math.pi * (0.13 + 0.85 * t)) ** 0.85
            return c + (m + s * wd * v + up * 46 * v * v * (1 if t > 0.3 else 0)) * k
        nu, nt = (12, 25) if big else (3, 7)
        us, vs = np.linspace(-1, 1, nu), np.linspace(0, 1, nt)
        w.part = part + " petals"
        def dom(i, j, nu=nu, nt=nt):                            # fine dark lines that run together at the throat
            if not big:
                return vein if j < 2 else skin
            v = abs(-1 + 2 * (i + 0.5) / (nu - 1))
            return vein if (i % 2 and j < nt * (0.86 - 0.55 * v)) or j < 4 else skin
        T.sheet(w, f, us, vs, dom, thick=13 if big else 11, skip=lambda i, j, f=f: not ok(f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)))
    w.part = part + " threads"
    for q in range(3):
        a = math.tau * q / 3 + math.pi / 3
        o = x * math.cos(a) + y * math.sin(a); s = np.cross(up, o)
        pts = [o * 380 + up * 420, o * 560 + up * 470, o * 760 + up * 420 + s * 60, o * 900 + up * 270 + s * 120, o * 960 + up * 80 + s * 150, o * 955 + up * -110 + s * 120, o * 930 - up * 260 + s * 60]
        pts = W.resample([c + p * k for p in pts], 34)
        run = [p for p in pts if ok(p) and (not big or clear(p, 250))]
        if len(run) < 4:
            continue
        if big:                                                 # a trumpet, narrow in and frilled at the end
            T.stem(w, run, lambda t: 24 + 46 * t ** 1.6, 8, 33, red, thick=12, furrow=0.16)
        else:
            w.rod(run, 13, 12, 35, red)
    w.part = part


def build(w):
    leaf_, vein, skin = W.TEAMS
    up = W.unit(U * 0.95 + G * 0.24 - S * 0.12)
    x = W.unit(G - up * (G @ up))
    x = W.unit(x * math.cos(0.06) + np.cross(up, x) * math.sin(0.06))
    w.part = "great"
    crocus(w, U * 0, 1.0, up, x, skin, vein, vein)
    w.part = "tube"
    line = list(W.resample([-up * 560, -up * 700, P(10, land(10, -60), -60)], 32))
    T.stem(w, [p for p in line if np.linalg.norm(p) < 1000], lambda t: 60 + 6 * t, 8, 31, skin, thick=13)
    w.part = "grass"                                            # its leaves, thin, with a white line down each
    for q in range(26):
        a = 2.39996 * q
        b = P(150 * math.cos(a), land(150 * math.cos(a), 150 * math.sin(a)), 150 * math.sin(a))
        o = S * math.cos(a) + G * math.sin(a)
        r = 560 + 260 * ((0.618 * q) % 1)
        pts = [b + o * 230, b + o * 420 + U * 60, b + o * r + U * 190, b + o * (r + 150) + U * 190, b + o * (r + 230) + U * 110]
        pts = [p for p in W.resample(pts, 34) if 480 < np.linalg.norm(p) < 1100 and clear(p, 230)]
        if len(pts) > 5:
            w.rod(pts, 24, 11, 33, leaf_)
    w.part = "rows"                                             # and there they all are
    for r in range(5):
        for q in range(8):
            s, g = -800 + 230 * q + 50 * (r % 2), (560, 330, -150, -420, -700)[r]
            if math.hypot(s, g) > 890 or math.hypot(s, g) < 480:
                continue
            b = P(s, land(s, g), g)
            c = b + U * (120 + 30 * ((0.618 * (q + 5 * r)) % 1))
            if not clear(c, 280) or np.linalg.norm(c) < 560:
                continue
            u2 = W.unit(U + 0.2 * S * math.sin(q + 2 * r) + 0.15 * G)
            w.rod([b, c - u2 * 60], 15, 14, 60, skin)
            crocus(w, c, 0.10, u2, T.round_about(u2, q + r), skin, vein, vein, big=False)
            for z in (-1, 1):
                w.rod([b + S * z * 14, b + S * z * 50 + U * 70, b + S * z * 96 + U * 90], 11, 10, 55, leaf_)
    w.part = "basket"
    s, g = -330, 720
    b = P(s, land(s, g) + 12, g)
    if clear(b + U * 60, 270):
        T.turned(w, b, U, lambda v: (76 + 34 * v, 92 * v), 16, 5, lambda i, j: vein if (i + j) % 2 else leaf_, thick=11)
        w.rod([b + U * 92 + (S * math.cos(t) + U * 1.1 * math.sin(t)) * 112 for t in np.linspace(0, math.pi, 12)], 15, 13, 32, leaf_)
        for q in range(7):
            T.leaf(w, b + U * 100 + T.round_about(U, 0.9 * q) * 30, W.unit(U + T.round_about(U, 0.9 * q)), U, 62, 34, skin, fold=0.2, thick=10)
    w.part = "plate"                                            # that is all of it so far
    s, g = 360, 720
    b = P(s, land(s, g) + 34, g)
    if clear(b, 260):
        T.turned(w, b, U, lambda v: (30 + 92 * v, 22 * v * v), 18, 3, skin, thick=11)
        for q in range(3):
            o = T.round_about(U, 2.1 * q)
            w.rod([b + U * 34 - o * 34 + U * 12 * q, b + U * 44 + U * 12 * q, b + U * 34 + o * 40 + U * 12 * q], 11, 10, 36, vein)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, vein, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 330, 1080).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "side": {"pos": P(-1000, 330, 480).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 990, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(430, -260, 1010).tolist(), "target": P(0, 90, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Butterflies", "cytoplasm": ("Splinter", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "Haircap", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Ant", "Mass"), ("Beetle", "Time"), ("Butterfly", "Space"), ("Wisp", "Charge"), ("Ant", "Time"))]
HIVES = []
