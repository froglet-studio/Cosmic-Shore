"""A set of pipes: nine reeds cut to nine lengths, bound side by side, and hung over the water they grew in.

He chased her as far as the river and she became the reeds. He cut them, because of the sound they made when he sighed.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird

KEY = "ninereeds"
SEED = 1553
NAME = "Nine Reeds"
DESCRIPTION = "Nine reeds, nine lengths, bound with bark and wax and left hanging where they were cut. The wind still knows the tune. Go up the long one, which is lowest, and down the short one, which is highest, and take the seven between in any order you like. The core has the seat of the player. Every breath goes up in a ribbon, and you can ride that too."
ORIGIN = {
    "maker": "somebody with goat's feet, who was sorry",
    "today": "the wind of a cell goes past everything and says nothing",
    "needs": "a dead flora with a throat, that sounds when a pilot goes through it, lower the longer it is",
}
U = W.unit(np.array([0.1, 0.99, 0.03]))
G = W.unit(np.array([0.55, 0.0, 0.83]) - U * (np.array([0.55, 0.0, 0.83]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


N, R, r0 = 9, 652.0, 102.0
TOP = 470.0
STEP = 2 * r0 * 1.045 / R


def seat(i):
    a = -math.pi / 2 + (i - (N - 1) / 2) * STEP
    return P(R * math.cos(a), 0, R * math.sin(a)), a


def low(i):
    return -800 + 118 * i * (1 - 0.018 * i)


def water(s, g):
    r = math.hypot(s, g)
    return -min(700.0, math.sqrt(max(1.0, 1140 ** 2 - r * r)))


def build(w):
    leaf_, bark, reed = W.TEAMS
    # the nine, each a tube with its knots showing
    for i in range(N):
        w.part = f"reed{i + 1}"
        c, a = seat(i)
        own = leaf_ if i % 2 else reed                          # a green one, then a ripe one
        lo, hi = low(i), TOP + 26 * math.sin(i * 1.7)
        m = max(6, round((hi - lo) / 74))
        T.turned(w, c, U, lambda t: (r0 - 4 + 3 * math.cos(t * m * math.pi), lo + (hi - lo) * t), 13, m, own, thick=15, fill=0.94,
                 skip=lambda p, q: (p + 2 * i) % 13 == 0 and q == m // 2)
        for q in range(1, 9):                                   # knots
            v = lo + 178 * q - 60
            if v < hi - 90:
                w.ring(c + U * v, U, r0 + 9, 20, 17, 13, own)
        w.ring(c + U * (hi + 6), U, r0 - 2, 24, 22, 13, bark)
    # what holds them together: two bindings that go in front of one and behind the next
    w.part = "binding"
    a0, a1 = seat(0)[1] - 0.19, seat(N - 1)[1] + 0.19
    for v in (300, 60):
        for z in (-1, 1):
            f = lambda t, a: P((R + z * (r0 + 28)) * math.cos(a), v + 30 * t + 10 * math.sin(9 * a), (R + z * (r0 + 28)) * math.sin(a))
            T.sheet(w, f, np.linspace(-1, 1, 4), np.linspace(a0, a1, 42), bark, thick=18)
        for i in range(N + 1):                                  # and the lashings between
            a = seat(0)[1] + (i - 0.5) * STEP
            o = P(math.cos(a), 0, math.sin(a))
            for z in (-1, 1):
                w.plate(o * (R + z * (r0 + 44)) + U * v, o, W.unit(U + np.cross(U, o) * 0.5 * z), (26, 18, 100), leaf_ if i % 2 else reed)
    # breath, coming up out of each
    w.part = "breath"
    for i in range(N):
        c, a = seat(i)
        o = P(math.cos(a), 0, math.sin(a))
        x = np.cross(U, o)
        n = 26
        H = 350 + 40 * math.cos(i)
        for z in (0, 1):
            f = lambda t, q: c * (1 - 0.42 * t) + U * (TOP + 60 + H * t) + (x * math.cos(5.5 * t + i + math.pi * z) + o * math.sin(5.5 * t + i + math.pi * z)) * (46 + 20 * t + 40 * q)
            T.sheet(w, f, np.linspace(0, 0.92, n // 2 + 1), np.linspace(0, 1, 2), leaf_ if z else bark, thick=12)
    # ivy that has started down from the top
    w.part = "ivy"
    for i in (0, 1, 3, 5, 8):
        c, a = seat(i)
        for z in (0, 1):
            f = lambda t: c + T.round_about(U, a * 0 + 2.2 * t + 2.6 * z + i) * (r0 + 24) + U * (TOP - 40 - (480 if i < 4 else 260) * t)
            path = [f(t) for t in np.linspace(0, 1, 15)]
            w.rod(path, 13, 12, 44, leaf_)
            for k, p in enumerate(path[1:]):
                n = W.unit(p - c - U * ((p - c) @ U))
                h = W.unit(np.cross(U, n) * (-1) ** k - U * 0.6)
                T.leaf(w, p + h * 8 + n * 8, h, n, 72, 52, leaf_, fold=0.3, thick=13)
    # the river the reeds grew in
    w.part = "river"
    for m in range(330):
        a, r = m * W.GOLDEN, 1110 * math.sqrt((m + 0.5) / 330)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, water(s, g), g)
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 890 else 0))
        if any(math.hypot(*(np.array([(p - seat(i)[0]) @ S, (p - seat(i)[0]) @ G]))) < 145 and low(i) < -690 for i in range(N)):
            continue
        w.plate(p - U * 8, up, W.unit(S + 0.25 * G * math.sin(g / 120)), (24, 12, 92), leaf_)
        if m % 26 == 0:
            w.sow(p + up * 8, up, W.BED)
    w.part = "stubble"                                          # nine cut stumps, and the reeds that were let be
    for k in range(150):
        a = 0.12 + 2.9 * ((k * 0.618) % 1) if k % 5 else -math.pi * ((k * 0.618) % 1)
        r = (640 if k % 5 else 860) + (400 if k % 5 else 220) * ((k * 0.414 + 0.3) % 1)
        if abs(a - math.pi / 2) < 0.80 or -1.45 < a < 0:
            continue
        s, g = r * math.cos(a), r * math.sin(a)
        lo = water(s, g)
        H = 330 + 230 * abs(math.sin(k * 1.3))
        blow = S * 0.24 + T.round_about(U, k) * 0.07
        f = lambda t: P(s, lo + H * t, g) + blow * H * t * t
        if min(np.linalg.norm(f(t) - np.array(q["pos"])) for t in (0.3, 0.6, 0.9, 1.1) for q in SHOTS.values()) < 190 or np.linalg.norm(f(1.25)) > 1130:
            continue
        w.rod([f(t) for t in np.linspace(0, 1, 6)], 17, 14, H / 5.4, leaf_ if k % 3 else reed)
        for q in range(3):
            h = W.unit(S * 0.8 + U * 0.8 + T.round_about(U, k + 2.2 * q) * 0.7)
            T.leaf(w, f(0.25 + 0.2 * q), h, W.unit(np.cross(np.cross(U, h), h)), 150, 24, leaf_, fold=0.2, thick=10)
        for q in range(7):                                      # the plume
            h = W.unit(U * 0.7 + S * 0.9 + T.round_about(U, 2.4 * q) * 0.55)
            w.plate(f(0.94 + 0.03 * q) + h * 30, T.round_about(h, q), h, (15, 11, 66), bark)
    # a kingfisher on the shortest, where the view is
    w.part = "kingfisher"
    c, a = seat(8)
    bird(w, c * 1.0 + U * (TOP + 26 * math.sin(8 * 1.7) + 62) + S * 96, W.unit(G + S * 0.6), U, 190, leaf_, reed, -0.6)
    for d in T.spread(14, 197, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(690, -60, -880).tolist(), "target": P(-40, -20, 0).tolist(), "fov": 112},
    "front": {"pos": P(-120, 130, 1110).tolist(), "target": P(0, 0, -100).tolist(), "fov": 106},
    "within": {"pos": P(90, 560, 560).tolist(), "target": P(-60, -80, -330).tolist(), "fov": 108},
    "outside": {"pos": P(-330, -330, -1030).tolist(), "target": P(0, -20, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Piedpiper", "membrane": "Ducklings", "cytoplasm": ("Waterside", "layers"), "sky": "Rushes"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Charge"), ("Butterfly", "Space"), ("Heron", "Mass"), ("TreeFrog", "Mass"), ("Wisp", "Charge"))]
HIVES = []
