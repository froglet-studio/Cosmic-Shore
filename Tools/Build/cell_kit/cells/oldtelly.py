"""A television on four legs in a clearing, not plugged into anything, and on.

Something in the wood sits down to watch it every evening. The grass in front is quite flat.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird

KEY = "oldtelly"
SEED = 1693
NAME = "Normal Service"
DESCRIPTION = "It has not been plugged in since it was carried out here, and it has never gone off. There is only one programme. Fly in through the screen, which is just the shape of the glass now, and round the core among the valves, then out by the slots at the back where it used to get warm. The aerial is held together with a coat hanger. Mind the owl."
ORIGIN = {
    "maker": "a factory that made pianos until the year before",
    "today": "a light in the open sea is always somebody",
    "needs": "a dead flora with a window in it, that shows whoever sits in front what is on the far side of the cell",
}
U = W.unit(np.array([0.05, 0.99, 0.04]))
G = W.unit(np.array([0.72, 0.0, 0.69]) - U * (np.array([0.72, 0.0, 0.69]) @ U))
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


X0, X1, V0, V1, Z0, Z1 = -640.0, 640.0, -500.0, 480.0, -500.0, 530.0
SC, SW, SH = P(-130, 10, 0), 440.0, 390.0                       # the screen: its middle, and half its size


def rim(a, k=1.0):
    """The bulging square of the tube, `k` times its size."""
    c, s = math.cos(a), math.sin(a)
    r = (abs(c) ** 4 + abs(s) ** 4) ** -0.25
    return SC + S * c * r * SW * k + U * s * r * SH * k


def build(w):
    moss, veneer, brass = W.TEAMS
    def panel(o, d, x, y, x0, x1, y0, y1, n, m, dom, skip=None, thick=9):
        """A flat side: `o` its normal, `d` how far out, tiled n by m along x and y."""
        for i in range(n):
            for j in range(m):
                cx, cy = x0 + (x1 - x0) * (i + 0.5) / n, y0 + (y1 - y0) * (j + 0.5) / m
                p = o * d + x * cx + y * cy
                if skip and skip(cx, cy, i, j):
                    continue
                w.plate(p, o, x, ((y1 - y0) / m * 0.95, thick, (x1 - x0) / n * 0.95), dom(i, j) if callable(dom) else dom)
    grain = lambda i, j: moss if math.sin(0.9 * i + 1) + math.cos(1.3 * j) > 1.45 else veneer
    w.part = "cabinet"
    panel(U, V1, S, G, X0, X1, Z0, Z1, 15, 12, lambda i, j: moss if math.sin(0.8 * i) * math.cos(0.7 * j) > 0.35 else veneer)
    panel(-U, -V0, S, G, X0, X1, Z0, Z1, 15, 12, veneer)
    for z in (-1, 1):
        panel(S * z, X1, G, U, Z0, Z1, V0, V1, 12, 11, grain, lambda x, y, i, j: z < 0 and 7 < i < 10 and 2 < j < 7)
    slots = lambda x, y, i, j: j % 2 and 2 < i < 12 and 1 < j < 12  # where it used to get warm
    panel(-G, -Z0, S, U, X0, X1, V0, V1, 15, 14, veneer, slots)
    w.part = "face"                                             # the front board, round the tube
    def outside(x, y, i, j):
        q = P(x, y, 0) - SC
        return (abs(q @ S) / (SW + 60)) ** 4 + (abs(q @ U) / (SH + 52)) ** 4 < 1
    panel(G, Z1, S, U, X0, X1, V0, V1, 26, 20, veneer, outside)
    w.part = "edge"
    for y in (V0, V1):
        w.rod([P(x, y, Z1 + 16) for x in np.linspace(X0, X1, 20)], 40, 34, 60, brass, normal=G)
    for x in (X0, X1):
        w.rod([P(x, y, Z1 + 16) for y in np.linspace(V0, V1, 15)], 40, 34, 60, brass, normal=G)
    w.part = "tube"
    for k_, g, wd, dom in ((1.05, Z1 + 26, 40, brass), (0.98, Z1 + 6, 26, moss), (0.93, Z1 - 40, 30, brass)):
        an = np.linspace(0, math.tau, 53)
        for a, b in zip(an, an[1:]):
            p, q = rim(a, k_), rim(b, k_)
            w.plate((p + q) / 2 + G * g, G, W.unit(q - p), (wd, 24, np.linalg.norm(q - p) * 0.94), dom)
    w.part = "glass"                                            # what is left of it, in the corners
    for a in (0.79, 2.36, 3.93, 5.50):
        for q in range(3):
            p = rim(a + 0.10 * (q - 1), 0.84 - 0.03 * (q == 1))
            w.plate(p + G * (Z1 + 34), W.unit(G + (p - SC) / 1800), W.unit(p - SC), (46, 11, 92), moss)
    # the knobs, the cloth over the speaker
    w.part = "knobs"
    for v, r in ((300, 74), (110, 74), (-40, 34)):
        for x in ((490,) if r > 40 else (450, 530)):
            c = P(x, v, Z1 + 20)
            T.turned(w, c, G, lambda t: (r * (1 - 0.18 * t), 62 * t), 14, 2, brass, thick=14)
            w.plate(c + G * 70, G, W.unit(U + S * 0.4 * (v / 300)), (26, 20, r * 1.5), brass)
            for q in range(12):
                o = T.round_about(G, math.tau * q / 12)
                if r > 40:
                    w.plate(c + o * (r + 26) + G * 6, G, o, (9, 14, 22), moss)
    for k in range(9):
        w.plate(P(490, -130 - 38 * k, Z1 + 30), G, S, (18, 22, 230), brass)
    # the legs, the aerial and the coat hanger
    w.part = "legs"
    for x in (-1, 1):
        for g in (-1, 1):
            a, b = P(x * 500, V0 - 10, g * 390 + 15), P(x * 610, -900, g * 470 + 15)
            L = [a + (b - a) * t for t in np.linspace(0, 1, 8)]
            T.stem(w, [p for p in L if np.linalg.norm(p) < 1140], lambda t: 46 - 22 * t, 7, 58, brass, thick=14)
    w.part = "aerial"
    c = P(120, V1 + 40, 60)
    T.turned(w, c - U * 30, U, lambda t: (120 * math.cos(1.4 * t), 100 * math.sin(1.4 * t)), 13, 4, brass, thick=13)
    for z in (-1, 1):
        b = P(120 + z * 470, 960, 60 - 40 * z)
        w.rod([c + U * 60 + (b - c - U * 60) * t for t in np.linspace(0.05, 1, 12)], 17, 17, 50, brass)
        w.plate(b, G, U, (30, 30, 30), veneer)
    h = [P(10, 830, 60), P(130, 960, 60), P(250, 830, 60), P(10, 830, 60)]
    for a, b in zip(h, h[1:]):
        w.rod([a + (b - a) * t for t in np.linspace(0.04, 0.96, 6)], 14, 14, 34, veneer)
    w.rod([P(130 + 34 * math.sin(a), 990 - 34 * math.cos(a), 60) for a in np.linspace(0, 4.6, 8)], 13, 13, 20, veneer)
    w.part = "valves"                                           # still glowing, all round the core
    for k in range(10):
        a = math.tau * (k + 0.5) / 10
        c = P(545 * math.cos(a) * (1.0 if abs(math.cos(a)) > 0.3 else 1.4), V0 + 20, 400 * math.sin(a) - 20)
        T.turned(w, c, U, lambda t: (36 * min(1, 4.2 * (1 - t) + 0.1), 130 * t), 9, 4, moss if k % 2 else brass, thick=12)
    w.part = "owl"                                              # it does not think much of the programme
    c = P(-440, V1 + 130, 250)
    T.turned(w, c, U, lambda t: (92 * math.sin(math.pi * (0.10 + 0.78 * t)) ** 0.6, 250 * (t - 0.45)), 13, 7, brass, thick=13)
    for z in (-1, 1):
        w.ring(c + U * 74 + S * z * 40 + G * 84, G, 32, 20, 16, 9, veneer)
        T.leaf(w, c + U * 118 + S * z * 46 + G * 20, W.unit(U + S * z * 0.6), G, 74, 36, brass, thick=12)
        T.leaf(w, c + S * z * 96 + U * 40, W.unit(-U + S * z * 0.1), S * z, 190, 84, veneer, fold=0.3, thick=13)
    w.plate(c + U * 48 + G * 100, W.unit(G + U * 0.4), U, (18, 22, 38), veneer)
    # an audience of seats: stumps, and the flat grass
    w.part = "stumps"
    for k in range(5):
        s, g = -520 + 260 * k, 905 - 60 * abs(k - 2)
        f = P(s, land(s, g), g)
        T.turned(w, f, U, lambda t: (74 - 12 * t, 96 * t), 12, 2, veneer, thick=14)
        w.ring(f + U * 100, U, 40, 13, 24, 12, brass, face="axis")
    w.part = "ground"
    floor(w, moss, 540, 0.5)
    w.part = "ferns"
    for k in range(22):
        a_ = 2.4 * k + 0.3
        r = 860 + 100 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1080 and clear(p, 280) and g < 500:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 180, moss)
    w.part = "trees"
    for k, (a_, H) in enumerate(((3.75, 1200), (4.3, 1250), (4.9, 1300), (5.5, 1200))):
        s, g = 985 * math.cos(a_), 985 * math.sin(a_)
        tree(w, P(s, land(s, g), g), H, 48, veneer, moss, k, low=0.42, n=22, L=210)
    for d in T.spread(14, 311, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(330, 200, 1070).tolist(), "target": P(0, 30, 0).tolist(), "fov": 112},
    "front": {"pos": P(-430, -230, 1010).tolist(), "target": P(-40, 20, 0).tolist(), "fov": 108},
    "side": {"pos": P(-1060, 260, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 108},
    "aerial": {"pos": P(640, 860, 330).tolist(), "target": P(0, 130, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Satellites", "membrane": "Telegraph", "cytoplasm": ("Spore", "layers"), "sky": "Horizon"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Wisp", "Time"), ("Gecko", "Mass"))]
HIVES = []
