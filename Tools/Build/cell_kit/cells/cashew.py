"""A cashew, a great soft apple with its one nut hung on underneath like a boxing glove, and the core in the apple.

It got everything ready and then found that it had left something out.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "cashew"
SEED = 2699
NAME = "It Forgot to Put It Inside"
DESCRIPTION = "It had made a very good fruit. It was red, and it was sweet, and it had a stalk at the top and a skin all round it, and everybody came to look. Then somebody asked about the seed. There was a bit of a silence. So it has been hung on underneath, on the outside, where it looks like a boxing glove, and the shell is full of something that will burn your fingers, and nobody is to say anything about it. The parrot has had a piece out of the side. Fly in where the parrot has been, round the core, out at the bottom, and all the way round the curl of the nut."
ORIGIN = {
    "maker": "a hot beach, a parrot, and somebody who was not concentrating",
    "today": "the heart of a flora in a cell is kept well inside it",
    "needs": "a flora that wears its heart on the outside, in a shell that stings, and keeps something sweet above it for visitors",
}
U = W.unit(np.array([0.05, 0.99, -0.02]))
G = W.unit(np.array([-0.7, 0.05, 0.71]) - U * (np.array([-0.7, 0.05, 0.71]) @ U))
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


BITE = W.unit(G * 0.92 + S * 0.36 + U * 0.14)


def bell(z):
    """A pear upside down in one place and a pepper in another: how wide the apple is at a height."""
    return float(np.interp(z, [-560, -520, -400, -200, 40, 300, 520, 660, 740, 765], [70, 330, 510, 610, 665, 680, 600, 430, 190, 60]))


def apple(w, c, k, up, x, y, skin, flesh, nut, leaf_, big=True):
    fl = 440 if big else 560
    ok = lambda p: fl < np.linalg.norm(p) < 1116
    part = w.part
    na, nz = (44, 24) if big else (13, 9)
    Z = np.linspace(-556, 762, nz)
    B = lambda z: 0.25 * bell(z - 50) + 0.5 * bell(z) + 0.25 * bell(z + 50)
    f = lambda a, z, s=1.0: c + ((x * math.cos(a) + y * math.sin(a)) * B(z) * s * (1 + 0.03 * math.cos(3 * a + 0.4)) + up * z) * k
    A = [math.tau * i / na for i in range(na + 1)]
    def bitten(p):
        if not big:
            return False
        q = p - BITE * 760
        lob = min(np.linalg.norm(q - U * o * 175 - np.cross(U, BITE) * r) for o, r in ((-0.95, 60), (0.0, -120), (0.0, 200), (1.0, 40)))
        back = min(np.linalg.norm(p - W.unit(S + 0.18 * U * o - 0.10 * G) * 740 - G * r) for o, r in ((-1.0, 0), (1.0, 60)))
        return lob < 285 or back < 215          # and it came back for a second go
    w.part = part + " skin"
    T.sheet(w, f, A, Z, skin, thick=13 if big else 11, skip=lambda i, j: bitten(f((A[i] + A[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2)) or not ok(f((A[i] + A[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2)) or not clear(f(A[i], Z[j]), 160))
    if big:
        w.part = part + " flesh"
        g = lambda a, z: f(a, z * 0.90, 0.86)
        T.sheet(w, g, A, Z, flesh, thick=11, skip=lambda i, j: bitten(g((A[i] + A[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2) * 1.10) or not ok(g((A[i] + A[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2)))
        w.part = part + " streaks"
        for q in range(16):
            a = math.tau * (q + 0.3) / 16
            run = []
            for z in np.linspace(700, 330 - 230 * ((q * 0.618) % 1), 16):
                p = f(a + 0.05 * math.sin(z / 90 + q), z)
                p = p + W.unit(p - c - up * (z * 0.8)) * 25
                if ok(p) and clear(p, 180) and not bitten(p):
                    run.append(p)
            if len(run) > 3:
                w.rod(W.resample(run, 38), 20, 13, 37, flesh, taper=lambda t: 1 - 0.6 * t)
    w.part = part + " nut"                                      # it goes round like a boxing glove
    C0 = c - up * 600 * k
    m = 30 if big else 9
    def mid(t):
        a = -0.35 + 3.0 * t
        return C0 + (x * (math.cos(a) * 185 - 175) - up * (math.sin(a) * 215 + 80)) * k
    def nutf(u, t):
        d = W.unit(mid(min(1, t + 0.02)) - mid(max(0, t - 0.02)))
        o = y
        n = np.cross(d, o)
        r = 128 * math.sin(math.pi * (0.07 + 0.87 * t)) ** 0.55 * (1.12 - 0.25 * t) * k
        return mid(t) + (o * math.cos(u) * 1.08 + n * math.sin(u)) * r
    nu = 15 if big else 7
    UU = np.linspace(0, math.tau, nu)
    T.sheet(w, nutf, UU, np.linspace(0, 1, m if big else 8), nut, thick=13 if big else 11, skip=lambda i, j: not ok(nutf(UU[i], (j + 0.5) / ((m if big else 8) - 1))) or not clear(nutf(UU[i], (j + 0.5) / ((m if big else 8) - 1)), 160))
    w.part = part + " stalk"
    pts = [c + up * 770 * k, c + up * 880 * k + x * 26 * k, c + up * 1040 * k + x * 100 * k]
    pts = [p for p in W.resample(pts, 28) if ok(p)]
    if len(pts) > 1:
        w.rod(pts, max(13, 62 * k), max(12, 56 * k), 27, leaf_)
    w.part = part


def build(w):
    leaf_, nut, red = W.TEAMS
    up = W.unit(U * 0.985 + S * 0.12 - G * 0.10)
    x = W.unit(np.cross(up, G)); y = np.cross(up, x)
    w.part = "great"
    apple(w, up * 60, 1.0, up, x, y, red, nut, nut, leaf_)
    w.part = "branch"
    pts = [P(-880, 420, -440), P(-520, 780, -470), P(-80, 975, -330), P(330, 960, -330), P(760, 690, -330)]
    line = [p for p in W.resample(pts, 38) if 640 < np.linalg.norm(p) < 1090]
    T.stem(w, line, lambda t: 46 - 16 * abs(t - 0.4), 6, 37, leaf_, thick=13)
    for q in range(12):
        c = line[int((0.04 + 0.08 * q) * (len(line) - 1))]
        o = W.unit(U * 0.5 * (-1) ** q + S * math.cos(2.2 * q) + G * (math.sin(2.2 * q) - 0.2))
        if clear(c + o * 200, 250):
            T.leaf(w, c + o * 50, o, W.unit(U + 0.2 * G), 270, 130, leaf_, fold=0.14, thick=11)
    w.part = "others"
    for q, (s, u, g, k) in enumerate(((-690, 380, -390, 0.17), (700, 350, -430, 0.17), (-820, 60, -240, 0.15), (840, 30, -210, 0.15), (-330, 660, -560, 0.16), (330, 640, -590, 0.16))):
        c = P(s, u, g)
        if not 720 < np.linalg.norm(c) < 960 or not clear(c, 300):
            continue
        u2 = W.unit(U + 0.15 * S * math.sin(2 * q))
        x2 = T.round_about(u2, 1.3 * q)
        apple(w, c, k, u2, x2, np.cross(u2, x2), red if q % 3 else leaf_, nut, nut, leaf_, big=False)
        n = min(line, key=lambda p: np.linalg.norm(p - c))
        w.rod([p for p in W.resample([c + u2 * 1040 * k, (c + n) / 2 + U * 60, n], 30) if np.linalg.norm(p) < 1105], 14, 13, 29, leaf_)
    w.part = "nuts"                                             # do not
    for q in range(9):
        s, g = 620 * math.cos(2.4 * q), 620 * math.sin(2.4 * q)
        c = P(s, land(s, g) + 38, g)
        if not clear(c, 260):
            continue
        a0 = 1.7 * q
        pts = [c + (S * math.cos(a0 + a) + G * math.sin(a0 + a)) * 50 for a in np.linspace(0, 3.0, 12)]
        w.rod(W.resample(pts, 24), 50, 40, 23, nut)
    w.part = "parrot"                                           # it says that it was like that already
    b = P(560, 760, 330)
    b = b * (930 / np.linalg.norm(b))
    if clear(b, 280):
        d = W.unit(-b + 0.9 * U)
        x3 = W.unit(np.cross(d, G)); y3 = np.cross(d, x3)
        T.turned(w, b - d * 90, d, lambda t: (np.interp(t, [0, 0.3, 0.62, 0.74, 0.9, 1], [16, 56, 44, 48, 40, 10]), 220 * t), 11, 10, lambda i, j: red if j < 6 else leaf_, thick=11)
        T.leaf(w, b - d * 80, W.unit(-d + 0.1 * y3), y3, 260, 34, leaf_, fold=0.2, thick=11)
        for e in (-1, 1):
            T.leaf(w, b + d * 40 + x3 * e * 58, W.unit(-d + 0.16 * x3 * e), x3 * e, 190, 48, leaf_, fold=0.12, thick=11)
        f0 = W.unit(-b - d * (-b @ d))
        w.rod([b + d * 100 + f0 * 48, b + d * 96 + f0 * 74, b + d * 70 + f0 * 86], 26, 22, 25, nut, taper=lambda t: 1 - 0.6 * t)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(330, -150, 1090).tolist(), "target": P(0, -20, 0).tolist(), "fov": 122},
    "low": {"pos": P(-280, -390, 1020).tolist(), "target": P(0, -20, 0).tolist(), "fov": 120},
    "side": {"pos": P(1100, 100, 320).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "above": {"pos": P(-460, 780, 750).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Fourseasons", "cytoplasm": ("Slicing", "layers"), "sky": "Nutgatherers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Ant", "Mass"))]
HIVES = []
