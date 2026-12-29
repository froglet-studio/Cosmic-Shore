"""One fuchsia flower hung in a wood with the core in its skirts.

It hangs upside down, so it has got itself up to be looked at from underneath.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "fuchsia"
SEED = 2251
NAME = "Seen From Below"
DESCRIPTION = "Most flowers look up and wait to be admired. This one looks down, and lets you come and find it. Fly up from the moss between the long threads, in under the skirt, round the core, and out at the top where the four red wings go back. It sways a little even when nothing has gone by. Children pop the buds. The buds have never said a word about it, and the ones that are left have gone a rather careful sort of pink."
ORIGIN = {
    "maker": "a hedge in the wet west, and some very small birds",
    "today": "every flora in a cell stands on something",
    "needs": "a flora that hangs from what is over it, and swings when a pilot goes by underneath",
}
U = W.unit(np.array([0.05, 0.99, -0.04]))
G = W.unit(np.array([0.7, 0.04, -0.71]) - U * (np.array([0.7, 0.04, -0.71]) @ U))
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



def bloom(w, c, up, R, sep, pet, thr, face, threads=9, fine=1.0):
    """A fuchsia hanging from c, R the radius of its skirt. `up` points to its stalk."""
    x = W.unit(np.cross(up, face))
    y = np.cross(up, x)
    o_ = lambda a: x * math.cos(a) + y * math.sin(a)
    k_ = max(3, int(9 * fine))
    ok = lambda p: 430 < np.linalg.norm(p) < 1120
    part = w.part
    w.part = part + " skirt"
    for layer in (0, 1):
        for q in range(4):
            a0 = math.tau * (q + 0.5 * layer) / 4 + 0.35
            half = 0.60 if layer == 0 else 0.44
            def f(u, t):
                wide = half * math.sin(math.pi * (0.16 + 0.66 * t)) ** 0.6
                r = R * np.interp(t, [0, 0.2, 0.55, 0.85, 1], [0.40, 0.80, 0.98, 1.03, 1.13]) + 34 * fine * layer
                r *= 1 + 0.05 * math.sin(9 * u) * t * t
                h = R * np.interp(t, [0, 0.2, 0.55, 0.85, 1], [0.84, 0.70, 0.16, -0.26, -0.40]) + R * 0.10 * u * u * t
                return c + o_(a0 + wide * u) * r + up * h
            T.sheet(w, f, np.linspace(-1, 1, max(5, int(15 * fine))), np.linspace(0, 1, max(6, int(18 * fine))), pet, thick=12)
    w.part = part + " wings"
    for q in range(4):                                          # red, and thrown back like a dancer's arms
        a0 = math.tau * q / 4 + 0.35 + math.pi / 4
        def g(u, t):
            r = R * np.interp(t, [0, 0.25, 0.6, 1], [0.26, 0.80, 1.28, 1.52])
            h = R * np.interp(t, [0, 0.25, 0.6, 1], [1.02, 1.00, 1.06, 1.42])
            side = np.cross(up, o_(a0))
            return c + o_(a0) * r + up * (h - R * 0.09 * u * u) + side * u * R * 0.36 * math.sin(math.pi * (0.20 + 0.80 * t)) ** 0.8
        T.sheet(w, g, np.linspace(-1, 1, max(4, int(9 * fine))), np.linspace(0, 0.97, max(6, int(17 * fine))), sep, thick=13,
                skip=lambda i, j: not ok(g(0, j / 16)))
    w.part = part + " tube"
    T.turned(w, c + up * R * 0.98, up, lambda t: (R * np.interp(t, [0, 0.3, 0.7, 0.85, 1], [0.34, 0.20, 0.17, 0.24, 0.10]), R * 0.74 * t), max(9, int(20 * fine)), max(4, int(9 * fine)), sep, thick=12)
    w.part = part + " threads"
    for q in range(threads):
        a = math.tau * q / threads
        L = R * (1.30 + 0.16 * (q % 3)) if q else R * 1.62
        r0 = R * (0.93 if fine == 1 else 0.3)
        pts = [c + o_(a) * r0 * (1 - 0.40 * t * t) + up * (R * 0.10 - L * t) for t in np.linspace(0, 1, 14)]
        pts = [p for p in pts if ok(p)]
        if len(pts) > 2:
            w.rod(pts, 18 * max(0.7, fine), 15, 40 * max(0.6, fine), thr)
            w.plate(pts[-1] - up * 20, W.unit(o_(a)), up, (42 * max(0.6, fine), 22, 46 * max(0.6, fine)), sep if q else pet)
    w.part = part


def build(w):
    leaf_, pet, sep = W.TEAMS
    w.part = "flower"
    bloom(w, U * 0, U, 556, sep, pet, leaf_, G)
    w.part = "stalk"
    pts = [U * 955, U * 1010 + S * -90, P(-330, 960, -120), P(-560, 830, -330), P(-690, 560, -560)]
    line = [p for p in W.resample(pts, 38) if np.linalg.norm(p) < 1110]
    w.rod(line, 34, 30, 37, leaf_)
    w.part = "small"                                            # three more, and some way behind
    for k, (s, u, g, r) in enumerate(((-620, 330, -470, 120), (560, 280, -620, 110), (-300, 470, -760, 96))):
        bloom(w, P(s, u, g), W.unit(P(0.12 * math.sin(3 * k), 1, 0.1)), r, sep, pet, leaf_, G, threads=6, fine=0.42)
        a = P(s, u + r * 1.8, g)
        w.rod([p for p in W.resample([a, (a + line[-6]) / 2 + U * 60, line[-6]], 36) if np.linalg.norm(p) < 1120], 20, 18, 35, leaf_)
    w.part = "buds"                                             # fat, and just the size to pop
    for k in range(9):
        a = 2.39996 * k + 1
        c = P(700 * math.cos(a), 520 + 130 * math.sin(2 * k), -330 - 330 * abs(math.sin(a)))
        if np.linalg.norm(c) > 1020:
            c = c * 1020 / np.linalg.norm(c)
        T.turned(w, c - U * 120, U, lambda t: (np.interp(t, [0, 0.25, 0.55, 0.72, 1], [8, 44, 50, 24, 17]), 210 * t), 11, 7, sep, thick=11)
    w.part = "leaves"
    for k in range(26):
        a = 2.39996 * k
        r = 430 + 520 * ((k * 0.618) % 1)
        c = P(r * math.cos(a), 900 - 330 * ((k * 0.37) % 1), r * math.sin(a) - 200)
        if np.linalg.norm(c) > 1090 or not clear(c, 420) or c @ G > 100 or np.linalg.norm(c) < 720:
            continue
        d = W.unit(P(math.cos(a), -0.5, math.sin(a)))
        T.leaf(w, c, d, W.unit(U + 0.3 * P(math.cos(a), 0, math.sin(a))), 190, 112, leaf_, fold=0.25, thick=11)
    w.part = "fallen"                                           # the moss under it is all skirts
    for k in range(9):
        a = 2.39996 * k
        r = 200 + 330 * ((k * 0.618) % 1)
        s, g = r * math.cos(a), 200 + r * math.sin(a)
        c = P(s, land(s, g) + 60, g)
        if 700 < np.linalg.norm(c) < 1100:
            T.sheet(w, lambda b, t: c + (S * math.cos(b) + G * math.sin(b)) * (22 + 62 * t) + U * (44 - 66 * t + 12 * math.sin(4 * b) * t), [math.tau * i / 14 for i in range(15)], [0, 0.35, 0.7, 1], pet if k % 3 else sep, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 860 or foot @ G > 380):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 860 or p @ G > 380):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(220, -400, 1030).tolist(), "target": P(0, 80, 0).tolist(), "fov": 122},
    "below": {"pos": P(430, -720, 720).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
    "side": {"pos": P(-1010, 180, 430).tolist(), "target": P(0, 60, 0).tolist(), "fov": 118},
    "above": {"pos": P(150, 780, 790).tolist(), "target": P(0, 40, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Flutter", "membrane": "Insideflower", "cytoplasm": ("Ballgown", "layers"), "sky": "Settled"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Hummingbird", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hornet", "Charge"))]
HIVES = []
