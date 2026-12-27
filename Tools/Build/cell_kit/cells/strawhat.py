"""A straw hat put down in a hayfield on a hot afternoon.

Straw is only grass that somebody has plaited, and the grass has recognised it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "strawhat"
SEED = 1511
NAME = "The Straw Hat"
DESCRIPTION = "Put down in the long grass at lunchtime, and the meadow has been lifting it a little higher every day to see what is under it. The core is. Fly in low beneath the brim among the poppy stalks, go up into the crown and round, and leave by the hole that something has been nibbling. Then follow the ribbon."
ORIGIN = {
    "maker": "a plaiter, eleven yards of wheat straw, and one hot day",
    "today": "a flora that is cut is gone, and what was made of it is nobody's",
    "needs": "a dead flora that keeps the shape it was woven into, and living ones that come up through it",
}
U = W.unit(np.array([0.1, 0.99, 0.07]))
G = W.unit(np.array([0.78, 0.0, 0.62]) - U * (np.array([0.78, 0.0, 0.62]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


BRIM = -250.0


def crown(a, t, r=0.0):
    """The crown, from the band (0) over the shoulder to the middle of the top (1), with a dent in it."""
    x = min(1.0, t / 0.62)
    q = 560 - 40 * x if t < 0.62 else 520 * math.cos((t - 0.62) / 0.38 * math.pi / 2) ** 0.7
    v = BRIM + 660 * x if t < 0.62 else BRIM + 660 + 95 * math.sin((t - 0.62) / 0.38 * math.pi / 2)
    v -= 70 * max(0.0, math.cos(a)) ** 6 * max(0, t - 0.5)
    return P((q + r) * math.cos(a) * 1.06, v + (r if t > 0.8 else 0), (q + r) * math.sin(a))


def brim(a, t, r=0.0):
    q = 575 + 480 * t
    v = BRIM - 20 + (70 * math.sin(2 * a + 0.6) + 34 * math.sin(5 * a)) * t ** 1.5 + 40 * t * t + r
    return P(q * math.cos(a) * 1.03, v, q * math.sin(a))


def poppy(w, c, n, r, petal, heart):
    """Four broad petals in a bowl, two and two."""
    for q in range(4):
        o = T.round_about(n, math.pi / 2 * q)
        h = W.unit(o + n * (0.45 if q % 2 else 0.75))
        w.plate(c + h * r * 0.56, W.unit(n - o * 0.6), h, (r * 0.98, 11, r * 0.86), petal)
    w.plate(c + n * r * 0.20, n, T.round_about(n, 0.4), (r * 0.26, r * 0.2, r * 0.26), heart)


def build(w):
    grass, ribbon, straw = W.TEAMS
    N = 72
    an = np.linspace(0, math.tau, N + 1)
    bite = [(1.15, 0.50, 0.17), (4.2, 0.72, 0.12)]
    w.part = "crown"
    T.sheet(w, lambda t, a: crown(a, t), np.linspace(0.0, 0.97, 19), an, lambda i, j: ribbon if 1 <= i <= 4 else straw, thick=10, fill=0.90,
            skip=lambda i, j: any(math.hypot((((an[j] - b) + math.pi) % math.tau - math.pi) * 0.62, (i + 0.5) / 19 - t) < q for b, t, q in bite))
    w.part = "brim"
    T.sheet(w, lambda t, a: brim(a, t), np.linspace(0, 1, 11), an, straw, thick=11, fill=0.88, skip=lambda i, j: i in (4, 5, 6) and j in (30, 31, 32, 33) or i > 6 and 50 <= j <= 52)
    w.part = "plait"                                            # the last round of the plait, coming loose at one place
    for i in range(96):
        a = math.tau * i / 96
        if 4.30 < a < 4.62:
            continue
        o = W.unit(brim(a, 1.0) - brim(a, 0.9))
        x = W.unit(brim(a + 0.03, 1.0) - brim(a - 0.03, 1.0))
        w.plate(brim(a, 1.0) + o * 24, U, W.unit(x + o * 0.8 * (-1) ** i), (24, 18, 70), straw)
    for k in range(5):
        a = 4.30 + 0.08 * k
        p = brim(a, 0.95)
        o = W.unit(p)
        w.rod([p + (o * 0.4 - U * (0.8 - 0.35 * k) + S * 0.3 * (k - 2)) * x for x in (0, 40, 80, 120)], 14, 10, 38, straw)
    # the bow, its two tails, and what somebody stuck in the band
    w.part = "bow"
    b = crown(0.55, 0.14, 40)
    o = W.unit(P(math.cos(0.55), 0, math.sin(0.55)))
    x = np.cross(U, o)
    for z in (-1, 1):
        f = lambda t, q: b + x * z * (20 + 230 * math.sin(math.pi * t) ** 0.8) + U * (190 * (t - 0.42)) + o * (20 + 50 * math.sin(math.pi * t) + 62 * q)
        T.sheet(w, f, np.linspace(0.04, 0.96, 10), np.linspace(0, 1, 3), ribbon, thick=19)
        g = lambda t, q: b + o * (40 + 500 * t) + x * z * (30 + 210 * t + 80 * q) - U * (20 + 40 * math.sin(math.pi * t) * -1 + 330 * max(0, t - 0.72) * 2.2 - 24 * math.sin(9 * t))
        T.sheet(w, g, np.linspace(0, 1.0, 15), np.linspace(0, 1, 3), ribbon, thick=19, skip=lambda i, j: False)
    w.plate(b + o * 44, o, U, (74, 44, 82), grass)
    w.part = "posy"
    for k in range(11):
        a = 0.55 + (0.42 + 0.10 * k)
        c = crown(a, 0.16, 34)
        out = W.unit(P(math.cos(a), 0, math.sin(a)))
        tip = c + U * (230 + 60 * math.sin(k * 2.0)) + out * (70 + 30 * math.sin(k)) + np.cross(U, out) * 60 * math.sin(k * 1.3)
        w.rod([c + (tip - c) * t for t in np.linspace(0, 1, 6)], 13, 13, 46, grass)
        if k % 3 == 0:
            poppy(w, tip, W.unit(tip - c + out * 90), 74, ribbon, grass)
        else:                                                   # an ear of wheat
            d = W.unit(tip - c)
            for q in range(7):
                for z in (-1, 1):
                    h = W.unit(d + np.cross(d, out) * z * 0.6)
                    w.plate(tip + d * 20 * q + h * 16, out, h, (15, 13, 34), straw)
    # the meadow: long grass and poppies, that have got their shoulders under the brim
    w.part = "grass"
    k = 0
    for m in range(560):
        a, r = m * W.GOLDEN, 120 + 900 * math.sqrt((m + 0.5) / 560)
        s, g = r * math.cos(a), r * math.sin(a)
        lo = -min(900 + 24 * math.sin(s / 130) * math.cos(g / 110), math.sqrt(1135 ** 2 - r * r))
        under = r < 1010
        H = (BRIM - 60 - lo) * (0.62 + 0.30 * abs(math.sin(m * 1.7))) if under else 520 + 230 * abs(math.sin(m * 1.7))
        lean = P(math.cos(a), 0, math.sin(a)) * (0.10 if under else -0.05) + S * 0.18 + T.round_about(U, m) * 0.10
        f = lambda t: P(s, lo, g) + U * H * t + lean * H * t * t
        if not (clear(f(1.0), 210) and clear(f(0.5), 210)):
            continue
        kind = m % 9
        w.rod([f(t) for t in np.linspace(0, 1, 5)], 22 if kind else 15, 9, H / 4.3, grass, taper=lambda t: 1.25 - (0.8 if kind else 0.2) * t)
        if kind == 0 and np.linalg.norm(f(1.0)) > 520:
            poppy(w, f(1.0), W.unit(U + lean * 2 + P(math.cos(a), 0, math.sin(a)) * 0.5), 62 + 14 * math.sin(m), ribbon if m % 2 else straw, grass)
        elif kind == 4:
            w.plate(f(1.0) + U * 30, S, W.unit(U + lean), (20, 20, 74), straw)
        if m % 70 == 0:
            w.sow(P(s, lo + 14, g), U, W.BED)
    w.part = "turf"
    for m in range(260):
        a, r = m * W.GOLDEN, 700 * math.sqrt((m + 0.5) / 260)
        s, g = r * math.cos(a), r * math.sin(a)
        w.plate(P(s, -min(915 + 24 * math.sin(s / 130) * math.cos(g / 110), math.sqrt(1140 ** 2 - r * r)), g), W.unit(U + 0.2 * T.round_about(U, m)), T.round_about(U, 2 * m), (50, 15, 60), grass)
    # a bird on the crown, and a ladybird walking the brim
    w.part = "bird"
    bird(w, crown(3.4, 0.86, 62) + U * 14, W.unit(S + G * 0.4), U, 150, grass, ribbon, -0.6)
    w.part = "ladybird"
    c = brim(1.75, 0.55, 60)
    T.turned(w, c - U * 40, U, lambda v: (92 * math.cos(v * math.pi / 2 * 0.94), 74 * math.sin(v * math.pi / 2)), 12, 4, lambda i, j: grass if (i * 5 + j * 3) % 7 == 0 or i in (0, 6) else ribbon, thick=12)
    for d in T.spread(14, 161, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(560, 330, 900).tolist(), "target": P(0, -60, 0).tolist(), "fov": 112},
    "under": {"pos": P(330, -560, 900).tolist(), "target": P(0, -30, 0).tolist(), "fov": 108},
    "within": {"pos": P(-420, -520, -260).tolist(), "target": P(120, 160, 60).tolist(), "fov": 108},
    "above": {"pos": P(-360, 950, 470).tolist(), "target": P(20, 0, 0).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Boots", "membrane": "Viewfromuphere", "cytoplasm": ("Threshing", "layers"), "sky": "Somewhereelse"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("LeafInsect", "Mass"), ("Hummingbird", "Charge"))]
HIVES = []
