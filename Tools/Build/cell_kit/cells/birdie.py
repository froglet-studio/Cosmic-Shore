"""A plate camera on three legs in a clearing, with its cloth still over the back.

It has been taking one photograph for a hundred and twenty years. Nothing in the wood has moved yet.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.cuckoo import bird

KEY = "birdie"
SEED = 1637
NAME = "Watch the Birdie"
DESCRIPTION = "Somebody went under the cloth, took the cap off the lens, and said to keep perfectly still. The wood is still keeping still. In at the lens, past the ring that turns, and round the core down the pleats of the bellows, where the picture is, upside down. Then lift the cloth and go out at the back. The birdie is made of wood, and is getting tired."
ORIGIN = {
    "maker": "a travelling photographer, who said it would only take a minute",
    "today": "every cell remembers who flew through it",
    "needs": "a dead flora that folds, and keeps on its back wall the shape of whatever light came in at the front",
}
U = W.unit(np.array([0.02, 0.99, 0.1]))
G = W.unit(np.array([0.7, 0.0, 0.71]) - U * (np.array([0.7, 0.0, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 900.0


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


FRONT, BACK = 560.0, -600.0


def half(g):
    """Half the width of the bellows at a distance along the camera."""
    t = (FRONT - g) / (FRONT - BACK)
    return 330 + 300 * t ** 0.85


def build(w):
    cloth, bell, wood = W.TEAMS
    sides = [(U, S), (S, -U), (-U, -S), (-S, U)]
    # the bellows, folded like a fan, torn at one corner
    w.part = "bellows"
    n = 30
    us = np.linspace(FRONT, BACK, n + 1)
    for q, (o, x) in enumerate(sides):
        def f(u, v, o=o, x=x):
            i = round((FRONT - u) / (FRONT - BACK) * n)
            h = half(u) + (24 if i % 2 else -10)
            return o * h + x * v * h + G * u
        T.sheet(w, f, us, np.linspace(-0.94, 0.94, 9), bell, thick=10, skip=lambda i, j, q=q: q == 1 and 9 < i < 17 and j < 3 + (i % 3))
    def frame(g, h, wide, deep, dom):
        for o, x in sides:
            m = max(4, round(2 * h / 88))
            for k in range(m):
                w.plate(o * h + x * h * (2 * (k + 0.5) / m - 1) + G * g, G, x, (wide, deep, 2 * h / m * 0.94), dom)
    w.part = "front"                                            # the board the lens is let into
    frame(FRONT + 34, 372, 70, 44, wood)
    for r, m in ((318, 30), (268, 26)):
        for k in range(m):
            o = T.round_about(G, math.tau * k / m)
            w.plate(o * r + G * (FRONT + 34), G, np.cross(G, o), (46, 22, math.tau * r / m * 0.93), wood)
    w.part = "lens"
    for r, g, wd, dp, dom, m in ((236, 70, 44, 70, bell, 26), (236, 150, 34, 60, wood, 26), (244, 214, 46, 54, bell, 26), (252, 268, 30, 34, wood, 28)):
        for k in range(m):
            o = T.round_about(G, math.tau * k / m)
            w.plate(o * r + G * (FRONT + g), o, np.cross(G, o), (dp, wd * 0.6, math.tau * r / m * 0.92), dom)
    for k in range(40):                                         # the milled ring you turn
        o = T.round_about(G, math.tau * k / 40)
        w.plate(o * 274 + G * (FRONT + 214), o, G, (18, 16, 44), wood)
    w.part = "back"
    frame(BACK - 34, 660, 84, 50, wood)
    frame(BACK - 96, 640, 46, 40, bell)
    # the bed it slides on, its brass, and the legs
    w.part = "bed"
    for z in (-1, 1):
        w.rod([S * z * 250 - U * 706 + G * g for g in np.linspace(FRONT + 110, BACK - 110, 17)], 74, 40, 74, wood, normal=U)
        for k in range(30):
            w.plate(S * z * 196 - U * 700 + G * (FRONT + 80 - 40 * k), U, S, (16, 20, 26), bell)
    for g in np.linspace(FRONT + 40, BACK - 40, 8):
        w.plate(-U * 736 + G * g, U, S, (52, 26, 400), wood)
    w.part = "stays"
    for z in (-1, 1):
        w.rod([S * z * 390 + G * (FRONT + 40) + U * (-372 - 330 * t) - G * 190 * t for t in np.linspace(0, 1, 6)], 24, 20, 66, bell)
    w.part = "legs"
    for a in (0.35, 2.45, 4.71):
        o = P(math.cos(a), 0, math.sin(a))
        x = np.cross(U, o)
        for z in (-1, 1):
            p, q = o * 150 + x * z * 72 - U * 770, o * 560 + x * z * 18 - U * 985
            q = q * min(1, 1125 / np.linalg.norm(q))
            w.rod([p + (q - p) * t for t in np.linspace(0, 1, 7)], 40, 38, 66, wood)
    # the cloth, over the back and hanging
    w.part = "cloth"
    def drape(u, v):
        """`u` runs from the front hem to the back, `v` from one side's hem over the top to the other's."""
        g = -330 - 470 * u
        a = v * 1.0
        top = half(max(g, BACK)) + 74 + 26 * math.sin(9 * v + 3 * u)
        if abs(v) < 0.36:
            s, y = v / 0.36 * top, top
        else:
            k = (abs(v) - 0.36) / 0.64
            s = math.copysign(top + 40 * k + 26 * math.sin(11 * u + 5 * k) * k, v)
            y = top - (980 + 130 * math.sin(5 * u + 2 * v)) * k
        r = max(0.0, u - 0.55) / 0.45
        return S * s * (1 - 0.28 * r) + U * (y - 200 * r * r * (1 if y > 0 else 0.2)) + G * (g + 30 * math.sin(8 * v))
    T.sheet(w, drape, np.linspace(0, 1, 11), np.linspace(-1, 1, 41), cloth, thick=13)
    # the birdie, on a stick on the lens
    w.part = "birdie"
    c = P(0, 560, 780)
    w.rod([P(0, 372, 610), P(0, 440, 690), P(0, 512, 770)], 18, 18, 48, wood)
    bird(w, c, W.unit(S * 0.9 + G * 0.35), U, 170, bell, wood, 0.35)
    # what it has been looking at all this time
    w.part = "ground"
    floor(w, cloth, 520, 0.7)
    w.part = "ferns"
    for k in range(22):
        a = 2.4 * k + 0.4
        r = 720 + 230 * abs(math.sin(1.3 * k))
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1090 and clear(p, 260):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 170, cloth)
    w.part = "trees"
    for k, (a, H) in enumerate(((4.15, 1100), (5.95, 1200), (2.65, 1000))):
        s, g = 985 * math.cos(a), 985 * math.sin(a)
        tree(w, P(s, land(s, g), g), H, 46, bell, cloth, k, low=0.4, n=22, L=210)
    for d in T.spread(14, 277, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(480, 240, 1010).tolist(), "target": P(0, -30, 0).tolist(), "fov": 112},
    "side": {"pos": P(1060, 130, 60).tolist(), "target": P(0, -60, 0).tolist(), "fov": 110},
    "cloth": {"pos": P(-1030, 330, -200).tolist(), "target": P(0, 0, 0).tolist(), "fov": 106},
    "legs": {"pos": P(-560, -560, 780).tolist(), "target": P(0, -120, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Bellowscamera", "membrane": "Filmstudio", "cytoplasm": ("Hedgerow", "layers"), "sky": "Gauze"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Charge"), ("Wisp", "Time"), ("Gecko", "Mass"), ("Butterfly", "Space"), ("Beetle", "Mass"))]
HIVES = []
