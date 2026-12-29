"""A concertina left on a log between two tunes, still a little open.

It breathes. That is the wind, mostly.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "concertina"
SEED = 1721
NAME = "One More for the Road"
DESCRIPTION = "They danced till the lantern went out, and somebody put it down for a minute to look for their boots. It has six sides, thirty buttons and one tune left in it. Go in through the fretwork at either end, where the breath comes out, round the core inside the pleats, and out by the other hand. The mushrooms have come up exactly where everybody was standing."
ORIGIN = {
    "maker": "a maker of telescopes, who found he liked the wheeze",
    "today": "every creature in a cell keeps the time of its own element",
    "needs": "a living flora that opens and shuts, and sounds different going out from coming in",
}
U = W.unit(np.array([0.16, 0.97, 0.1]))
G = W.unit(np.array([0.73, -0.04, 0.68]) - U * (np.array([0.73, -0.04, 0.68]) @ U))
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


R = 575.0


def spine(t):
    """The middle of the bellows from one hand (-1) to the other (1): it sags open at the top, like a smile upside down."""
    a = t * 0.62
    return S * 760 * math.sin(a) / math.sin(0.62) * 0.92 + U * (760 * (math.cos(a) - 1) * 0.9 + 20), W.unit(S * math.cos(a) - U * math.sin(a))


def corner(t, k, r):
    c, d = spine(t)
    e = np.cross(d, G)
    a = math.tau * k / 6 + math.pi / 6
    return c + (e * math.cos(a) + G * math.sin(a)) * r


def build(w):
    moss, bell, wood = W.TEAMS
    # the bellows: six sides, folded
    w.part = "bellows"
    n = 22
    ts = np.linspace(-0.80, 0.80, n + 1)
    for k in range(6):
        def f(t, v, k=k):
            i = round((t + 0.80) / 1.6 * n)
            r = R + (46 if i % 2 else -34)
            return corner(t, k, r) * (1 - v) + corner(t, k + 1, r) * v
        T.sheet(w, f, ts, np.linspace(0.02, 0.98, 8), lambda i, j: moss if i % 6 == 3 else bell, thick=11, skip=lambda i, j, k=k: k == 1 and 7 < i < 14 and 1 < j < 5 and (i + j) % 7 != 0)
    w.part = "corners"                                          # leather on every fold
    for k in range(6):
        for i in range(1, n, 2):
            p = corner(ts[i], k, R + 62)
            c, d = spine(ts[i])
            w.plate(p, W.unit(p - c), d, (44, 14, 52), wood)
    # the two ends: a frame, a fretted plate, buttons, a strap
    for z in (-1, 1):
        w.part = "frames"
        c0, d = spine(z * 0.86)
        d = d * z
        e = np.cross(d, G)
        for off, r, wd, th, dom in ((0, R + 30, 104, 40, wood), (88, R + 14, 40, 34, bell)):
            for k in range(6):
                a, b = math.tau * k / 6 + math.pi / 6, math.tau * (k + 1) / 6 + math.pi / 6
                p, q = c0 + d * off + (e * math.cos(a) + G * math.sin(a)) * r, c0 + d * off + (e * math.cos(b) + G * math.sin(b)) * r
                for j in range(8):
                    m = p + (q - p) * (j + 0.5) / 8
                    o = W.unit((p + q) / 2 - c0 - d * off)
                    w.plate(m, o, W.unit(q - p), (wd, th, np.linalg.norm(q - p) / 8 * 0.95), dom)
        w.part = "fret"                                         # cut into leaves, so that it can breathe
        c = c0 + d * 60
        for ring_, m, L in ((455, 18, 150), (285, 12, 130)):
            for k in range(m):
                a = math.tau * (k + 0.5) / m
                o = e * math.cos(a) + G * math.sin(a)
                T.leaf(w, c + o * (ring_ - L / 2), W.unit(o + np.cross(d, o) * 0.35), d, L, L * 0.46, wood, fold=0.12, thick=14)
        for r, m, wd in ((375, 34, 22), (205, 20, 22), (548, 48, 26)):
            for k in range(m):
                a = math.tau * k / m
                o = e * math.cos(a) + G * math.sin(a)
                rr = r if r < 500 else (R + 6) * math.cos(math.pi / 6) / math.cos(((a - math.pi / 6) % (math.pi / 3)) - math.pi / 6) - 40
                w.plate(c + o * rr, d, np.cross(d, o), (wd, 18, math.tau * r / m * 0.9), wood)
        w.part = "buttons"
        for i in range(3):
            for j in range(5):
                p = c + e * (-150 + 92 * i) + G * (-190 + 95 * j)
                if np.linalg.norm(p) < 1120:
                    T.turned(w, p, d, lambda t: (25, 62 * t), 8, 2, moss, thick=12)
        w.part = "strap"
        w.rod([c + e * 330 + G * 330 * v + d * (70 + 160 * (1 - v * v)) for v in np.linspace(-1, 1, 13)], 92, 16, 62, bell, normal=d)
    # the log it sits on
    w.part = "log"
    path = [P(x, -690 - 30 * math.sin(x / 400), 60 + 0.12 * x) for x in np.linspace(-860, 860, 25)]
    path = [p for p in path if np.linalg.norm(p) < 1110]
    T.stem(w, path, lambda t: 108 + 10 * math.sin(9 * t), 13, 70, wood, thick=13, furrow=0.10)
    for p, z in ((path[0], -1), (path[-1], 1)):
        for r in (30, 62, 92):
            w.ring(p, S, r, 15, 14, round(r / 3.4), moss, face="axis")
    # a ring of mushrooms, two by two
    w.part = "dancers"
    for k in range(26):
        a = math.tau * k / 26
        r = 880 + 34 * (-1) ** k
        s, g = r * math.cos(a), r * math.sin(a)
        f = P(s, land(s, g), g)
        up = W.unit(U - P(s, 0, g) / 2600 + T.round_about(U, a + 1.6) * 0.22 * (-1) ** k)
        H, q = 120 + 40 * math.sin(2.1 * k), 62 + 18 * math.sin(1.7 * k)
        if np.linalg.norm(f + up * H) > 1130 or not clear(f + up * H, 250):
            continue
        w.rod([f + up * H * t for t in np.linspace(0, 1, 5)], 26, 26, H / 4.2, wood)
        T.turned(w, f + up * H, up, lambda t: (q * math.cos(1.46 * t) * 1.15, q * 0.9 * math.sin(1.46 * t)), 12, 5, lambda i, j: moss if (3 * i + 5 * j) % 11 == 0 else bell, thick=13)
    w.part = "lantern"                                          # gone out
    c = P(-330, 0, 830)
    c = P(-330, land(-330, 830) + 40, 830)
    for v in (0, 170):
        w.ring(c + U * v, U, 62, 24, 26, 14, wood)
    for k in range(6):
        o = T.round_about(U, math.tau * k / 6)
        w.rod([c + o * 60 + U * v for v in (10, 60, 110, 160)], 13, 13, 46, wood)
    T.turned(w, c + U * 184, U, lambda t: (66 * (1 - t) + 8, 60 * t), 11, 3, wood, thick=12)
    w.rod([c + U * (190 + 110 * math.sin(a)) + S * 74 * math.cos(a) for a in np.linspace(0, math.pi, 10)], 13, 13, 30, wood)
    w.part = "boots"
    for x, a in ((330, 0.4), (470, 1.0)):
        g = 800
        b = P(x, land(x, g), g)
        h = T.round_about(U, a)
        T.turned(w, b + U * 30, U, lambda t: (44 + 8 * t, 150 * t), 11, 4, bell, thick=13)
        T.turned(w, b + U * 34 + h * 20, h, lambda t: (40 * math.sin(math.pi * (0.25 + 0.68 * t)), 130 * t), 10, 4, bell, thick=13)
    w.part = "ground"
    floor(w, moss, 540, 0.9)
    w.part = "ferns"
    for k in range(20):
        a_ = 2.4 * k + 0.8
        r = 740 + 40 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and abs(g) > 330:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 140, moss)
    w.part = "trees"
    for k, (a_, H) in enumerate(((3.75, 1200), (4.3, 1300), (4.9, 1300), (5.5, 1200))):
        s, g = 985 * math.cos(a_), 985 * math.sin(a_)
        tree(w, P(s, land(s, g), g), H, 48, moss, moss, k, low=0.42, n=20, L=210)
    for d in T.spread(14, 337, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(200, 160, 1100).tolist(), "target": P(0, -30, 0).tolist(), "fov": 114},
    "end": {"pos": P(1050, 130, 330).tolist(), "target": P(0, -20, 0).tolist(), "fov": 108},
    "over": {"pos": P(-430, 900, 480).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
    "log": {"pos": P(-700, -400, 760).tolist(), "target": P(0, -90, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "MusicBox", "membrane": "Northwind", "cytoplasm": ("Concerto", "layers"), "sky": "Intothewind"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Wisp", "Time"), ("TreeFrog", "Mass"))]
HIVES = []
