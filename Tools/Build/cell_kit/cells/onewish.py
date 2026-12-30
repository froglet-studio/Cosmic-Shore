"""A brass lamp in the roots of a jungle, and somebody who has not quite finished coming out of it.

It has been rubbed smooth on one side by people who were only cleaning it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "onewish"
SEED = 1667
NAME = "One Wish Left"
DESCRIPTION = "The first two went the way they always go. The lid is up and the core is in the oil, or is the oil. Go in under the lid, once round, and come out by the spout, which is the way he does it. Follow him up from there, round and round and wider, until you are flying through his arms. He would be glad if somebody wished for him to have a holiday."
ORIGIN = {
    "maker": "a coppersmith, who never asked why it had to have a lid that locks",
    "today": "a crystal held is a change waiting for whoever spends it",
    "needs": "a living flora with no body of its own, that pours itself out of a shell and takes the shape it is asked for",
}
U = W.unit(np.array([0.0, 0.99, 0.1]))
G = W.unit(np.array([0.71, 0.0, 0.7]) - U * (np.array([0.71, 0.0, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 830.0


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



def side(t):
    """The body of the lamp from the foot (0) to the lip (1): how wide, how high."""
    pts = ((250, -770), (236, -724), (120, -690), (150, -640), (420, -520), (600, -330), (650, -110), (610, 110), (500, 270), (392, 356), (372, 400), (400, 430))
    x = t * (len(pts) - 1)
    i = min(len(pts) - 2, int(x))
    a, b, f = pts[i], pts[i + 1], x - i
    return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f


def build(w):
    leaf_, smoke, brass = W.TEAMS
    n = 44
    rubbed = lambda i: abs(((math.tau * (i + 0.5) / n - 1.2 + math.pi) % math.tau) - math.pi) < 0.5
    w.part = "bowl"
    m = 22
    for j in range(m):
        t0, t1 = j / m, (j + 1) / m
        (r0, v0), (r1, v1) = side(t0), side(t1)
        r, v = side((j + 0.5) / m)
        k_ = max(10, round(n * r / 650))
        for k in range(k_):
            a = math.tau * (k + 0.5 * (j % 2)) / k_
            o = P(math.cos(a), 0, math.sin(a))
            p = o * r + U * v
            if abs(((a - 1.25 + math.pi) % math.tau) - math.pi) < 0.32 and -260 < v < 60 and (k + j) % 2:     # worn through
                continue
            if math.cos(a) > 0.955 and -250 < v < 20:          # where the spout goes in
                continue
            al = W.unit(o * (r1 - r0) + U * (v1 - v0))
            dom = smoke if j in (9, 13) else brass
            w.plate(p, W.unit(np.cross(np.cross(U, o), al)), al, (math.tau * r / k_ * 0.94, 15, math.hypot(r1 - r0, v1 - v0) * 0.93), dom)
    w.part = "studs"
    for k in range(24):
        a = math.tau * (k + 0.5) / 24
        if math.cos(a) < 0.93:
            o = P(math.cos(a), 0, math.sin(a))
            r = 662
            w.plate(o * r + U * -60, o, W.unit(U + np.cross(U, o)), (46, 34, 46), smoke if k % 2 else brass)
    w.part = "spout"
    line = [P(570, -190, 0), P(720, -170, 0), P(830, -70, 0), P(890, 70, 0), P(950, 190, 0), P(1040, 260, 0)]
    path = W.resample(line, 40)
    T.stem(w, path, lambda t: 150 * (1 - t) ** 1.2 + 62 + 26 * max(0, t - 0.85) * 6, 11, 40, brass, thick=13)
    w.part = "handle"
    path = [P(-590 - 330 * math.sin(math.pi * t) ** 0.8, -250 + 530 * t + 90 * math.sin(math.pi * t), 0) for t in np.linspace(0, 1, 15)]
    T.stem(w, path, lambda t: 40 + 10 * math.sin(6 * t), 7, 52, brass, thick=13)
    T.leaf(w, P(-900, 160, 0), W.unit(U - S * 0.6), -S, 150, 90, brass, fold=0.4, thick=15)
    w.part = "lid"                                              # up on its hinge
    h = W.unit(U * 0.80 - S * 0.60)
    c = P(-560, 560, 0)
    T.turned(w, c, h, lambda t: (400 * math.cos(1.5 * t) ** 0.8 + 6, 260 * math.sin(1.5 * t)), 26, 7, lambda i, j: smoke if j == 2 else brass, thick=14)
    T.turned(w, c + h * 310, h, lambda t: (52 * math.sin(math.pi * (0.08 + 0.86 * t)), 110 * (t - 0.4)), 9, 5, brass, thick=13)
    # him: out of the spout, up, round, and into a chest, a head and two folded arms
    w.part = "smoke"
    for q in range(4):
        def coil(t, y, q=q):
            a = 0.2 + 5.4 * t + math.tau * q / 4
            r = 50 + 160 * t ** 0.8
            c_ = P(1010 - 700 * math.sin(1.45 * t), 300 + 470 * t, 330 * math.sin(math.pi * t))
            b = a + y * (0.95 - 0.2 * t)
            return c_ + S * r * math.cos(b) + G * r * math.sin(b)
        T.sheet(w, coil, np.linspace(0, 1, 15), np.linspace(-0.5, 0.5, 4), smoke, thick=12)
    w.part = "him"
    c = P(300, 820, 30)
    T.turned(w, c, U, lambda t: (150 + 120 * math.sin(1.5 * t) - 170 * max(0, t - 0.8) * 4.2, -60 + 190 * t), 18, 5, smoke, thick=13)
    T.turned(w, c + U * 205, U, lambda t: (70 * math.sin(math.pi * (0.10 + 0.86 * t)), 130 * (t - 0.4)), 11, 6, smoke, thick=12)
    for z in (-1, 1):                                           # his arms, folded: he has done this before
        w.rod([c + U * (95 - 100 * math.sin(math.pi * t * 0.8)) + S * z * (250 - 330 * t ** 1.6) + G * (30 + 260 * math.sin(math.pi * min(1, 0.62 * t + 0.02))) for t in np.linspace(0, 1, 9)], 62, 46, 50, smoke)
        w.ring(c + U * 6 + S * z * 110 + G * 285, S, 46, 26, 18, 9, brass)
        w.plate(c + U * 222 + G * 74 + S * z * 26, G, S, (15, 14, 26), brass)
    w.rod([c + U * (180 - 60 * t) + G * (70 + 40 * math.sin(2 * t)) for t in np.linspace(0, 1, 4)], 30, 20, 26, leaf_)
    # the jungle that has hold of it
    w.part = "roots"
    for q in range(9):
        a0 = 1.9 + 0.55 * q
        f = lambda t: P(math.cos(a0 + 0.5 * math.sin(3 * t + q)), 0, math.sin(a0 + 0.5 * math.sin(3 * t + q))) * (690 + 300 * abs(t - 0.45) ** 1.3 * 2) + U * (150 - 960 * t)
        path = [p for p in (f(t) for t in np.linspace(0, 1, 16)) if np.linalg.norm(p) < 1130 and clear(p, 250)]
        if len(path) > 4:
            T.stem(w, path, lambda t: 24 + 22 * t, 6, 62, leaf_, thick=12)
    w.part = "ground"
    floor(w, leaf_, 500, 0.6)
    w.part = "coins"
    for k in range(70):
        a = 0.5 + 2.4 * k
        r = 420 * math.sqrt((k + 0.5) / 70)
        s, g = 330 + r * math.cos(a), 640 + 0.6 * r * math.sin(a)
        w.plate(P(s, land(s, g) + 22 + 14 * (k % 3), g), W.unit(U + T.round_about(U, k) * 0.5), T.round_about(U, k), (46, 13, 46), brass)
    w.part = "leaves"                                           # big ones, to hide a lamp under
    for k in range(26):
        a = 2.4 * k + 0.2
        r = 830 + 120 * math.sin(2 * k)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g), g)
        L = 250 + 90 * abs(math.sin(k))
        up = W.unit(U - P(s, 0, g) / 2000)
        x = T.round_about(up, 1.7 * k)
        y = np.cross(up, x)
        if np.linalg.norm(p) > 1080 or not clear(p + up * 150, 330):
            continue
        for h_, L_ in ((x, L), (-x * 0.6 + y * 0.8, L * 0.8), (-x * 0.6 - y * 0.8, L * 0.9)):
            yy = np.cross(up, h_)
            f = lambda t, q: p + up * (L_ * 1.05 * math.sin(2.1 * t)) + h_ * L_ * t * 0.9 + yy * q * L_ * 0.27 * math.sin(math.pi * (0.04 + 0.93 * t)) - up * 24 * abs(q)
            T.sheet(w, f, np.linspace(0.02, 1, 7), np.linspace(-1, 1, 5), leaf_, thick=12)
    w.part = "trees"
    for k, (a, H) in enumerate(((3.9, 1200), (4.6, 1250), (5.3, 1150))):
        s, g = 985 * math.cos(a), 985 * math.sin(a)
        tree(w, P(s, land(s, g), g), H, 50, leaf_, leaf_, k, low=0.45, n=18, L=210)
    for d in T.spread(14, 293, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(130, 60, 1120).tolist(), "target": P(80, 60, 0).tolist(), "fov": 114},
    "spout": {"pos": P(820, -260, 780).tolist(), "target": P(180, 60, 0).tolist(), "fov": 108},
    "him": {"pos": P(-230, 640, 860).tolist(), "target": P(150, 330, 0).tolist(), "fov": 108},
    "lid": {"pos": P(-880, 60, 700).tolist(), "target": P(0, 80, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Gyroid", "membrane": "Rainforest", "cytoplasm": ("Sprig", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Gecko", "Mass"), ("TreeFrog", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
