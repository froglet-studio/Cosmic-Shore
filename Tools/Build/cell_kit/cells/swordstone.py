"""A sword standing in a stone in a clearing, and everything people have tried.

The stone is not holding on to it. The stone is where it grew.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird

KEY = "swordstone"
SEED = 1657
NAME = "Everyone Has a Go"
DESCRIPTION = "Kings have pulled it. A blacksmith pulled it, and eleven brothers in a row, and an ox. It says on the blade who it belongs to, and nobody has ever stopped to read that. Come down the blade from the pommel, slip behind it over the lip of the stone, and go round the core, which is the only one that ever just sat there and waited."
ORIGIN = {
    "maker": "the stone, a little at a time, out of iron it had in it",
    "today": "a crystal comes away only for the vessel whose colour it wears",
    "needs": "a dead flora with one living part, that lets go when the right one asks and never before",
}
U = W.unit(np.array([-0.05, 0.99, 0.06]))
G = W.unit(np.array([0.72, 0.0, 0.69]) - U * (np.array([0.72, 0.0, 0.69]) @ U))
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


EDGE = 492.0                                                    # how far out from the middle the blade stands


def rock(e, a):
    """The stone's skin at an elevation (0 level, negative below) and a bearing: lumps, ledges and flats."""
    r = 720 + 46 * math.sin(3 * a + 1) + 34 * math.sin(5 * a + 4 * e) + 26 * math.cos(9 * a - 6 * e) + 70 * max(0, -e - 0.55)
    return P(math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)) * r


def lip(a):
    return -0.40 + 0.10 * math.sin(2 * a + 0.6) + 0.07 * math.sin(5 * a)


def build(w):
    moss, stone, steel = W.TEAMS
    n = 58
    split = lambda a, k: abs(((a - math.pi / 2 + math.pi) % math.tau - math.pi) - 0.10 * math.sin(3 * k)) < 0.05
    w.part = "stone"
    an = np.linspace(0, math.tau, n + 1)
    def side(u, v):
        e = lip(v) + (-1.02 - lip(v)) * u
        return rock(e, v)
    T.sheet(w, side, np.linspace(0, 1, 9), an, lambda i, j: moss if math.sin(0.7 * j) + math.cos(1.1 * i + 0.3 * j) > 1.15 else stone, thick=9, skip=lambda i, j: i < 5 and split((an[j] + an[j + 1]) / 2, i * 0.5))
    w.part = "top"                                              # the broken top, going in to the core
    def top(u, v):
        p = rock(lip(v), v)
        q = W.unit(p) * (452 + 14 * math.sin(7 * v))
        return p + (q - p) * u + U * (26 * math.sin(math.pi * u) * math.sin(6 * v) + 10 * math.cos(11 * v))
    T.sheet(w, top, np.linspace(0, 1, 5), an, lambda i, j: moss if i == 0 and j % 5 < 2 else stone, thick=9, skip=lambda i, j: split((an[j] + an[j + 1]) / 2, -i * 0.4))
    # the sword, standing in front of the core with its flat to you
    w.part = "blade"
    c = G * EDGE
    lo, hi = -640.0, 560.0
    m = 20
    for k in range(m):
        t = (k + 0.5) / m
        v = lo + (hi - lo) * t
        wd = 58 + 22 * t
        L = (hi - lo) / m * 0.96
        for z in (-1, 1):                                       # two bevels each side of the fuller
            w.plate(c + U * v + S * z * (wd * 0.66), W.unit(G + S * z * 0.35), U, (wd * 0.60, 44, L), steel)
        w.plate(c + U * v - G * 4, G, U, (wd * 0.62, 26, L), moss if 5 < k < 17 and k % 2 else steel)
    w.part = "hilt"
    for z in (-1, 1):
        w.rod([c + U * (596 + 34 * t * t) + S * z * (44 + 250 * t) for t in np.linspace(0, 1, 5)], 66, 62, 66, steel, normal=G, taper=lambda t: 1.1 - 0.35 * t)
        T.turned(w, c + U * 632 + S * z * 326, S * z, lambda t: (40 * math.sin(math.pi * (0.1 + 0.8 * t)), 74 * (t - 0.5)), 9, 4, steel, thick=13)
    w.plate(c + U * 592, G, S, (72, 74, 88), steel)
    for k in range(13):                                         # the grip, bound in wire
        T.round_about(U, k)
        for q in range(6):
            o = T.round_about(U, math.tau * q / 6 + 0.12 * k)
            w.plate(c + U * (646 + 21 * k) + o * 33, o, W.unit(np.cross(U, o) + U * 0.18), (18, 15, 33), steel if k % 4 == 0 else stone)
    T.turned(w, c + U * 966, U, lambda t: (74 * math.sin(math.pi * (0.06 + 0.88 * t)), 130 * (t - 0.5)), 12, 7, steel, thick=16)
    w.part = "crow"
    bird(w, P(-300, 720, EDGE - 10), W.unit(S * -0.8 + G * 0.5), U, 190, stone, stone, -0.7)
    # what the others brought
    w.part = "tackle"                                           # a sheerlegs and a rope, from the year of the engineers
    head = P(470, 800, 60)
    for f in (P(960, 0, 160), P(800, 0, 560), P(700, 0, -420)):
        s, g = f @ S, f @ G
        q = P(s, land(s, g), g)
        if np.linalg.norm(q) < 1140:
            w.rod([head + (q - head) * t for t in np.linspace(0, 1, 22)], 28, 28, 74, stone)
    rope = [head - U * 60 + (c + U * 690 - head + U * 60) * t - U * 90 * math.sin(math.pi * t) for t in np.linspace(0, 1, 9)]
    w.rod(rope, 20, 20, 34, stone)
    w.ring(c + U * 690, U, 60, 20, 24, 12, stone)
    w.part = "gauntlet"
    s, g = -560, 700
    p = P(s, land(s, g) + 40, g)
    T.turned(w, p, W.unit(S * -0.6 + U * 0.5), lambda t: (64 - 22 * t, 130 * t), 10, 4, steel, thick=13)
    for q in range(4):
        h = W.unit(S * 0.6 + G * (0.3 * q - 0.45) + U * 0.1)
        w.rod([p + h * (40 + 40 * t) + U * 26 * math.sin(2 * t) for t in np.linspace(0, 1.8, 4)], 24, 20, 28, steel)
    w.part = "chains"
    for k in range(20):
        a = 2.7 + 0.075 * k
        q = rock(-0.62 + 0.10 * math.sin(3 * a), a)
        o = W.unit(q)
        w.ring(q + o * 44, W.unit(np.cross(U, o)) if k % 2 else W.unit(o + U * 0.4), 32, 13, 13, 7, steel)
    # the clearing, trodden bare in a ring by the queue
    w.part = "ground"
    for m_ in range(560):
        a, r = m_ * W.GOLDEN, 1105 * math.sqrt((m_ + 0.5) / 560)
        s, g = r * math.cos(a), r * math.sin(a)
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        w.plate(P(s, land(s, g), g), up, T.round_about(U, 1.3 * m_), (62, 7, 66), stone if 620 < r < 760 else moss)
        if m_ % 50 == 0:
            w.sow(P(s, land(s, g), g) + up * 14, up, W.BED)
    w.part = "ferns"
    for k in range(20):
        a = 2.4 * k
        r = 860 + 90 * math.sin(k)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1090 and clear(p, 260):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 170, moss)
    w.part = "trees"
    for k, (a, H) in enumerate(((3.4, 1200), (4.1, 1300), (4.75, 1250), (5.4, 1300), (6.0, 1150))):
        s, g = 975 * math.cos(a), 975 * math.sin(a)
        tree(w, P(s, land(s, g), g), H, 50, stone, moss, k, low=0.42, n=22, L=210)
    for d in T.spread(14, 281, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(300, 130, 1090).tolist(), "target": P(0, 120, 0).tolist(), "fov": 112},
    "blade": {"pos": P(-640, 420, 830).tolist(), "target": P(0, 90, 60).tolist(), "fov": 106},
    "hilt": {"pos": P(230, 1000, 500).tolist(), "target": P(0, 60, 200).tolist(), "fov": 108},
    "queue": {"pos": P(-900, -380, 460).tolist(), "target": P(0, -60, 0).tolist(), "fov": 106},
}
PARTS = {"nucleus": "Itisnotintherules", "membrane": "Sittinggiant", "cytoplasm": ("Duelling", "layers"), "sky": "Apointtomake"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
