"""A columbine, five long-tailed petals in a ring with the core in the middle of them.

Turn it over and it is five doves drinking from one dish. That is where the name is from.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "columbine"
SEED = 2293
NAME = "Five Doves"
DESCRIPTION = "Look at it from the front and it is a flower, blue and white and very correct. Now go round to the back. Five doves, with their heads together and their necks bent, all drinking out of the one dish, and not one of them has noticed you. They keep the sweet part at the very far end of their necks, where only a long tongue will reach. Fly in between two wings, round the core, up one long neck to the end if you fit, and leave quietly. You would not want to startle them."
ORIGIN = {
    "maker": "a wood with some light in it, and a moth with a long tongue",
    "today": "a crystal in a cell sits where anybody can take it",
    "needs": "a flora that keeps its crystals at the far end of a narrow tube, for a pilot who can fly it",
}
U = W.unit(np.array([0.05, 0.99, 0.03]))
G = W.unit(np.array([0.7, -0.04, -0.71]) - U * (np.array([0.7, -0.04, -0.71]) @ U))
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


AXIS = W.unit(G * 0.86 + U * 0.34 + S * 0.10)


def dove(w, c, k, ax, skin_, white, gold, na=26, nt=30, thick=13, stamens=26):
    """A whole columbine about c, k its size, looking along ax."""
    x = W.unit(np.cross(U, ax))
    y = np.cross(ax, x)
    part = w.part
    tt = [0, 0.10, 0.24, 0.42, 0.60, 0.78, 0.90, 0.96, 1]
    zz = [500, 380, 170, -130, -430, -720, -850, -850, -810]
    rr = [735, 715, 690, 640, 530, 440, 500, 570, 610]
    ww = [285, 250, 212, 170, 112, 62, 44, 58, 26]
    for q in range(5):
        a = math.tau * q / 5 + math.pi / 2
        o, side = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        mid = lambda t: o * np.interp(t, tt, rr) + ax * np.interp(t, tt, zz)
        def f(b, t):
            d = W.unit(mid(min(1, t + 0.02)) - mid(max(0, t - 0.02)))
            n = np.cross(side, d)
            wide = np.interp(t, tt, ww)
            flare = 1 + 0.10 * math.cos(b) * max(0, 0.2 - t) / 0.2
            return c + (mid(t) + (side * math.sin(b) * 1.05 + n * math.cos(b)) * wide * flare) * k
        w.part = part + " petals"
        T.sheet(w, f, [math.tau * i / na for i in range(na + 1)], np.linspace(0, 1, nt), lambda i, j: white if j < 0.27 * nt else skin_, thick=thick)
        w.part = part + " wings"                                # the flat ones between
        a2 = a + math.pi / 5
        o2, s2 = x * math.cos(a2) + y * math.sin(a2), -x * math.sin(a2) + y * math.cos(a2)
        g = lambda u, t: c + (o2 * (470 + 610 * t) + ax * (-190 + 330 * t - 60 * u * u) + s2 * u * 190 * math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.9) * k
        T.sheet(w, g, np.linspace(-1, 1, max(3, na // 4)), np.linspace(0, 1, max(5, nt // 2)), skin_, thick=thick)
    if stamens:
        w.part = part + " threads"
        for q in range(stamens):
            a = W.GOLDEN * q
            o = x * math.cos(a) + y * math.sin(a)
            z1 = 300 + 130 * ((q * 0.7549) % 1)
            pts = [c + (o * r + ax * z) * k for r, z in ((450, -40), (458, 120), (440, z1))]
            w.rod(pts, 15, 14, 36, white)
            w.plate(pts[-1] + ax * 26, o, ax, (30, 26, 44), gold)
    w.part = part


def build(w):
    leaf_, white, skin_ = W.TEAMS
    w.part = "flower"
    dove(w, U * 0, 1.0, AXIS, skin_, white, leaf_)
    w.part = "hub"
    T.turned(w, -AXIS * 640, AXIS, lambda t: (np.interp(t, [0, 0.4, 1], [40, 150, 280]), 190 * t), 22, 5, leaf_, thick=12)
    w.part = "stalk"
    top = -AXIS * 660
    line = [p for p in W.resample([top, -AXIS * 860, P(-60, 0, -1000), P(-160, -330, -960), P(-200, land(-200, -760), -760)], 38) if np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 30 + 18 * t, 9, 38, leaf_, thick=12)
    w.part = "small"                                            # a dovecote
    for q, (s, u, g, k) in enumerate(((-650, 560, -330, 0.185), (640, 620, -300, 0.165), (-80, 930, -260, 0.14), (780, 80, -520, 0.17))):
        c = P(s, u, g)
        ax = W.unit(-c * 0.5 + 900 * G + 200 * U)
        dove(w, c, k, ax, skin_, white, leaf_, na=9, nt=11, thick=11, stamens=0)
        b = c - ax * 640 * k
        pts = [p for p in W.resample([b, b - ax * 80, W.unit(b - 420 * G - U * 200) * 1090], 34) if 440 < np.linalg.norm(p) < 1112]
        if len(pts) > 2:
            w.rod(pts, 20, 18, 33, leaf_)
    w.part = "leaves"                                           # in threes, and each of those in three
    for q in range(17):
        a = 2.39996 * q + 0.2
        r = 380 + 430 * ((q * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 64, g)
        if not 660 < np.linalg.norm(c) < 1040 or not clear(c, 290):
            continue
        e = W.unit(P(math.cos(a), 0.25, math.sin(a)))
        side = W.unit(np.cross(U, e))
        n = np.cross(e, side)
        n = n if n @ U > 0 else -n
        for b in (-1.15, 0, 1.15):
            d = W.unit(e * math.cos(b) + side * math.sin(b))
            fan = lambda u, t, d=d: c + d * (30 + 150 * t * (1 - 0.16 * math.cos(3 * math.pi * u) ** 2)) + np.cross(n, d) * u * (16 + 74 * t) + n * 14 * u * u
            T.sheet(w, fan, np.linspace(-1, 1, 5), np.linspace(0, 1, 5), leaf_, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 880 or foot @ G > 330):
            tree(w, foot, 980, 48, white, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 880 or p @ G > 330):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(190, 420, 1020).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "above": {"pos": P(600, 830, 460).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "the doves": {"pos": P(360, -250, -1020).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "below": {"pos": P(110, -560, 960).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Posy", "membrane": "Insideflower", "cytoplasm": ("Feather", "layers"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Hummingbird", "Time"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hornet", "Charge"))]
HIVES = []
