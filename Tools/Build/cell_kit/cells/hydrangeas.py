"""A hydrangea, a whole round head of small square flowers, half of it one colour and half the other, with the core inside.

Somebody buried something under one side of it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "hydrangeas"
SEED = 2659
NAME = "It Depends on the Soil"
DESCRIPTION = "Ask it what colour it is and it will ask you what it is standing in. Sour ground and it comes out one way, sweet ground and it comes out the other. This one has a foot in each. There was a family in the big house who wanted the other colour from next door, and every night somebody crept out and buried rusty nails under it, and every night somebody else crept out and buried eggshells, and nobody ever said a word about it at breakfast. Fly in where the flowers have been cut for the hall table, along the thin green stalks, round the core, and out by the other colour."
ORIGIN = {
    "maker": "a front garden, and two people who do not discuss it",
    "today": "a flora in a cell keeps the domain that it was planted with",
    "needs": "a flora that takes its domain from the ground under it, so that one plant on a border shows both",
}
U = W.unit(np.array([-0.03, 0.99, -0.05]))
G = W.unit(np.array([0.71, 0.05, 0.7]) - U * (np.array([0.71, 0.05, 0.7]) @ U))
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


DOOR = W.unit(G * 0.90 + U * 0.34 - S * 0.22)


def floret(w, p, n, spin, size, dom, eye, nu=4):
    """Four square petals, a little cupped, and a bead."""
    x = T.round_about(n, spin)
    y = np.cross(n, x)
    for q in range(4):
        a = math.tau * q / 4
        d = x * math.cos(a) + y * math.sin(a)
        e = np.cross(n, d)
        def f(v, t):
            wd = size * (0.20 + 0.42 * math.sin(math.pi * min(1, 0.12 + 0.70 * t)))
            return p + d * size * (0.10 + 0.92 * t) + e * wd * v + n * size * (0.20 * t * t + 0.10 * v * v + 0.06 * (q % 2))
        T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, 4), dom, thick=11)
    if eye is not None:
        w.plate(p + n * size * 0.30, n, x, (size * 0.22, size * 0.16, size * 0.22), eye)


def build(w):
    leaf_, blue, pink = W.TEAMS
    n = 116
    for i in range(n):
        z = 1 - 1.72 * (i + 0.5) / n
        a = W.GOLDEN * i
        d = (S * math.cos(a) + G * math.sin(a)) * math.sqrt(1 - z * z) + U * z
        if d @ DOOR > 0.80:
            continue
        r = 800 + 34 * math.sin(3.7 * i)
        p = d * r
        side = d @ S + 0.10 * math.sin(4 * z + 2.0) + 0.05 * math.sin(9 * a)
        dom = pink if side > 0 else blue                        # which end of the garden it can feel
        w.part = "flowers"
        if clear(p, 200):
            floret(w, p, W.unit(d + 0.16 * T.round_about(d, i)), 1.3 * i, 108, dom, blue if dom == pink else pink)
        if i % 2 == 0:
            w.part = "stalks"                                   # they fork as they come up, like the ribs of an umbrella
            b = W.unit(d * 0.55 - U * 0.75)
            m = W.unit(d * 0.9 - U * 0.35)
            pts = [b * 560, m * 620, d * 700, d * (r - 40)]
            w.rod([q for q in W.resample(pts, 38) if np.linalg.norm(q) > 480], 13, 12, 37, leaf_)
    w.part = "stem"
    b = P(20, land(20, 0), 0)
    T.stem(w, list(W.resample([-U * 575, b], 34)), lambda t: 60 + 10 * t, 7, 33, leaf_, thick=13)
    w.part = "leaves"                                           # in pairs, and each pair across the last
    for q in range(8):
        lay = q // 4
        a = 0.5 + math.tau * (q % 4) / 4 + 0.78 * lay
        o = P(math.cos(a), 0, math.sin(a))
        o = W.unit(o)
        c = -U * (600 + 70 * lay) + o * 60
        d = W.unit(o + (0.16 - 0.22 * lay) * U)
        sd = W.unit(np.cross(U, d))
        L = 640 - 90 * lay
        def lf(v, t, d=d, sd=sd, c=c, L=L):
            saw = 1 + 0.06 * (1 - 2 * ((11 * t) % 1))
            wd = L * 0.33 * math.sin(math.pi * min(1, 0.05 + 0.95 * t ** 0.85)) ** 0.8 * (saw if abs(v) > 0.9 else 1)
            return c + d * L * t + sd * wd * v + U * (34 * abs(v) - 150 * t * t + 10 * math.sin(20 * t))
        T.sheet(w, lf, np.linspace(-1, 1, 9), np.linspace(0, 1, 14), leaf_, thick=11,
                skip=lambda i, j, f=lf: not 560 < np.linalg.norm(f(-1 + (i + 0.5) / 4, (j + 0.5) / 13)) < 1112 or not clear(f(0, (j + 0.5) / 13), 220))
    w.part = "cut ones"                                         # for the hall table, but they have put them down somewhere
    for q, (s, g, dm) in enumerate(((-520, 470, blue), (430, 600, pink), (-250, 690, pink))):
        c = P(s, land(s, g) + 150, g)
        if not clear(c, 290):
            continue
        for i in range(24):
            z = 1 - 1.5 * (i + 0.5) / 24
            a = W.GOLDEN * i
            d = (S * math.cos(a) + G * math.sin(a)) * math.sqrt(1 - z * z) + U * z
            floret(w, c + d * 104, d, i, 38, dm, None, nu=3)
        w.rod(list(W.resample([c - U * 40, c - U * 100 + S * 40, c - U * 122 + S * 170], 30)), 16, 14, 29, leaf_)
    w.part = "nails"                                            # one side of the path
    for q in range(16):
        s, g = -330 - 330 * ((q * 0.618) % 1), -300 + 560 * ((q * 0.377) % 1)
        c = P(s, land(s, g) + 26, g)
        d = W.unit(P(math.cos(3 * q), 0.25, math.sin(3 * q)))
        if clear(c, 230):
            w.rod([c - d * 44, c, c + d * 44], 13, 13, 40, blue)
            w.plate(c + d * 54, d, T.round_about(d, 0), (32, 11, 32), blue)
    w.part = "eggshells"                                        # and the other
    for q in range(12):
        s, g = 330 + 340 * ((q * 0.618) % 1), -300 + 560 * ((q * 0.377) % 1)
        c = P(s, land(s, g) + 22, g)
        ax = W.unit(U + 0.7 * P(math.cos(2 * q), 0, math.sin(2 * q)))
        if clear(c, 230):
            T.turned(w, c, ax, lambda t: (48 * math.sin(0.5 * math.pi * (0.12 + 0.88 * t)), 52 * t), 9, 4, pink, thick=11, skip=lambda i, j: j == 2 and i % 3 == 0)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-140, 260, 1110).tolist(), "target": P(0, 30, 0).tolist(), "fov": 122},
    "above": {"pos": P(330, 930, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "side": {"pos": P(1090, 180, 330).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-560, -290, 930).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Thisisnottheallotment", "membrane": "Insideflower", "cytoplasm": ("Butterfly", "globes"), "sky": "Settled"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Beetle", "Time"), ("Hornet", "Charge"))]
HIVES = []
