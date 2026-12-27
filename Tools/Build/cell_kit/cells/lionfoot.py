"""A bath with lion's feet, standing in a wood, full.

There is no house. There are taps. It is still warm.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird

KEY = "lionfoot"
SEED = 1723
NAME = "Do Not Disturb"
DESCRIPTION = "There was going to be a house round it. They put the bath in first, because of the size of the door, and then the money ran out. It has never been cold. The core is in up to the neck. Come down through the steam, round the core under the bubbles, and leave by the plug hole, which is bigger than it was. Take care on the bath mat. It is a pond."
ORIGIN = {
    "maker": "a foundry, on the four feet of a lion it had never seen",
    "today": "a cell holds its own warmth and nobody knows where from",
    "needs": "a living flora of froth, that grows on anything warm and is gone if you look closely",
}
U = W.unit(np.array([0.06, 0.99, -0.1]))
G = W.unit(np.array([0.7, 0.03, 0.71]) - U * (np.array([0.7, 0.03, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 860.0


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



def tub(u, a, r=0.0):
    """The bath: `u` from the bottom (0) to the lip (1), `a` round it. One end is steep, for the taps, and one leans back."""
    c, s = math.cos(a), math.sin(a)
    q = math.sin(u * math.pi / 2) ** 0.62
    x = (780 if c < 0 else 660) * q * (1 + 0.05 * u) + r
    y = 520 * q * (1 + 0.05 * u) + r
    lift = (190 if c < 0 else 40) * abs(c) ** 2.2 * u ** 3
    return P(x * c, -560 + 640 * (1 - math.cos(u * math.pi / 2)) ** 0.9 + lift, y * s)


def build(w):
    foam, enamel, brass = W.TEAMS
    n = 58
    an = np.linspace(0, math.tau, n + 1)
    us = np.linspace(0.20, 1, 13)
    w.part = "bath"
    T.sheet(w, lambda u, a: tub(u, a), us, an, enamel, thick=12, skip=lambda i, j: (i * 7 + j * 5) % 53 == 0 or (i in (4, 5, 6) and j in (12, 13, 14, 15) and (i + j) % 3))
    w.part = "lip"
    for k in range(76):
        a, b = math.tau * k / 76, math.tau * (k + 1) / 76
        p, q = tub(1, a, 26), tub(1, b, 26)
        o = W.unit(np.cross(q - p, U))
        w.plate((p + q) / 2, W.unit(U + (p - U * (p @ U)) / 1600), W.unit(q - p), (76, 30, np.linalg.norm(q - p) * 0.95), brass)
    w.part = "feet"
    for x, z in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        a, b = P(x * 440, -470, z * 330), P(x * 560, -850, z * 410)
        path = [a + (b - a) * t + P(x * 90, 0, z * 70) * math.sin(math.pi * t) for t in np.linspace(0, 1, 8)]
        T.stem(w, path, lambda t: 78 - 42 * t + 40 * max(0, t - 0.8) * 4, 9, 54, brass, thick=15)
        h = W.unit(P(x, 0, z * 0.8))
        for q in (-1, 0, 1):                                    # toes, and a claw each
            d = W.unit(h + np.cross(U, h) * 0.5 * q)
            c = b + d * 62 - U * 14
            T.turned(w, c, d, lambda t: (34 * math.sin(math.pi * (0.14 + 0.72 * t)), 78 * (t - 0.4)), 8, 4, brass, thick=13)
            w.plate(c + d * 62 - U * 12, U, d, (13, 14, 34), enamel)
        for q in range(3):
            T.leaf(w, a + P(x * 40, 40 - 60 * q, z * 30), W.unit(P(x * (0.5 + 0.3 * q), 1 - 0.6 * q, z * (0.4 + 0.3 * q))), W.unit(P(x, 0.2, z)), 130, 60, brass, fold=0.35, thick=13)
    # the taps, on a pipe that comes up out of the ground and is not joined to anything
    w.part = "taps"
    for z in (-1, 1):
        s, g = 800, z * 130
        w.rod([P(s, v, g) for v in np.linspace(land(s, g), 330, 15)], 40, 40, 74, brass)
        c = P(s, 370, g)
        T.turned(w, c, U, lambda t: (46, 90 * t - 40), 10, 3, brass, thick=14)
        for q in range(4):
            o = T.round_about(U, math.tau * q / 4 + 0.4)
            w.rod([c + U * 74 + o * r for r in (16, 50, 84)], 24, 22, 32, brass)
            T.turned(w, c + U * 74 + o * 100, o, lambda t: (20, 24 * t - 12), 7, 2, enamel, thick=12)
    w.rod([P(800, 250, v) for v in np.linspace(-100, 100, 5)], 38, 38, 46, brass)
    path = [P(800 - 230 * t, 250 + 210 * math.sin(2.5 * t), 0) for t in np.linspace(0, 1, 9)]
    T.stem(w, path, lambda t: 40 - 6 * t, 9, 40, brass, thick=13)
    end = path[-1]
    for k in range(3):                                          # and it drips
        T.turned(w, end - U * (60 + 80 * k) - S * 6 * k, U, lambda t: (17 * math.sin(math.pi * (0.08 + 0.86 * t)) * (1.2 - 0.6 * t), 48 * (t - 0.5)), 7, 4, foam, thick=11)
    # the bubbles: heaps of them round the core, a beard over the side, and some that have got away
    w.part = "foam"
    def bubble(c, r, dom, k):
        if np.linalg.norm(c) - r < 440 or np.linalg.norm(c) + r > 1150:
            return
        T.turned(w, c, W.unit(c + U * 300), lambda t: (r * math.sin(math.pi * (0.08 + 0.84 * t)), -r * math.cos(math.pi * (0.08 + 0.84 * t))), 6 + int(r / 14), 3 + int(r / 24), dom, thick=11, k=0.7 * k)
    for k in range(48):
        a = 2.4 * k
        x = 0.72 + 0.24 * ((k * 0.618) % 1)
        p = tub(1.0, a) * np.array([1, 1, 1])
        q = U * (p @ U) + (p - U * (p @ U)) * x
        bubble(q + U * (26 + 44 * abs(math.sin(3 * k))), 46 + 30 * abs(math.sin(1.7 * k)), foam, k)
    for k in range(12):
        a = 1.9 + 0.05 * k
        p = tub(1.0 - 0.045 * k * 0.5, a, 76)
        bubble(p - U * 9 * k, 58 - 1.6 * k, foam, k)
    w.part = "steam"
    for k in range(15):
        a = 2.4 * k + 1
        t = (k + 1) / 15
        bubble(T.round_about(U, a) * (330 + 180 * math.sin(2 * k)) + U * (400 + 590 * t), 58 - 26 * t, foam if k % 3 else brass, k)
    w.part = "duck"
    c = P(-560, 190, 240)
    T.turned(w, c, U, lambda t: (92 * math.sin(math.pi * (0.16 + 0.66 * t)), 110 * t - 40), 13, 5, brass, thick=13)
    h = W.unit(S * 0.7 + G * 0.7)
    T.turned(w, c + U * 112 + h * 40, U, lambda t: (56 * math.sin(math.pi * (0.10 + 0.80 * t)), 100 * t - 40), 11, 5, brass, thick=13)
    for z in (-1, 1):
        w.plate(c + U * (118 + 8 * z) + h * 112, W.unit(U * z + h * 0.2), h, (46, 13, 46), enamel)
        w.plate(c + U * 146 + h * 74 + np.cross(U, h) * z * 38, W.unit(h + np.cross(U, h) * z), U, (15, 14, 15), foam)
        T.leaf(w, c + U * 30 + np.cross(U, h) * z * 92 + h * 20, W.unit(-h + U * 0.5), np.cross(U, h) * z, 110, 60, brass, fold=0.3, thick=12)
    w.part = "towel"                                            # over a bough, where nobody can reach it
    a, b = P(-900, 420, -430), P(-330, 560, -760)
    L = [a + (b - a) * t + U * 60 * math.sin(3 * t) for t in np.linspace(0, 1, 11)]
    L = [p for p in L if np.linalg.norm(p) < 1130]
    w.rod(L, 40, 36, 66, brass)
    x = W.unit(b - a)
    y = W.unit(np.cross(U, x))
    T.sheet(w, lambda u, v: a + (b - a) * (0.30 + 0.45 * v) + U * (100 - 430 * abs(u - 0.4)) + y * (70 * (u - 0.4) * 2 + 18 * math.sin(9 * v)), np.linspace(0, 1, 9), np.linspace(0, 1, 7), lambda i, j: foam if j in (1, 4) else enamel, thick=13)
    w.part = "ground"
    pond = lambda s, g: math.hypot((s + 60) / 330, (g - 800) / 170) < 1
    for m_ in range(540):
        a_, r = m_ * W.GOLDEN + 0.3, 1105 * math.sqrt((m_ + 0.5) / 540)
        s, g = r * math.cos(a_), r * math.sin(a_)
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        if pond(s, g):
            up = U
        w.plate(P(s, land(s, g), g), up, T.round_about(U, 1.3 * m_), (62, 13, 66), enamel if pond(s, g) else foam)
        if m_ % 48 == 0:
            w.sow(P(s, land(s, g), g) + up * 14, up, W.BED)
    w.part = "ferns"
    for k in range(26):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not pond(s, g) and abs(g) > 200:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, foam)
    w.part = "trees"
    for k, (a_, H) in enumerate(((3.75, 1250), (4.35, 1300), (4.95, 1300), (5.55, 1200))):
        s, g = 985 * math.cos(a_), 985 * math.sin(a_)
        tree(w, P(s, land(s, g), g), H, 48, brass, foam, k, low=0.42, n=20, L=210)
    for d in T.spread(14, 347, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-200, 190, 1100).tolist(), "target": P(0, -40, 0).tolist(), "fov": 114},
    "taps": {"pos": P(-1000, 420, 230).tolist(), "target": P(0, 30, 0).tolist(), "fov": 108},
    "feet": {"pos": P(560, -560, 800).tolist(), "target": P(0, -130, 0).tolist(), "fov": 108},
    "steam": {"pos": P(430, 960, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Bathtime", "membrane": "Spiders", "cytoplasm": ("Bathnight", "layers"), "sky": "Overgrown"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
