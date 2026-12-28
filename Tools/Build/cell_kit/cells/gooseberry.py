"""A gooseberry on its bush, held up to the light, so that everything inside it shows, with the core among the pips.

It is not ready. It would sooner not be looked at.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "gooseberry"
SEED = 2591
NAME = "Not Ripe Until You Have Been Told Off"
DESCRIPTION = "You can see right into it, and it knows. There are the pips, in two rows, each in its own wet bag, and there are the long pale veins that run down from the stalk to the scrap of dead flower that it still wears like a hat on the wrong end. It is covered all over in short stiff hair. It has thorns next door on both sides. It is not going to be ready for another fortnight, and somebody is going to eat it today regardless, and pull a face. Fly in between the veins, along the pips, round the core, and out by the hat."
ORIGIN = {
    "maker": "a bush behind a shed, and a boy who has been told",
    "today": "a flora in a cell is solid, or it is a net",
    "needs": "a flora fruit that is clear when it is young, so that what grows in it can be seen, and clouds over as it ripens",
}
U = W.unit(np.array([-0.04, 0.99, 0.03]))
G = W.unit(np.array([0.72, 0.03, -0.69]) - U * (np.array([0.72, 0.03, -0.69]) @ U))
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


TOP = W.unit(U * 0.90 + S * 0.40 + G * 0.10)


def berry(w, c, k, ax, vein, hair, pip, hat, big=True, ribs=14):
    x = W.unit(np.cross(ax, G + 0.02 * U))
    y = np.cross(ax, x)
    ok = lambda p: 432 < np.linalg.norm(p) < 1112
    def f(a, b, s=1.0):
        r = 720 * (1 + 0.02 * math.cos(ribs * a))
        return c + (ax * math.cos(b) * r * 1.07 + (x * math.cos(a) + y * math.sin(a)) * math.sin(b) * r) * s * k
    part = w.part
    w.part = part + " veins"
    bend = lambda a, b: a + 0.10 * math.sin(2 * b + 3 * a)
    for q in range(ribs):
        a = math.tau * q / ribs
        pts = [f(bend(a, b), b) for b in np.linspace(0.13, math.pi - 0.16, 60)]
        z = 30 if big else 11
        w.rod([p for p in W.resample(pts, 46 if big else 24) if ok(p) and clear(p, 170)], z, z * 0.7, 45 if big else 23, vein)
        if big:                                                 # and the little ones that go off to either side
            for m in range(5):
                b = 0.55 + 0.46 * m + 0.2 * (q % 2)
                for e in (-1, 1):
                    a1 = bend(a, b)
                    pts = [f(a1 + e * 0.225 * t, b + 0.16 * t + 0.05 * math.sin(5 * t + q)) for t in (0.10, 0.5, 0.98)]
                    pts = [p for p in W.resample(pts, 34) if ok(p) and clear(p, 170)]
                    if len(pts) > 1:
                        w.rod(pts, 13, 11, 33, vein, taper=lambda t: 1 - 0.3 * t)
    if big:
        w.part = part + " hair"
        n = 220
        for i in range(n):
            z = 1 - 2 * (i + 0.5) / n
            a = W.GOLDEN * i
            p = f(a, math.acos(z))
            d = W.unit(p - c)
            p = p + d * 26
            if ok(p + d * 70) and clear(p, 200):
                w.rod([p, p + d * 32, p + d * 64 + ax * 8], 12, 12, 31, hair, taper=lambda t: 1 - 0.5 * t)
        w.part = part + " pips"                                 # in two rows, each in its own wet bag
        for row in (-1, 1):
            for i in range(12):
                b = 0.50 + 2.10 * i / 11
                a = row * 1.42 + 0.34 * (-1) ** i
                p = f(a, b, 0.785)
                if np.linalg.norm(p) < 535:
                    p = p * 535 / np.linalg.norm(p)
                d = W.unit(p - c)
                v = T.round_about(d, 0.9 * i)
                T.turned(w, p - v * 62, v, lambda t: (50 * math.sin(math.pi * (0.05 + 0.86 * t)) + 3, 124 * t), 9, 6, pip, thick=11)
                e = f(row * 1.42, b, 0.93)
                w.rod([p + d * 56, (p + d * 56 + e) / 2 + v * 8, e], 11, 11, 30, vein)
        w.part = part + " hat"                                  # the old flower, on the wrong end
        b0 = c - ax * 760 * k
        T.turned(w, b0, -ax, lambda t: (np.interp(t, [0, 0.4, 1], [116, 84, 128]), 120 * t), 14, 4, hat, thick=12)
        for q in range(5):
            a = math.tau * q / 5
            o = x * math.cos(a) + y * math.sin(a)
            T.leaf(w, b0 - ax * 116 + o * 120, W.unit(-ax * 0.8 + o), o, 190, 84, hat, fold=0.2, thick=11)
    w.part = part


def build(w):
    leaf_, pip, vein = W.TEAMS
    w.part = "berry"
    berry(w, U * 0, 1.0, TOP, vein, vein, pip, pip)
    w.part = "stalk"
    a0 = TOP * 772
    branch = [P(-760, 520, -430), P(-330, 830, -300), P(120, 985, -140), P(560, 830, -60), P(860, 500, 60)]
    line = W.resample(branch, 40)
    near = min(line, key=lambda p: np.linalg.norm(p - TOP * 960))
    w.rod(list(W.resample([a0, TOP * 860 + S * 12, near], 30)), 44, 40, 29, leaf_)
    w.part = "branch"
    T.stem(w, [p for p in line if np.linalg.norm(p) < 1108], lambda t: 40 - 14 * abs(t - 0.4), 6, 40, leaf_, thick=13)
    w.part = "thorns"                                           # in threes, next door on both sides
    for q in range(9):
        c = line[int((0.05 + 0.112 * q) * (len(line) - 1))]
        for e in (-1, 0, 1):
            d = W.unit(U * (0.3 if e == 0 else -0.2) + G * (0.9 if e == 0 else 0.35) + S * e * 0.9)
            p = c + d * 48
            if clear(p + d * 60, 240) and np.linalg.norm(p + d * 130) < 1112:
                w.rod([p, p + d * 60, p + d * 126], 25, 25, 30, vein, taper=lambda t: 1 - 0.82 * t)
    w.part = "leaves"                                           # each like a small hand
    for q in range(11):
        c = line[int((0.02 + 0.096 * q) * (len(line) - 1))]
        d = W.unit(U * 0.35 * (-1) ** q + S * math.cos(2.0 * q) + G * (math.sin(2.0 * q) - 0.35))
        L = 250 + 40 * math.sin(3 * q)
        sd = W.unit(np.cross(d, U + 0.2 * G))
        def lf(a, t, c=c, d=d, sd=sd, L=L):
            edge = 0.64 + 0.36 * abs(math.cos(1.5 * a)) ** 0.7 + 0.05 * math.cos(15 * a)
            r = L * 0.56 * t * edge
            return c + d * (60 + L * 0.42) + d * math.cos(a) * r + sd * math.sin(a) * r + np.cross(sd, d) * (34 * t * t * abs(math.sin(1.5 * a)))
        if clear(c + d * 200, 250):
            w.rod([c + d * 34, c + d * (40 + L * 0.2), c + d * (60 + L * 0.40)], 13, 12, 32, leaf_)
            T.sheet(w, lf, np.linspace(-2.75, 2.75, 17), np.linspace(0.06, 1, 6), leaf_, thick=11,
                    skip=lambda i, j, f=lf: not 640 < np.linalg.norm(f(-2.75 + 5.5 * (i + 0.5) / 16, 0.06 + 0.94 * (j + 0.5) / 5)) < 1112)
    w.part = "others"                                           # smaller, and less ready still
    for q, (s, u, g, k) in enumerate(((-640, 330, -420, 0.17), (640, 400, -480, 0.18), (-830, 170, 60, 0.15), (560, 200, -720, 0.14))):
        c = P(s, u, g)
        if not clear(c, 300):
            continue
        berry(w, c, k, U, vein, vein, pip, pip, big=False, ribs=10)
        T.turned(w, c - U * 145 * k / 0.17, -U, lambda t: (np.interp(t, [0, 0.4, 1], [24, 16, 32]), 44 * t), 7, 3, pip, thick=11)
        n = min(line, key=lambda p: np.linalg.norm(p - c))
        w.rod([p for p in W.resample([c + U * 780 * k, (c + n) / 2 + U * 60, n], 30)], 15, 13, 29, leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, pip, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-150, 130, 1130).tolist(), "target": P(0, 30, 0).tolist(), "fov": 122},
    "low": {"pos": P(430, -360, 990).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "side": {"pos": P(1100, 60, 300).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(-520, 620, 800).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Marshdawn", "cytoplasm": ("Cordial", "layers"), "sky": "Noneofyourbusiness"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
