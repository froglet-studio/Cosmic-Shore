"""A traffic light in a wood with the core for the middle lamp, and some ducks waiting to cross.

Nothing has come along here for ninety years. But it has not changed yet.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "trafficlight"
SEED = 2089
NAME = "Wait for the Green"
DESCRIPTION = "There was a road here once, and it had gone before the wood came. Nobody told the lights. Fly in under the hood, round the core, which is the one in the middle, up behind the red, and out by the door where a man used to come and see to it. The ducks have been there since before breakfast. You could go across, there is nothing coming. But one of them is only small, and it is looking at you."
ORIGIN = {
    "maker": "the council",
    "today": "a pilot may go through a cell whenever they like",
    "needs": "a dead flora with three lamps, one to a team, that lets the lit team through its wall faster",
}
U = W.unit(np.array([-0.05, 0.99, 0.05]))
G = W.unit(np.array([0.71, 0.07, 0.7]) - U * (np.array([0.71, 0.07, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 850.0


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
    leaf_, red, case = W.TEAMS
    half = lambda u: np.interp(abs(u), [0, 420, 640, 980], [560, 540, 400, 372])
    back = lambda u: -np.interp(abs(u), [0, 420, 640, 980], [476, 440, 330, 270])
    us = np.linspace(-860, 980, 27)
    w.part = "case"
    T.sheet(w, lambda v, u: P(half(u) * v, u, back(u)), np.linspace(-1, 1, 15), us, case, skip=lambda i, j: 9 <= i <= 12 and 9 <= j <= 14, thick=15)
    for z in (-1, 1):
        T.sheet(w, lambda t, u: P(z * half(u), u, back(u) + (70 - back(u)) * t), np.linspace(0, 1, 8), us, case, thick=15)
        w.rod([P(z * (half(u) + 8), u, 84) for u in us], 34, 28, 67, red)
    for u, z in ((980, 1), (-860, -1)):
        for i in range(10):
            for j in range(4):
                w.plate(P(half(u) * (2 * (i + 0.5) / 10 - 1), u + 8 * z, back(u) + (70 - back(u)) * (j + 0.5) / 4), U, S, ((70 - back(u)) / 4 * 0.95, 15, half(u) / 5 * 0.95), case)
    lamps = ((0.0, 476.0, None), (710.0, 214.0, red), (-690.0, 214.0, leaf_))
    w.part = "front"                                            # the black front, with three round holes in it
    c_ = 62.0
    for i in range(-9, 10):
        for j in range(-14, 17):
            s, u = c_ * i, c_ * j
            if abs(s) > half(u) - 26 or not -850 < u < 970:
                continue
            if any(math.hypot(s, u - cu) < r + 34 for cu, r, _ in lamps):
                continue
            w.plate(P(s, u, 78), G, U, (58, 14, 58), case)
    for cu, r, dom in lamps:
        w.part = "rings"
        w.ring(P(0, cu, 116), G, r + 2, 24, 30, int(r / 8), red if dom is None else dom)
        w.part = "hoods"                                        # so that you can see it with the sun behind it
        m = 30 if dom is None else 18
        T.sheet(w, lambda a, t: P((r + 26) * math.cos(a), cu + (r + 26) * math.sin(a), 108 + (0.80 * r if dom else 300) * t * (0.30 + 0.70 * max(0, math.sin(a)))), np.linspace(-0.35, math.pi + 0.35, m + 1), np.linspace(0, 1, 6), case, thick=14)
        if dom is not None:                                     # a lens, ribbed, with a lamp behind it
            w.part = "lens"
            for q, rr in enumerate((24, 66, 108, 150, 190)):
                k_ = max(4, int(rr / 7.5))
                for k in range(k_):
                    a = math.tau * (k + 0.5) / k_
                    o = P(math.cos(a), math.sin(a), 0)
                    w.plate(P(0, cu, 60 + 46 * math.cos(rr / 190 * 1.4)) + o * rr, W.unit(G + o * rr / 210), np.cross(G, o), (39, 16, math.tau * rr / k_ * 0.93), dom)
    w.part = "sign"                                             # a man, on the green, walking, with a hat on
    for x, y, a, L in ((0, 92, 0, 44), (0, 34, 0, 88), (34, 26, 0.9, 62), (-34, 26, -0.8, 62), (26, -46, 0.45, 84), (-26, -46, -0.45, 84)):
        w.plate(P(x, -690 + y, 140), G, P(math.sin(a), -math.cos(a), 0), (24, 14, L), case)
    w.part = "door"                                             # round at the back, left open
    for i in range(4):
        for j in range(6):
            p = P(300, -10, -462) + W.unit(P(0.35, 0, -0.94)) * (36 + 70 * i) + U * (-150 + 68 * j)
            w.plate(p, W.unit(P(0.94, 0, 0.35)), U, (66, 14, 64), red)
    for k in range(6):                                          # with all of the wires hanging out
        pts = [P(120 + 36 * k, -170, -486), P(130 + 40 * k, -330, -600 - 14 * k), P(90 + 50 * k, -520 - 20 * k, -590), P(150 + 30 * k, -640, -660 + 20 * k)]
        w.rod([p for p in W.resample(pts, 34) if np.linalg.norm(p) > 440], 14, 14, 31, (leaf_, red)[k % 2])
    w.part = "crossing"                                         # what is left of the stripes
    for k in range(7):
        for i in range(6):
            s, g = -480 + 160 * k + 12 * math.sin(3 * i), 330 + 74 * i
            p = P(s, land(s, g) + 22, g)
            if np.linalg.norm(p) < 1140 and (i * 5 + k * 3) % 7:
                w.plate(p, U, G, (84, 13, 68), case)
    w.part = "button"                                           # it says to wait
    c = P(-700, land(-700, 460), 460)
    T.stem(w, [c + U * v for v in np.linspace(0, 420, 9)], lambda t: 27, 8, 50, case, thick=13)
    for i in range(2):
        for j in range(3):
            w.plate(c + U * (330 + 52 * j) + S * 50 * (i - 0.5) + G * 44, G, U, (47, 15, 49), red)
    T.turned(w, c + U * 340 + G * 52, G, lambda t: (28 * math.cos(1.3 * t), 22 * t), 9, 2, leaf_, thick=12)
    w.part = "ducks"
    for k in range(6):
        big = 1.0 if k == 0 else 0.52
        s = 790 - 130 * (k > 0) * 0 - (0 if k == 0 else 0)
        s, g = (730, 330) if k == 0 else (800 - 14 * k, 380 + 78 * k)
        c = P(s, land(s, g) + 16, g)
        if np.linalg.norm(c) > 1090:
            continue
        d = W.unit(P(-1, 0, 0.25 * math.sin(2 * k)))
        q = np.cross(U, d)
        T.turned(w, c - d * 96 * big + U * 62 * big, W.unit(d + U * 0.08), lambda t: (64 * big * math.sin(math.pi * (0.05 + 0.88 * t)) ** 0.7, 190 * big * t), 12, 7, case if k else leaf_, thick=12)
        T.turned(w, c + d * 74 * big + U * 120 * big, W.unit(U + d * 0.2), lambda t: (44 * big * math.sin(math.pi * (0.14 + 0.80 * t)) ** 0.8, 104 * big * t), 10, 5, case if k else leaf_, thick=11)
        for y in (0, 1):
            w.plate(c + d * (142 - 8 * y) * big + U * (172 - 14 * y) * big, U, d, (30 * big, 11, 56 * big), red)
        for z in (-1, 1):
            w.plate(c + q * z * 28 * big + d * 10, U, d, (26 * big, 11, 42 * big), red)
            w.rod([c + q * z * 66 * big + U * 74 * big + d * v * big for v in (40, 0, -46, -88)], 46 * big, 11, 42 * big, leaf_ if k else case, taper=lambda t: 1.1 - 0.7 * t)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 800 or foot @ G > 250):
            tree(w, foot, 980, 48, red, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 800 or p @ G > 250):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(230, -150, 1110).tolist(), "target": P(10, 20, 0).tolist(), "fov": 118},
    "hood": {"pos": P(-880, 330, 640).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "ducks": {"pos": P(900, -430, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "door": {"pos": P(620, 200, -900).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Traffic", "membrane": "CityLights", "cytoplasm": ("Bolt", "layers"), "sky": "Sayinggrace"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Heron", "Charge"))]
HIVES = []
