"""A round tent on one pole, in a clearing no bigger than itself.

Canvas is hemp or flax or cotton: a field, stood up on a stick, with a light in it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir as _fir

KEY = "belltent"
SEED = 1373
NAME = "Lights On"
DESCRIPTION = "One tent, one lamp and a great many trees. The lamp is the core, and the whole tent glows with it. Come in between the door flaps, round the light and out at the top where the smoke goes, then follow the ropes down to their pegs. Outside there is a kettle on, and something has come to the edge of the firelight to look."
ORIGIN = {
    "maker": "two people who meant to be home by dark",
    "today": "a light in a wood is a creature with a crystal, or it is nothing",
    "needs": "a plant that spreads one thin leaf over whatever is shining, and keeps the wind off it",
}
U = W.unit(np.array([0.07, 0.99, 0.05]))
G = W.unit(np.array([-0.62, 0.0, 0.78]) - U * (np.array([-0.62, 0.0, 0.78]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



TOP, EAVE, FOOT = 960.0, -400.0, -610.0
N = 48


def cone(a, t, r=0.0):
    """`a` from the door (G), t 0 at the crown to 1 at the eave: canvas sagging between its ropes."""
    k = 60 + 760 * t ** 1.12 + r
    k *= 1 - 0.045 * t * (1 - abs(math.cos(6 * a))) + 0.0
    return P(k * math.sin(a), TOP + (EAVE - TOP) * t, k * math.cos(a))


def build(w):
    wood, trim, cloth = W.TEAMS
    an = np.linspace(0, math.tau, N + 1)
    ts = np.linspace(0.02, 1, 25)

    def door(i, j):
        a = (an[i] + an[i + 1]) / 2
        a = min(a, math.tau - a)
        return j >= 9 and a < 0.05 + 0.42 * (j - 8) / 16
    seam = lambda i: i % 8 == 4
    w.part = "canvas"
    T.sheet(w, cone, an, ts, lambda i, j: trim if j in (0, 1) or seam(i) or j == 23 else cloth, thick=8, fill=0.96, skip=door)
    w.part = "wall"
    f = lambda a, t: P((800 - 6 * t) * math.sin(a), EAVE - 14 + (FOOT - EAVE + 14) * t, (800 - 6 * t) * math.cos(a))
    T.sheet(w, f, an, np.linspace(0, 1, 5), lambda i, j: trim if j == 3 else cloth, thick=8, fill=0.96, skip=lambda i, j: i < 4 or i >= N - 4)
    w.part = "scallop"
    for k in range(2 * N):
        a = (k + 0.5) * math.pi / N
        if min(a, math.tau - a) < 0.44:
            continue
        p = cone(a, 1.0, 20)
        o = W.unit(p - U * (p @ U))
        w.plate(p - U * (28 + 14 * (k % 2)), o, U, (46, 9, 50 + 24 * (k % 2)), trim if k % 2 else cloth)
    # the flaps, drawn back and tied
    w.part = "flap"
    for z in (-1, 1):
        g = lambda u, t: cone(z * (0.05 + 0.44 * t), 0.36 + 0.64 * t, 20) + (S * z * 0.55 + G * 0.9) * (150 * u * math.sin(math.pi * min(1, 0.15 + 0.85 * t)) ** 0.8) + S * z * 60 * u * u
        T.sheet(w, g, np.linspace(0, 1, 5), np.linspace(0, 1, 13), lambda i, j: trim if i == 3 else cloth, thick=9)
    # the crown: a cap, a flag
    w.part = "cap"
    T.turned(w, P(0, TOP - 30, 0), U, lambda v: (float(np.interp(v, [0, .3, 1], [150, 92, 24])), 110 * v), 14, 4, lambda i, j: trim if i % 2 else cloth, thick=10)
    w.rod([P(0, v, 0) for v in np.linspace(1040, 1130, 3)], 18, 18, 44, wood)
    # guy ropes, runners and pegs
    w.part = "rope"
    for k in range(1, 11):
        a = (k + 0.5) * math.tau / 12
        p, q = cone(a, 0.97, 10), P(1010 * math.sin(a), -520, 1010 * math.cos(a))
        if np.linalg.norm(q) > 1150:
            q *= 1150 / np.linalg.norm(q)
        w.rod([p + (q - p) * t - U * 16 * math.sin(math.pi * t) for t in np.linspace(0, 1, 8)], 11, 11, 36, trim)
        w.rod([q + U * 26, q - U * 34], 22, 22, 60, wood)
    # bunting from the crown to two firs
    w.part = "bunting"
    for a in (0.95, -1.05):
        p, q = cone(a, 0.10, 20), P(840 * math.sin(a), 330, 840 * math.cos(a))
        pts = W.resample([p + (q - p) * t - U * 110 * 4 * t * (1 - t) * 0.6 for t in np.linspace(0, 1, 30)], 42)
        w.rod(pts, 8, 8, 42, wood)
        x = W.unit(np.cross(U, q - p))
        for k in range(1, len(pts) - 1):
            w.plate(pts[k] - U * 32, x, U, (34, 8, 50), (trim, cloth, wood)[k % 3])
    # the fire, the kettle on its three sticks, two logs to sit on
    w.part = "fire"
    c = P(330, -650, 830)
    for k in range(9):
        o = T.round_about(U, k * math.tau / 9)
        w.plate(c + o * 74 - U * 14, U, np.cross(U, o), (34, 30, 40), wood)
        h = W.unit(U + o * 0.35 * math.sin(k * 2.2))
        w.plate(c + o * 24 + h * (40 + 8 * (k % 3)), o, h, (20, 10, 80 + 22 * (k % 3)), trim if k % 2 else cloth)
    apex = c + U * 300
    for k in range(3):
        b = c + T.round_about(U, k * math.tau / 3 + 0.5) * 140 - U * 20
        w.rod([b + (apex - b) * t for t in np.linspace(0, 1.08, 9)], 15, 15, 42, wood)
    T.turned(w, c + U * 128, U, lambda v: (float(np.interp(v, [0, .1, .6, .9, 1], [30, 54, 58, 34, 12])), 82 * v), 11, 5, trim, thick=9)
    w.rod([c + U * v for v in np.linspace(222, 290, 3)], 8, 8, 34, trim)
    for a in (0.2, 2.6):
        o = T.round_about(U, a)
        x = np.cross(U, o)
        T.stem(w, [c + o * 190 + x * s - U * 6 for s in np.linspace(-120, 120, 6)], lambda t: 34, 8, 48, wood, thick=11)
    # boots by the door, and a pair of eyes among the trees
    w.part = "boot"
    for z in (0, 1):
        b = P(-330 - 62 * z, -640, 800 - 20 * z)
        T.turned(w, b, U, lambda v: (30 + 6 * v, 110 * v), 8, 3, trim, thick=9)
        w.plate(b + G * 44 + U * 14, U, G, (52, 30, 92), trim)
    # the wood all round, and the ground
    w.part = "fir"
    k = m = 0
    placed = []
    while m < 44 and k < 900:
        a = k * W.GOLDEN
        r = 930 + 130 * ((k * 0.7549) % 1)
        k += 1
        p = P(r * math.sin(a), 0, r * math.cos(a))
        if any(np.linalg.norm(p - q) < 138 for q in placed) or any(np.linalg.norm(p + U * 60 - np.array(s["pos"])) < 330 for s in SHOTS.values()) or p @ G > 650 and p @ S > -120 or p @ S > 500 and abs(p @ G) < 300:
            continue
        placed.append(p)
        m += 1
        half = math.sqrt(max(0, 1130 ** 2 - (r + 45) ** 2))
        lo = -min(half, 640)
        H = min(half - lo, 640 + 150 * math.sin(m * 1.9))
        _fir(w, p + U * lo, H, 128, wood, 7, 8)
        if m % 4 == 0:
            w.sow(p * 0.9 + U * lo, U, W.BED)
    w.part = "ground"
    for k in range(330):
        a = k * W.GOLDEN
        r = 830 * math.sqrt((k + 0.5) / 330)
        p = P(r * math.sin(a), -690 + 12 * math.sin(k * 1.1), r * math.cos(a))
        if np.linalg.norm(p) > 1130:
            continue
        rug = r < 520
        w.plate(p, W.unit(U + T.round_about(U, a) * 0.2 * math.sin(k) * (not rug)), T.round_about(U, a + math.pi / 2) if rug else T.round_about(U, a * 2), (64, 12, 74), (trim if int(r / 90) % 2 else cloth) if rug else wood)
    w.part = "guest"
    c = P(-480, -575, 750)
    look = W.unit(P(330, -560, 830) - c + G * 160)
    look = W.unit(look - U * (look @ U))
    x = np.cross(U, look)
    T.turned(w, c - look * 60, look, lambda v: (62 * math.sin(math.pi * (0.10 + 0.86 * v)) ** 0.7, 190 * v - 60), 10, 6, cloth, thick=10)
    h = c + look * 92 + U * 56
    T.turned(w, h, look, lambda v: (44 * (1 - v) ** 0.6 + 7, 110 * v - 20), 9, 5, cloth, thick=9)
    for z in (-1, 1):
        w.plate(h + U * 52 + x * z * 28, look, W.unit(U + x * z * 0.3), (28, 10, 56), trim)
        w.plate(h + look * 22 + U * 26 + x * z * 24, W.unit(look + x * z), U, (11, 9, 13), trim)
        for q in (0, 1):
            w.rod([c + look * (50 - 110 * q) + x * z * 34 - U * v for v in (40, 80, 116)], 15, 15, 36, trim)
    for q in range(5):
        d = W.unit(-look + U * (0.3 + 0.1 * q))
        w.plate(c - look * (110 + 34 * q) + U * (4 + 13 * q), U, d, (40 - 3 * abs(q - 2) * 3, 34 - 5 * abs(q - 2), 40), cloth if q < 4 else trim)
    for d in T.spread(14, 105, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-240, 40, 1110).tolist(), "target": P(30, 60, 0).tolist(), "fov": 114},
    "fire": {"pos": P(-250, -470, 1010).tolist(), "target": P(210, -520, 500).tolist(), "fov": 98},
    "above": {"pos": P(720, 840, 230).tolist(), "target": P(0, 60, 80).tolist(), "fov": 104},
    "ropes": {"pos": P(1060, -330, -60).tolist(), "target": P(300, -180, 0).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Bigparade", "membrane": "Mindthecandles", "cytoplasm": ("Lamplight", "layers"), "sky": "Fortymorepages"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "LanternCap", "element": "Charge", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Beetle", "Time"), ("LeafInsect", "Mass"), ("Butterfly", "Space"))]
HIVES = []
