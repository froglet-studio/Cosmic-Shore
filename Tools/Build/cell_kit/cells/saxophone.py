"""A saxophone stood up in a clearing, with the core coming out of the bell.

Somebody was asked to go and practise a bit further away. This is a bit further away.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "saxophone"
SEED = 2111
NAME = "A Bit Further Away"
DESCRIPTION = "They said it was very good, and could it perhaps be very good in the garden. Then they said the shed. Fly down the neck, in along the keys, round the bow at the bottom, and up out of the bell past the core, which is the note. It is only the one so far, but it is a good one, and it has been going since Tuesday. All of the owls have moved in closer. One of them has started to nod."
ORIGIN = {
    "maker": "a Belgian, who fell down a great many stairs as a boy and got up again",
    "today": "a cell is seen and is not heard",
    "needs": "a dead flora that is a tube with holes in it, and sounds a different note for each hole a pilot closes",
}
U = W.unit(np.array([0.04, 0.99, -0.05]))
G = W.unit(np.array([0.71, 0.05, 0.7]) - U * (np.array([0.71, 0.05, 0.7]) @ U))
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



def build(w):
    leaf_, keys, brass = W.TEAMS
    n = 44
    A = [math.tau * i / n for i in range(n + 1)]
    lean = W.unit(P(-0.10, 1, 0.12))
    e1 = W.unit(np.cross(lean, G))
    e2 = np.cross(e1, lean)
    w.part = "bell"                                             # it opens round the core like a flower
    prof = lambda t: (np.interp(t, [0, 0.25, 0.55, 0.8, 1], [236, 430, 486, 560, 730]), np.interp(t, [0, 0.25, 0.55, 0.8, 1], [-560, -300, 40, 250, 350]))
    def bell(a, t):
        r, h = prof(t)
        return lean * h + (e1 * math.cos(a) + e2 * math.sin(a)) * r
    T.sheet(w, bell, A, np.linspace(0, 1, 20), brass, thick=11)
    rim = lean * 356
    w.ring(rim, lean, 738, 40, 30, 74, keys)
    for k in range(66):                                         # engraved, with ferns, because it was a wood he liked
        a, t = 2.39996 * k, 0.34 + 0.5 * ((k * 0.618) % 1)
        p = bell(a, t)
        o = W.unit(p - lean * (p @ lean))
        w.plate(p + o * 22, o, W.unit(lean + 0.8 * math.sin(5 * k) * np.cross(o, lean)), (17, 13, 60), leaf_)
    w.part = "bow"                                              # round the bottom, and up again
    X = 800.0
    low = lean * -560
    pts = [low, low + lean * -120 + S * 70, low + lean * -200 + S * 260, P(610, -640, -60), P(750, -470, -60), P(X, -260, -60)]
    path = list(W.resample(pts, 44))
    T.stem(w, path, lambda t: 232 - 82 * t, 24, 44, brass, thick=11)
    w.part = "body"
    top = P(740, 560, -60)
    body = W.resample([P(X, -260, -60), P(X, 100, -60), top], 44)
    body = list(body)
    T.stem(w, body, lambda t: 148 - 62 * t, 18, 44, brass, thick=11)
    for c, r in ((path[-1], 176), (body[-1], 108), (path[len(path) // 5], 236)):
        i = min(range(len(path + body)), key=lambda i: np.linalg.norm((list(path) + list(body))[i] - c))
        q = list(path) + list(body)
        d = W.unit(q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)])
        w.ring(c, d, r + 12, 34, 26, int(r / 7), keys)
    w.part = "neck"                                             # over the top, to where you put your mouth
    neck = W.resample([top, top + U * 130 + S * -10, P(640, 800, -20), P(480, 860, 40), P(320, 830, 110)], 36)
    neck = [p for p in neck if np.linalg.norm(p) < 1090]
    T.stem(w, neck, lambda t: 74 - 26 * t, 12, 36, brass, thick=11)
    e, d = neck[-1], W.unit(neck[-1] - neck[-2])
    T.turned(w, e - d * 10, d, lambda t: (62 - 34 * t, 190 * t), 12, 5, keys, thick=12)
    w.plate(e + d * 110 - U * 52, U, d, (54, 11, 150), leaf_)
    w.part = "keys"                                             # a cup over every hole, and a rod down the side of it
    out = W.unit(P(0.55, 0, 0.84))
    for k in range(9):
        t = 0.06 + 0.105 * k
        q = body[int(t * (len(body) - 1))]
        r = 148 - 62 * t
        big = 78 - 4.6 * k
        c = q + out * (r + 44)
        for j, rr in enumerate((big * 0.28, big * 0.72)):
            m = max(4, int(math.tau * rr / 34))
            for i in range(m):
                a = math.tau * (i + 0.5) / m
                o = np.cross(U, out) * math.cos(a) + U * math.sin(a)
                w.plate(c + o * rr - out * 6 * j, out, np.cross(out, o), (big * 0.40, 13, math.tau * rr / m * 0.9), keys)
        w.plate(c - out * 26 + np.cross(U, out) * big * 0.9, out, np.cross(U, out), (17, 13, 66), leaf_)
    for z, r in ((0.86, 34), (1.0, 20)):
        side = W.unit(P(z, 0, 0.84 - z * 1.1))
        w.rod([q + side * (148 - 62 * i / len(body) + r) for i, q in enumerate(body)], 17, 17, 43, leaf_)
    for k in range(4):                                          # and the big ones on the bell
        a = -0.5 + 0.42 * k
        p = bell(a, 0.20 + 0.10 * k)
        o = W.unit(p - lean * (p @ lean))
        T.turned(w, p + o * 26, o, lambda t: (88 - 30 * t, 34 * t), 14, 2, keys, thick=12)
        T.turned(w, p + o * 62, o, lambda t: (52 * math.cos(1.45 * t), 20 * t), 10, 2, leaf_, thick=11)
    w.part = "brace"
    for v in (-120, 40):
        w.rod([lean * v + S * 560, P(X - 150, v, -60)], 34, 26, 42, keys)
    w.part = "notes"                                            # they come up out of it, and hang about
    for k in range(8):
        a = 2.39996 * k + 0.6
        c = lean * (560 + 48 * k) + (e1 * math.cos(a) + e2 * math.sin(a)) * (440 - 26 * k)
        if np.linalg.norm(c) > 1080:
            continue
        f = W.unit(P(0.2, 0, 1))
        s = np.cross(U, f)
        T.turned(w, c - s * 34, W.unit(s + 0.4 * U), lambda t: (34 * math.sin(math.pi * (0.1 + 0.8 * t)), 74 * t), 9, 4, keys, thick=11)
        w.rod([c + s * 34 + U * v for v in (6, 44, 82, 120, 158)], 13, 13, 36, keys)
        w.plate(c + s * 58 + U * 138, f, W.unit(s - 0.7 * U), (26, 11, 62), keys)
    w.part = "case"                                             # open in the grass behind it, with a few leaves thrown in
    c = P(-420, land(-420, 250) + 40, 250)
    d = W.unit(P(0.5, 0, 0.86))
    q = np.cross(U, d)
    for i in range(9):
        for j in range(4):
            w.plate(c + d * 50 * (i - 4) + q * 48 * (j - 1.5), U, d, (45, 12, 47), keys)
            w.plate(c + d * 50 * (i - 4) - q * (118 + 14 * j) + U * (30 + 44 * j), W.unit(q + 0.3 * U), d, (42, 12, 47), leaf_)
        w.plate(c + d * 50 * (i - 4) + q * 100 + U * 34, q, d, (56, 12, 47), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 700 or (foot @ S > 420 and foot @ G > -330)):
            tree(w, foot, 980, 48, keys, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 700 or (p @ S > 420 and p @ G > -330)):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(200, 640, 900).tolist(), "target": P(390, 90, 0).tolist(), "fov": 120},
    "bell": {"pos": P(-760, 640, 560).tolist(), "target": P(80, 60, 0).tolist(), "fov": 114},
    "keys": {"pos": P(1010, 60, 480).tolist(), "target": P(200, 40, 0).tolist(), "fov": 116},
    "behind": {"pos": P(260, 420, -1010).tolist(), "target": P(160, 40, 0).tolist(), "fov": 116},
}
PARTS = {"nucleus": "Windings", "membrane": "Tendrils", "cytoplasm": ("Helix", "layers"), "sky": "Horizon"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hummingbird", "Time"), ("Hornet", "Charge"))]
HIVES = []
