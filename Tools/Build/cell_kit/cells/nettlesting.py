"""One hair of a nettle from close to, a spire of glass on a green cup, with the core in the bulb of it.

There is a very small glass ball on the end. It is meant to come off.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "nettlesting"
SEED = 2549
NAME = "It Was Only Standing There"
DESCRIPTION = "It did not come after you. It has been here since March, and you put your hand on it. If you look, and you had better look from over there, every hair is a needle made of glass, and it stands in a green cup like a candle, and on the very end of it is a ball the size of nothing at all that snaps off when somebody leans on it. After that it is out of its hands. There are nine thousand on one leaf. Butterflies bring up their children here. Fly in through the glass, round the core, and up inside the needle as far as you can go."
ORIGIN = {
    "maker": "a corner behind a barn, and some very good soil",
    "today": "a flora in a cell has one danger prism, and it can be seen",
    "needs": "a flora covered in glass hairs that break off at the tip when something flies too close, and grow again",
}
U = W.unit(np.array([0.04, 0.99, 0.03]))
G = W.unit(np.array([0.69, -0.04, 0.72]) - U * (np.array([0.69, -0.04, 0.72]) @ U))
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


SPIRE = W.unit(U * 0.93 + S * 0.24 - G * 0.16)


def hair(w, c, k, ax, glass, cup, juice, bars=16, big=True, broken=False):
    """A hollow needle about c, k its size, standing along ax in a cup."""
    x = W.unit(np.cross(ax, G + 0.02 * S))
    y = np.cross(ax, x)
    ok = lambda p: 432 < np.linalg.norm(p) < 1118
    hs = [-470, -330, -60, 180, 380, 600, 820, 1010]
    rs = [330, 500, 610, 540, 380, 232, 122, 54]
    top = 1010 if not broken else 860
    R = lambda h: np.interp(h, hs, rs)
    at = lambda a, h, s=1.0: c + ((x * math.cos(a) + y * math.sin(a)) * R(h) * s + ax * h) * k
    part = w.part
    if big:
        w.part = part + " glass"
        for q in range(bars):                                   # long bars, a little twisted, fewer as it narrows
            a0 = math.tau * q / bars
            last = top if q % 4 == 0 else (640 if q % 2 == 0 else 400)
            pts = [at(a0 + 0.42 * (h + 470) / 1480, h) for h in np.linspace(-400, last, 60)]
            w.rod([p for p in W.resample(pts, 44) if ok(p) and clear(p, 160)], 21, 15, 43, glass)
        for h in (-300, -160, -20, 120, 250, 370, 480, 580, 670, 750, 820, 880, 930, 975):
            if h < top - 10:
                r = R(h) * 0.965
                n = max(5, int(math.tau * r / 48))
                for i in range(n):
                    a = math.tau * (i + 0.5) / n
                    p = c + (x * math.cos(a) + y * math.sin(a)) * r + ax * h
                    if ok(p) and clear(p, 160):
                        w.plate(p, x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a), (13, 12, math.tau * r / n * 0.9), glass)
        w.part = part + " ball"
        T.turned(w, at(0, 1000, 0) , ax, lambda t: (50 * math.sin(math.pi * (0.10 + 0.84 * t)) + 4, 84 * t), 12, 7, glass, thick=11)
        w.part = part + " juice"                                # what it is all for, going up
        for i in range(54):
            h = 90 + 850 * (i / 54) ** 0.9
            a = 2.39996 * i
            r = R(h) * (0.62 if i % 2 else 0.30)
            p = c + (x * math.cos(a) + y * math.sin(a)) * r + ax * h
            if np.linalg.norm(p) > 455 and ok(p):
                b = 13 + 12 * ((i * 0.618) % 1) * (1 - 0.6 * h / 1000)
                w.plate(p, ax, x, (b * 1.3, b * 1.5, b * 1.3), juice)
        w.part = part + " cup"
        for lay, (s, h0, h1, m) in enumerate(((1.13, -560, -230, 30), (1.24, -600, -340, 30))):
            f = lambda a, t: c + (x * math.cos(a) + y * math.sin(a)) * (R(h0 + (h1 - h0) * t) * s + 40 * lay * math.sin(math.pi * t)) + ax * (h0 + (h1 - h0) * t + 26 * math.cos(6 * a) * t)
            T.sheet(w, f, [math.tau * i / m for i in range(m + 1)], np.linspace(0, 1, 9), cup, thick=8,
                    skip=lambda i, j: not ok(f(math.tau * (i + 0.5) / m, (j + 0.5) / 8)))
    else:
        w.part = part + " small"
        T.turned(w, c - ax * 60 * k, ax, lambda t: (np.interp(t, [0, 0.3, 0.8, 1], [430, 560, 480, 330]) * k, 420 * k * t), 9, 5, cup, thick=11)
        pts = [p for p in W.resample([c + ax * h * k for h in (360, 1000, 1700 if not broken else 1360)], 34) if np.linalg.norm(p) < 1112 and np.linalg.norm(p) > 440]
        if len(pts) > 1:
            w.rod(pts, 300 * k, 300 * k, 33, glass, taper=lambda t: 1 - 0.78 * t)
            if not broken:
                e = pts[-1] + ax * 24
                if np.linalg.norm(e) < 1110:
                    w.plate(e, ax, x, (20, 20, 20), juice)
            else:
                for i in range(3):
                    p = pts[-1] + ax * (30 + 26 * i) + x * 5 * i * i
                    if np.linalg.norm(p) < 1110:
                        w.plate(p, ax, x, (16 - 3 * i, 18 - 3 * i, 16 - 3 * i), juice)
    w.part = part


def build(w):
    leaf_, juice, glass = W.TEAMS
    cup = leaf_
    w.part = "great"
    hair(w, U * 0, 1.0, SPIRE, glass, cup, juice)
    w.part = "field"                                            # nine thousand, near enough
    for q in range(84):
        a = 2.39996 * q + 0.2
        r = 310 + 640 * math.sqrt((q + 0.5) / 84)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 24, g)
        k = 0.17 + 0.06 * math.sin(2.7 * q)
        ax = W.unit(U + 0.34 * S * math.sin(1.9 * q) + 0.34 * G * math.cos(2.3 * q))
        if not clear(c + ax * 150, 260) or np.linalg.norm(c) > 1050 or np.linalg.norm(c + ax * 200) < 640:
            continue
        hair(w, c, k, ax, glass, cup, juice, big=False, broken=q % 9 == 4)
    w.part = "stem"                                             # and one whole one, for the size of it
    base, tip = P(-430, land(-430, -720), -720), P(-330, 860, -520)
    tip = tip * min(1, 1070 / np.linalg.norm(tip))
    line = [p for p in W.resample([base, (base + tip) / 2 - G * 40, tip], 40) if 640 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 34 - 14 * t, 4, 40, cup, thick=13)
    w.part = "leaves"
    for q in range(6):                                          # in pairs, each pair across the last
        c = line[int((0.22 + 0.14 * q) * (len(line) - 1))]
        L = 420 - 48 * q
        for e in (-1, 1):
            d = W.unit((S if q % 2 == 0 else W.unit(G * 0.8 + S * 0.6)) * e + 0.10 * U)
            sd = W.unit(np.cross(U, d))
            def leaf(v, t, d=d, sd=sd, c=c, L=L):
                saw = 1 + 0.16 * (1 - 2 * ((9 * t) % 1))
                wd = L * 0.30 * math.sin(math.pi * min(1, 0.10 + 0.90 * t)) ** 0.75 * (saw if abs(v) > 0.9 else 1) * (1.15 - 0.4 * t)
                p = c + d * (26 + L * t) + sd * wd * v + U * (24 * abs(v) - 150 * t * t * L / 400)
                return p * min(1, 1100 / np.linalg.norm(p))
            T.sheet(w, leaf, np.linspace(-1, 1, 7), np.linspace(0, 1, 19), cup, thick=8,
                    skip=lambda i, j, f=leaf: not 700 < np.linalg.norm(f(-1 + (i + 0.5) / 3, (j + 0.5) / 18)) < 1118 or not clear(f(0, (j + 0.5) / 18), 230))
            for m in range(7):
                p = leaf(0.5 * (-1) ** m, 0.12 + 0.11 * m) + U * 24
                if 720 < np.linalg.norm(p) < 1060 and clear(p, 230):
                    w.rod([p, p + U * 32, p + U * 62], 16, 16, 31, glass, taper=lambda t: 1 - 0.6 * t)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, juice, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(150, 260, 1110).tolist(), "target": P(0, 130, 0).tolist(), "fov": 122},
    "low": {"pos": P(-560, -60, 950).tolist(), "target": P(0, 130, 0).tolist(), "fov": 120},
    "above": {"pos": P(-520, 900, 460).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "side": {"pos": P(1090, 160, 330).tolist(), "target": P(0, 130, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Knifewheel", "membrane": "Upforthewedding", "cytoplasm": ("Splinter", "layers"), "sky": "Hush"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Beetle", "Time"))]
HIVES = []
