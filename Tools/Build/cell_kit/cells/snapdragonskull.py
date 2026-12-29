"""One dry seed pod of a snapdragon, which is a skull, with the core alight inside it, its mouth open and the seeds running out.

It was so cheerful in July.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "snapdragonskull"
SEED = 3049
NAME = "It Was So Cheerful in July"
DESCRIPTION = "It was a snapdragon. It was pink. Children came and squeezed its cheeks and it went ah and everybody laughed. And then the summer went off somewhere, and the petals dropped, and the pod dried out, and it got three holes in it for the seeds to come out of, and nobody had thought about where to put the holes. Two at the top and a big one underneath. There is a whole stalk of them by the back door now, little brown skulls, screaming, a dozen on a stem, and the milkman will not come up the path. It does not feel any different. It is only trying to tell you that there will be more next year. Fly in at the mouth, round the core, and look out of the eyes."
ORIGIN = {
    "maker": "a back step, an early frost, and nobody thinking about where to put the holes",
    "today": "a flora that dies leaves nothing standing",
    "needs": "a flora whose dead shell stays up all winter as a lantern, and sows itself out of the holes whenever something knocks it",
}
U = W.unit(np.array([-0.05, 0.99, -0.02]))
G = W.unit(np.array([0.7, 0.05, 0.71]) - U * (np.array([0.7, 0.05, 0.71]) @ U))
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


def skull(w, c, k, f_, up, bone, rim, big=True):
    """A brown pod with two eyes, a mouth, and a wisp of something on top."""
    s = np.cross(up, f_)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1104)
    na, nv = (46, 30) if big else (9, 7)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.05, 0.985, nv + 1)
    def at(a, v, m=1.0):
        t = math.pi * v                                         # the chin first
        o = f_ * math.cos(a) + s * math.sin(a)
        r = 655 * math.sin(t) ** 0.72 * (0.86 + 0.16 * v + 0.05 * math.sin(6 * a) * math.sin(t))
        jaw = 60 * max(0.0, math.cos(a)) * math.exp(-((v - 0.24) / 0.12) ** 2)
        return c + (o * (r * m + jaw) - up * (760 * math.cos(t) * (0.90 if v > 0.5 else 1.0))) * k
    def hole(p, grow=1.0):
        q = (p - c) / k
        if q @ f_ < 0:
            return False
        x, y = q @ s, q @ up
        return min(((abs(x) - 262) / 180) ** 2 + ((y - 45 - 0.22 * abs(x)) / 165) ** 2, (x / (340 + 0.3 * (y + 345))) ** 2 + ((y + 345) / 172) ** 2) < grow
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    part = w.part
    w.part = part + " bone"
    T.sheet(w, at, A, V, (lambda i, j: rim if (i * 7 + j * 11) % 29 == 0 or (i % 8 == 0 and j > 21) else bone) if big else bone, thick=15 if big else 11,
            skip=lambda i, j: hole(at(mid(A, i), mid(V, j)), 1.0 if big else 0.8) or (big and math.cos(mid(A, i)) < -0.10 and 0.16 < mid(V, j) < 0.88 and i % 8 > 1) or (big and mid(V, j) < 0.17 and math.cos(mid(A, i)) < 0.55) or not ok(at(mid(A, i), mid(V, j))))
    def on(x, y):                                               # the skin in front of (x, y)
        v = min(0.97, max(0.06, math.acos(max(-1, min(1, -y / 760 if y < 0 else -y / 690))) / math.pi))
        r = 655 * math.sin(math.pi * v) ** 0.72 * (0.89 + 0.16 * v)
        return c + (s * x + up * y + f_ * math.sqrt(max(80.0 ** 2, r * r - x * x))) * k
    if big:
        w.part = part + " torn"                                 # the edges, curled out and not tidy
        for q, (x0, y0, rx, ry) in enumerate(((-262, 103, 194, 178), (262, 103, 194, 178), (0, -345, 354, 186))):
            n = 22 if q < 2 else 26
            for i in range(n):
                a = math.tau * i / n
                x, y = x0 + rx * math.cos(a), y0 + ry * math.sin(a)
                p = on(x, y) + f_ * 62
                o = W.unit(s * math.cos(a) + up * math.sin(a) + f_ * 0.3)
                L = 66 + 26 * math.sin(2.7 * i + q)
                if ok(p + o * 20) and np.linalg.norm(p + o * L) < 1100:
                    w.plate(p + o * (L / 2 + 10), W.unit(f_ - o * (f_ @ o)), o, (48, 13, L), rim)
        w.part = part + " wisp"
        top = c + up * 700
        for i in range(7):
            o = T.round_about(up, i * W.GOLDEN)
            pts = [top + up * 40 * t + o * (10 + 8 * t * t) for t in range(9)]
            pts = [p + s * 30 * math.sin(0.5 * j + i) for j, p in enumerate(pts)]
            pts = [p for p in pts if np.linalg.norm(p) < 1096]
            w.rod(W.resample(pts, 38), 15, 13, 36, rim)
    else:
        w.rod([c + up * 700 * k, c + up * 1060 * k + s * 90 * k], 11, 10, 50, rim)
    w.part = part


def build(w):
    leaf_, rim, bone = W.TEAMS
    f_ = W.unit(G * 0.98 + U * 0.07 + S * 0.02)
    up = W.unit(U - f_ * (U @ f_) + 0.10 * S)
    up = W.unit(up - f_ * (up @ f_))
    w.part = "great"
    skull(w, U * 0, 1.0, f_, up, bone, rim)
    first(w, "great torn")                                            # the edges win where they meet the skin
    w.part = "seeds"                                            # out of the mouth, and down
    s_ = np.cross(up, f_)
    for i in range(64):
        t = ((i * 0.618) % 1)
        p = f_ * (590 + 150 * t) - up * (500 + 60 * t + 460 * t * t) + s_ * (190 * math.sin(2.4 * i) * (0.6 + 0.9 * t))
        if 470 < np.linalg.norm(p) < 1090 and clear(p, 200) and p @ U > land(p @ S, p @ G) + 14:
            w.plate(p, W.unit(U + 0.8 * T.round_about(U, i)), T.round_about(U, 2.1 * i), (24, 15, 30), leaf_)
    w.part = "stalks"                                           # a dozen on a stem, all with something to say
    for q, (s, g) in enumerate(((-640, 380), (660, 340), (-860, -160), (880, -190), (-430, -760), (450, -760), (20, -930))):
        b = P(s, land(s, g), g)
        lean = T.round_about(U, 2.2 * q) * 0.06
        top = W.unit(b * 0.0 + P(s, 0, g)) * 10
        H = min(1500, math.sqrt(max(0, 1040 ** 2 - s * s - g * g)) - land(s, g))
        pts = [b + (U + lean * t) * H * t for t in np.linspace(0, 1, 30)]
        pts = [p for p in W.resample(pts, 40) if clear(p, 250) and np.linalg.norm(p) > 600]
        if len(pts) < 8:
            continue
        T.stem(w, pts, lambda t: 21 - 9 * t, 6, 39, leaf_, thick=11)
        for i in range(5, len(pts) - 1, 4):
            o = W.unit(T.round_about(U, i * 0.6 * W.GOLDEN) + 0.6 * W.unit(-P(s, 0, g)) + 0.5 * G)
            o = W.unit(o - U * (o @ U))
            p = pts[i] + o * 118 + U * 8
            if clear(p, 270) and 620 < np.linalg.norm(p) < 1020:
                w.rod([pts[i] + o * 24, p - o * 74 - U * 10], 12, 11, 30, leaf_)
                skull(w, p, 0.100, W.unit(o - 0.15 * U), W.unit(U + 0.15 * o - W.unit(o - 0.15 * U) * ((U + 0.15 * o) @ W.unit(o - 0.15 * U))), bone, rim, big=False)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, rim, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(110, 90, 1115).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 120, 740).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-560, 640, 780).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-360, -430, 980).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Skullgarden", "membrane": "Danse", "cytoplasm": ("Dig", "layers"), "sky": "Sunflowers"}
FLORA = [
    {"species": "StarMoss", "element": "Charge", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Charge"), ("Wisp", "Mass"), ("Ant", "Mass"), ("Butterfly", "Time"), ("Beetle", "Space"), ("Wisp", "Time"))]
HIVES = []
