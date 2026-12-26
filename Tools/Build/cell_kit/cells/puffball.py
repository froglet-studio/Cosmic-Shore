"""A giant puffball, split at the top, at the moment that somebody has trodden on it, with the core inside.

Seven million million. It had been counting.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "puffball"
SEED = 2551
NAME = "Seven Million Million"
DESCRIPTION = "It had been sitting in the grass for a month, going from white to brown and minding its own business, and people thought that it was a football, and one sheep thought that it was another sheep. It had seven million million children in there. They were getting restless. All it wanted was for somebody to tread on it. This morning somebody did. It was the best moment of its life and it lasted about four seconds, and this is one of them. Fly in through the split, round the core in the brown dark, and go up with the smoke."
ORIGIN = {
    "maker": "a wet field in October, and a boot",
    "today": "a flora in a cell lets its spores go by itself",
    "needs": "a flora that lets go of everything at once when a pilot bumps it, and is quite pleased",
}
U = W.unit(np.array([-0.03, 0.99, 0.05]))
G = W.unit(np.array([-0.69, -0.05, 0.72]) - U * (np.array([-0.69, -0.05, 0.72]) @ U))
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


MOUTH = W.unit(U * 0.70 + G * 0.68 + S * 0.16)
MX = W.unit(np.cross(MOUTH, G + 0.02 * S))
MY = np.cross(MOUTH, MX)


def torn(a):
    """How far from the middle of the mouth the skin starts, by the way round; it has gone in five points."""
    return 0.74 + 0.20 * abs(math.sin(2.5 * a + 0.4)) + 0.05 * math.sin(11 * a)


def ball(w, c, k, skin, lining, dust, up, mouth=True, na=54, nt=26):
    x, y = (MX, MY) if mouth else (S, G)
    ok = lambda p: 430 < np.linalg.norm(p) < 1118
    def f(a, t, s=1.0):
        lo = torn(a) if mouth else 0.02
        b = lo + (math.pi - 0.03 - lo) * t
        d = up * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)
        r = 730 * (1 + 0.035 * math.sin(4 * a + 2 * b) + 0.03 * math.sin(7 * b)) * (1 - 0.10 * max(0, -d @ U) ** 3)
        flap = (150 * max(0, 1 - 6 * t) ** 1.5) if mouth else 0   # the edges have been blown back
        return c + (d * r * s + (d - up * 0.9) * flap) * k
    part = w.part
    w.part = part + " skin"
    A = [math.tau * i / na for i in range(na + 1)]
    T.sheet(w, f, A, np.linspace(0, 1, nt), skin, thick=13 if mouth else 11, skip=lambda i, j: not ok(f((A[i] + A[i + 1]) / 2, (j + 0.5) / (nt - 1))) or not clear(f(A[i], (j + 0.5) / (nt - 1)), 140))
    if mouth:
        w.part = part + " lining"
        T.sheet(w, lambda a, t: f(a, 0.03 + 0.95 * t, 0.90), A[::1], np.linspace(0, 1, nt - 3), lining, thick=12,
                skip=lambda i, j: not ok(f((A[i] + A[i + 1]) / 2, 0.03 + 0.95 * (j + 0.5) / (nt - 4), 0.90)))
    w.part = part + " scales"                                   # crazed, like the glaze on a plate
    m = 90 if mouth else 26
    for i in range(m):
        t = 0.10 + 0.84 * (i + 0.5) / m
        a = W.GOLDEN * i
        p = f(a, t)
        n = W.unit(p - c)
        q = p + n * 26
        if ok(q) and clear(q, 170):
            v = T.round_about(n, 1.3 * i)
            z = (58 if mouth else 20) * (0.7 + 0.5 * ((i * 0.37) % 1))
            w.plate(q, n, v, (z, 12, z * 1.2), dust)
    w.part = part


def build(w):
    leaf_, dark, skin = W.TEAMS
    w.part = "ball"
    ball(w, U * 0, 1.0, skin, dark, leaf_, MOUTH)
    w.part = "smoke"                                            # going up in rolls, the way that smoke does
    rng = np.random.default_rng(SEED)
    axis = lambda t: MOUTH * (520 + 420 * t) + U * 330 * t ** 1.5 - G * 420 * t ** 1.6 - S * 60 * math.sin(4 * t)
    for i in range(760):
        t = ((i + 0.5) / 760) ** 0.8
        c = axis(t)
        R = 130 + 330 * t ** 0.8
        roll = 0.5 + 0.5 * math.sin(17 * t)                     # in puffs, one on top of the last
        a = W.GOLDEN * i + 5 * t
        r = R * (0.62 + 0.38 * roll) * (0.75 + 0.30 * rng.random())
        o = MX * math.cos(a) + MY * math.sin(a)
        p = c + o * r + MOUTH * 40 * math.cos(17 * t) * rng.random()
        if not 560 < np.linalg.norm(p) < 1105 or not clear(p, 240):
            continue
        d = W.unit(np.cross(o, MOUTH) + 0.5 * o * math.cos(17 * t) + 0.4 * U)
        z = 17 + 20 * (1 - t) * rng.random() + 9 * roll
        w.plate(p, o, d, (z, z * 0.6, z * 1.7), dark if i % 5 else skin)
    w.part = "threads"                                          # what they were packed in
    for i in range(34):
        z = 1 - 1.72 * (i + 0.5) / 34
        a = W.GOLDEN * i
        d = (MX * math.cos(a) + MY * math.sin(a)) * math.sqrt(max(0, 1 - z * z)) - MOUTH * z
        if d @ MOUTH > 0.55:
            continue
        o = T.round_about(d, 1.9 * i)
        w.rod(list(W.resample([d * 636, d * 560 + o * 60, d * 480 + o * 20], 36)), 13, 12, 35, leaf_)
    w.part = "foot"
    for q in range(9):
        a = math.tau * q / 9
        b = -U * 700 + (S * math.cos(a) + G * math.sin(a)) * 90
        e = P(230 * math.cos(a), land(230 * math.cos(a), 230 * math.sin(a)), 230 * math.sin(a))
        w.rod([p for p in W.resample([b, (b + e) / 2, e], 34) if np.linalg.norm(p) < 1112], 30, 26, 33, skin)
    w.part = "others"                                           # still waiting for a boot
    for q, (s, g, k) in enumerate(((-560, 480, 0.21), (590, 420, 0.19), (-760, 40, 0.17), (260, 700, 0.12), (780, -60, 0.18), (-330, 690, 0.09), (-640, -480, 0.20), (600, -520, 0.17))):
        c = P(s, land(s, g) + 640 * k, g)
        if clear(c, 330):
            ball(w, c, k, skin, dark, leaf_, U, mouth=False, na=16, nt=10)
    w.part = "grass"
    for q in range(120):
        a = 2.39996 * q
        r = 330 + 620 * math.sqrt((q + 0.5) / 120)
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g) + 8, g)
        o = P(math.cos(5 * q), 0, math.sin(5 * q))
        L = 130 + 110 * ((q * 0.618) % 1)
        if not clear(b + U * L, 260) or np.linalg.norm(b + U * L) < 770:
            continue
        pts = [b, b + U * L * 0.55 + o * 14, b + U * L * 0.95 + o * 60]
        w.rod([p for p in W.resample(pts, 34)], 19, 11, 33, leaf_, taper=lambda t: 1 - 0.6 * t)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, dark, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(230, 380, 1060).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "above": {"pos": P(480, 820, 660).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "side": {"pos": P(1110, 60, 200).tolist(), "target": P(0, 100, 0).tolist(), "fov": 120},
    "low": {"pos": P(-430, -330, 990).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Rootball", "membrane": "Toadstools", "cytoplasm": ("Spore", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Time"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
