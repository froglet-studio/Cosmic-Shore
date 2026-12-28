"""A stone idol sat in a wood with the core in its lap and both hands under it.

It is thought to have been a god of something. It has the look of somebody holding a thing for somebody else.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "stoneidol"
SEED = 2011
NAME = "Put That Back"
DESCRIPTION = "Explorers have been coming for the treasure for four hundred years, and every one of them has got as far as putting out a hand, and has then looked up. Fly in under one elbow, round the core, up past the teeth, and out by the hole in the ear. It has never done anything to anybody. It only looks at you as though it knew your mother."
ORIGIN = {
    "maker": "a village that had been having trouble with the rain",
    "today": "a core lets itself be taken by whoever is nearest",
    "needs": "a dead flora of carved stone with a face, that turns to look at the team that is taking the core",
}
U = W.unit(np.array([0.05, 0.99, 0.05]))
G = W.unit(np.array([0.7, -0.03, 0.71]) - U * (np.array([0.7, -0.03, 0.71]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 890.0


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



def box(w, c, a, b, h, dom, tile=80, thick=10, skip=()):
    """A hollow box about `c`: half extents a (along S), b (along U), h (along G), tiled; `skip` names faces left off."""
    ax = {"s": (S, a), "u": (U, b), "g": (G, h)}
    for k, (n, d) in ax.items():
        (p, dp), (q, dq) = [ax[j] for j in "sug" if j != k]
        for z in (-1, 1):
            if (k, z) in skip:
                continue
            i, j = max(1, round(2 * dp / tile)), max(1, round(2 * dq / tile))
            for x in range(i):
                for y in range(j):
                    w.plate(c + n * d * z + p * dp * (2 * (x + 0.5) / i - 1) + q * dq * (2 * (y + 0.5) / j - 1), n, q,
                            (2 * dp / i * 0.95, thick, 2 * dq / j * 0.95), dom(k, x, y) if callable(dom) else dom)



def slab(w, p, q, wide, high, up, dom, band=None, n=None):
    """A square stone limb from p to q, four faces, with a carved band every third block."""
    d = W.unit(q - p)
    L = np.linalg.norm(q - p)
    y = W.unit(up - d * (up @ d))
    x = np.cross(d, y)
    k_ = n or max(2, round(L / 62))
    for i in range(k_):
        c = p + d * L * (i + 0.5) / k_
        dd = band if band is not None and i % 3 == 1 else dom
        for z in (-1, 1):
            for v in (-0.25, 0.25):
                w.plate(c + y * z * high / 2 + x * wide * v, y, d, (wide * 0.47, 15, L / k_ * 0.95), dd)
                w.plate(c + x * z * wide / 2 + y * high * v, x, d, (high * 0.47, 15, L / k_ * 0.95), dd)
    for z, e in ((-1, p), (1, q)):
        for v in (-0.25, 0.25):
            w.plate(e + x * wide * v, d, y, (wide * 0.47, 15, high * 0.9), dom)


def build(w):
    leaf_, carve, stone = W.TEAMS
    w.part = "seat"                                             # three broad steps, and a frieze
    for k, (a, h, u) in enumerate(((420, 400, -840), (330, 330, -770))):
        box(w, P(0, u, -60), a, 34, h, lambda f, x, y: carve if f != "u" and (x + y) % 3 == 0 else stone, 74, 15, skip=(("u", -1),))
    w.part = "back"                                             # a broad back, following the core round behind
    vs = np.linspace(-1, 1, 15)
    us = np.linspace(-700, 520, 19)
    wide = lambda u: np.interp(u, [-700, -400, -100, 250, 420, 520], [360, 390, 440, 560, 540, 360])
    f = lambda v, u: P(wide(u) * v, u, -470 - 100 * (1 - v * v) + 26 * math.cos(v * 9))
    T.sheet(w, f, vs, us, lambda i, j: carve if j in (4, 11) and i % 2 == 0 else stone, thick=16)
    chest = lambda v, u: P(wide(u) * v * 0.8, u, -400 - 90 * (1 - v * v))
    T.sheet(w, chest, np.linspace(-1, 1, 11), np.linspace(270, 500, 5), stone, skip=lambda i, j: np.linalg.norm(chest(-0.9 + 0.2 * i, 300 + 57 * j)) < 445, thick=16)
    w.part = "arms"
    for z in (-1, 1):
        sh, el, wr = P(z * 560, 390, -430), P(z * 730, -110, -120), P(z * 440, -420, 330)
        slab(w, sh, el, 168, 168, G, stone, carve)
        slab(w, el + P(0, -30, 30), wr, 150, 150, U, stone, carve)
        T.turned(w, sh + U * 60, W.unit(P(z * 0.6, 1, 0)), lambda t: (150 * math.cos(1.4 * t), 110 * math.sin(1.4 * t)), 14, 4, stone, thick=15)
        for r, dom in ((104, carve), (118, leaf_)):             # an armlet
            pass
        w.part = "hands"
        for k in range(5):                                      # flat fingers, under the core and up round the front
            g = 130 + 74 * k
            pts = [P(z * (420 - 14 * k), -440, g), P(z * 260, -500 + 10 * k, g + 10), P(z * 90, -505 + 20 * k, g + 20)] if k < 4 else [P(z * 440, -420, 400), P(z * 470, -280, 420), P(z * 450, -150, 400)]
            pts = [p if np.linalg.norm(p) > 470 else p * 470 / np.linalg.norm(p) for p in W.resample(pts, 44)]
            w.rod(pts, 62, 40, 42, stone)
        w.part = "arms"
    w.part = "legs"                                             # crossed, with the soles of the feet turned up
    for z in (-1, 1):
        slab(w, P(z * 330, -690, -240), P(z * 720, -650, 210), 180, 160, U, stone, carve)
        slab(w, P(z * 700, -665, 260), P(z * 130, -690, 500), 160, 140, U, stone, carve)
        for i in range(4):
            w.plate(P(z * (80 - 46 * i) - z * 10, -590, 505 + 8 * i), U, G, (40, 30, 90), stone)
    # the head, square, with everything on it a little too big
    w.part = "head"
    C = P(0, 735, -330)
    box(w, C, 210, 175, 190, stone, 70, 16, skip=(("g", 1),))
    for i in range(6):                                          # the face, left out where the mouth and the eyes go
        for j in range(5):
            p = C + P(-175 + 70 * i, -140 + 70 * j, 192)
            if j == 1 and 1 <= i <= 4 or j == 3 and i in (1, 4):
                continue
            w.plate(p, G, U, (66, 16, 66), stone)
    F_ = C + G * 200
    w.part = "face"
    for z in (-1, 1):
        e = F_ + P(z * 105, 70, 14)
        for r, m, dom in ((62, 16, carve), (38, 10, leaf_)):
            w.ring(e, G, r, 21, 24, m, dom)
        w.plate(e + G * 6, G, U, (30, 26, 30), carve)
        w.rod([F_ + P(z * (30 + 150 * t), 150 + 20 * math.sin(math.pi * t) - 30 * t, 26) for t in np.linspace(0, 1, 6)], 34, 34, 30, stone)
        for k in range(3):                                      # tattoos down the cheek
            w.plate(F_ + P(z * (150 + 18 * k), -40 - 26 * k, 18), G, P(z, -0.8, 0), (13, 14, 74), carve)
        c = C + P(z * 232, -10, 30)                             # ear rings that you can fly by
        w.ring(c + P(z * 34, -90, 0), W.unit(P(z, 0, 0.25)), 82, 28, 26, 18, carve)
        w.plate(c + U * 40, S * z, U, (90, 26, 130), stone)
    for k in range(6):                                          # the nose
        w.plate(F_ + P(0, 64 - 24 * k, 34 + 9 * k), G, S, (22, 40, 44 + 9 * k), stone)
    for k in range(9):                                          # and two rows of teeth
        for z in (-1, 1):
            w.plate(F_ + P(-128 + 32 * k, -76 + z * 24, 16), G, U, (27, 30, 42), leaf_ if k % 4 != 1 else carve)
    w.rod([F_ + P(s, -24, 26) for s in np.linspace(-160, 160, 8)], 22, 26, 43, stone)
    w.rod([F_ + P(s, -130, 26) for s in np.linspace(-160, 160, 8)], 22, 26, 43, stone)
    w.part = "crown"                                            # a fan of stone feathers
    for k in range(13):
        a = math.pi * (0.06 + 0.88 * k / 12)
        d = P(math.cos(a), math.sin(a), 0)
        for i in range(5):
            p = C + P(0, 40, -40) + d * (262 + 40 * i)
            if np.linalg.norm(p) < 1145:
                w.plate(p, G, d, (36 + 9 * i, 18, 38), carve if (i + k) % 2 else stone)
    w.part = "roots"                                            # a fig has sat down on one shoulder of it
    seat = P(560, 560, -470)
    ends = [P(760, 100, -420), P(660, -300, -560), P(420, -200, -640), P(250, 300, -640), P(730, -560, -300)]
    for q, e in enumerate(ends):
        foot = P((e @ S) * 1.08, land((e @ S) * 1.08, (e @ G) * 1.1) + 6, (e @ G) * 1.1)
        pts = W.resample([seat, seat * 0.5 + e * 0.5 + P(60, 90, -60), e, foot], 46)
        pts = [p for p in pts if 440 < np.linalg.norm(p) < 1140]
        T.stem(w, pts, lambda t: 34 - 14 * t, 7, 46, leaf_, thick=13)
    for q in range(6):
        d = W.unit(P(0.5 + 0.4 * math.cos(q), 0.55, -0.4 + 0.6 * math.sin(q)))
        pts = [seat + d * v for v in np.linspace(10, 330, 8)]
        pts = [p for p in pts if np.linalg.norm(p) < 1130]
        T.stem(w, pts, lambda t: 24 - 12 * t, 7, 44, leaf_, thick=12)
        for i, p in enumerate(pts[2:]):
            for z in (-1, 1):
                T.leaf(w, p, W.unit(W.unit(np.cross(d, U)) * z + d * 0.5), U, 110, 70, leaf_, fold=0.2, thick=11)
    w.part = "offerings"                                        # what people have brought instead
    for k in range(7):
        s = -300 + 100 * k
        c = P(s, land(s, 700) + 6, 700 + 30 * math.sin(2 * k))
        T.turned(w, c, U, lambda t: (22 + 26 * t, 48 * t), 10, 3, carve, thick=12)
        for q in range(3):
            T.turned(w, c + U * 50 + T.round_about(U, 2.1 * q + k) * 17, U, lambda t: (19 * math.sin(math.pi * (0.1 + 0.8 * t)), 36 * t), 7, 3, leaf_ if (q + k) % 2 else stone, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (abs(foot @ S) < 620 and foot @ G < 0):
            tree(w, foot, 980, 48, carve, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (abs(p @ S) < 620 and p @ G < 0):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(210, 220, 1090).tolist(), "target": P(0, 90, 0).tolist(), "fov": 118},
    "elbow": {"pos": P(-960, 60, 560).tolist(), "target": P(0, 60, 0).tolist(), "fov": 114},
    "face": {"pos": P(330, 720, 740).tolist(), "target": P(0, 260, -60).tolist(), "fov": 110},
    "behind": {"pos": P(-640, 330, -900).tolist(), "target": P(0, 60, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Notanotherstep", "membrane": "Sittinggiant", "cytoplasm": ("Harvest", "layers"), "sky": "Hewasageneral"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Gecko", "Time"), ("Hummingbird", "Mass"))]
HIVES = []
