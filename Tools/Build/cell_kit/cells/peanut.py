"""A peanut cracked open, with the core for one nut and the other nut still in its red paper.

It is not a nut. It is a pea that went to a great deal of trouble.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "peanut"
SEED = 2393
NAME = "It Planted Itself"
DESCRIPTION = "It makes a small yellow flower, up in the light, like anybody. Then, when the flower is over, it lets down a stalk, and pushes the end of it into the ground, and grows its nuts down there in the dark, where nobody would think to look for something that had been a flower. It does not need a squirrel. It has buried its own. Fly in where the shell has cracked, round the core, along through the narrow part to the other one in its red paper, and back. It is always two. They keep each other company."
ORIGIN = {
    "maker": "warm sand, and a plant that trusts nobody",
    "today": "a flora in a cell scatters its young, and hopes",
    "needs": "a flora that bends down and plants its own seed in the ground beside it",
}
U = W.unit(np.array([-0.04, 0.99, 0.04]))
G = W.unit(np.array([-0.71, -0.01, 0.7]) - U * (np.array([-0.71, -0.01, 0.7]) @ U))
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


X_ = W.unit(S * 0.97 + U * 0.20 + G * 0.05)
OPEN = W.unit(G * 0.78 + U * 0.62)
OPEN = W.unit(OPEN - X_ * (OPEN @ X_))


def hull(w, c, k, x, o, shell, paper, rib, gap=1.0, na=54, nx=43, thick=12, ribs=True, big=True):
    """A pod of two rooms about c, k its size, lying along x and open towards o by `gap` radians either way."""
    y = np.cross(x, o)
    xs = [-655, -600, -480, -260, 0, 260, 450, 560, 640, 780, 930, 1040, 1095]
    rs = [40, 230, 440, 585, 625, 565, 400, 315, 300, 325, 285, 165, 40]
    ok = lambda p: 424 < np.linalg.norm(p) < 1124
    part = w.part
    def f(a, t, in_=0.0):
        X = -655 + 1750 * t
        r = np.interp(X, xs, rs)
        bump = 1 + 0.022 * math.cos(11 * a) + 0.020 * math.cos(X / 34.0)
        return c + (x * X + (o * math.cos(a) + y * math.sin(a)) * (r * bump - in_)) * k
    ragged = lambda t: gap * (0.35 + 0.65 * math.sin(math.pi * min(1, max(0, 0.06 + 0.88 * t))) ** 0.5) + 0.07 * math.sin(23 * t) + 0.05 * math.sin(41 * t)
    A = np.linspace(-math.pi, math.pi, na + 1)
    shut = lambda i, j, n: abs((A[i] + A[i + 1]) / 2) < ragged((j + 0.5) / (n - 1))
    w.part = part + " shell"
    T.sheet(w, f, A, np.linspace(0, 1, nx), shell, thick=thick, skip=lambda i, j: shut(i, j, nx) or not ok(f((A[i] + A[i + 1]) / 2, (j + 0.5) / (nx - 1))))
    if paper is not None:
        w.part = part + " paper"
        T.sheet(w, lambda a, t: f(a, 0.05 + 0.90 * t, 46), A, np.linspace(0, 1, nx - 5), paper, thick=thick,
                skip=lambda i, j: abs((A[i] + A[i + 1]) / 2) < ragged(0.05 + 0.90 * (j + 0.5) / (nx - 6)) + 0.05 or not ok(f((A[i] + A[i + 1]) / 2, 0.05 + 0.9 * (j + 0.5) / (nx - 6), 46)))
    if ribs:                                                    # the net on the outside of it
        w.part = part + " net"
        for q in range(9):
            a = 1.22 + (math.tau - 2.44) * q / 8
            pts = [f(a + 0.05 * math.sin(14 * t + q), t, -26) for t in np.linspace(0.05, 0.96, 60)]
            pts = [p for p in W.resample(pts, 42) if ok(p)]
            w.rod(pts, 28, 20, 41, rib)
    w.part = part


def kernel(w, c, k, d, skin_, meat, bare=0.35):
    """A nut in its paper, with one end slipped out."""
    T.turned(w, c - d * 210 * k, d, lambda t: (np.interp(t, [0, 0.10, 0.35, 0.7, 0.92, 1], [40, 130, 186, 170, 104, 24]) * k, 430 * t * k), max(9, int(20 * k ** 0.5)), max(6, int(13 * k ** 0.5)), lambda i, j: meat if j > (1 - bare) * 13 * k ** 0.5 else skin_, thick=12)


def build(w):
    leaf_, paper, shell = W.TEAMS
    w.part = "pod"
    hull(w, U * 0, 1.0, X_, OPEN, shell, paper, leaf_)
    w.part = "other one"
    kernel(w, X_ * 815 - OPEN * 40, 1.02, X_, paper, leaf_)
    w.part = "peg"                                              # what let it down
    line = [p for p in W.resample([-X_ * 660, -X_ * 780 + U * 40, P(-880, 110, -50), P(-925, 260, -80), P(-915, 420, -120), P(-850, 580, -170), P(-740, 720, -220), P(-590, 830, -270), P(-420, 890, -310), P(-250, 900, -340)], 38) if np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 36, 8, 38, leaf_, thick=12)
    w.part = "more"
    for q, (s, u, g, k, a, gp) in enumerate(((-520, 420, -560, 0.20, -1.2, 0.0), (330, 560, -620, 0.21, -0.5, 1.0), (720, 480, -420, 0.19, -1.0, 0.0), (0, 700, -640, 0.17, -1.4, 0.0), (840, 60, -500, 0.18, 0.2, 1.0))):
        c = P(s, u, g)
        x = W.unit(S * math.cos(a) + U * math.sin(a))
        o = W.unit(G - x * (G @ x))
        hull(w, c, k, x, o, shell, None, leaf_, gap=gp if gp else 0.02, na=16, nx=13, thick=11, ribs=False)
        if gp:
            kernel(w, c + x * 800 * k, 0.95 * k, x, paper, leaf_, bare=0.0)
            T.turned(w, c - x * 330 * k, x, lambda t: (400 * k * math.sin(math.pi * (0.06 + 0.88 * t)), 680 * k * t), 12, 7, paper, thick=11)
        e = c - x * 660 * k
        top = W.unit(e + U * 330) * 1090
        w.rod([p for p in W.resample([e, (e + top) / 2 + S * 40 * math.sin(q), top], 36) if 440 < np.linalg.norm(p) < 1112], 20, 18, 35, leaf_)
    w.part = "half"                                             # the other side of the shell, face down in the moss
    x = W.unit(P(0.8, 0.05, -0.6))
    c = P(-250, land(-250, 560) + 60, 560)
    hull(w, c, 0.30, x, -U, shell, None, leaf_, gap=1.45, na=20, nx=17, thick=11, ribs=False)
    w.part = "flowers"                                          # up in the light, like anybody
    for q in range(8):
        a = 2.39996 * q
        c = P(560 * math.cos(a), 830 - 60 * (q % 3), -330 + 330 * math.sin(a))
        if np.linalg.norm(c) > 1050 or not clear(c, 350):
            continue
        d = W.unit(-c + 800 * G)
        sd = W.unit(np.cross(U, d))
        up = np.cross(d, sd)
        for b, L in ((1.57, 105), (0.5, 72), (2.64, 72), (-0.9, 52), (-2.2, 52)):
            e = sd * math.cos(b) + up * math.sin(b)
            T.leaf(w, c + e * 12, e, d, L, 66, paper, fold=0.12, thick=11)
    w.part = "leaves"                                           # in fours, and they shut at night
    for q in range(17):
        a = 2.39996 * q + 0.7
        r = 330 + 520 * math.sqrt((q + 0.5) / 17)
        s, g = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g) + 90 + 60 * math.sin(3 * q), g)
        if not 660 < np.linalg.norm(c) < 1030 or not clear(c, 300) or math.hypot(s + 250, g - 560) < 260:
            continue
        d = W.unit(P(math.cos(a), 0.2, math.sin(a)))
        sd = W.unit(np.cross(U, d))
        n = np.cross(d, sd)
        n = n if n @ U > 0 else -n
        for p0, b in ((70, 0.45), (70, -0.45), (0, 1.35), (0, -1.35)):
            e = d * math.cos(b) + sd * math.sin(b)
            T.leaf(w, c + d * p0 + e * 16, e, n, 132, 82, leaf_, fold=0.15, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 930 or foot @ G > 280):
            tree(w, foot, 980, 48, paper, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 930 or p @ G > 280):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(-60, 330, 1080).tolist(), "target": P(-60, 0, 0).tolist(), "fov": 122},
    "above": {"pos": P(230, 930, 560).tolist(), "target": P(60, 0, 0).tolist(), "fov": 120},
    "along": {"pos": P(-930, 260, 580).tolist(), "target": P(60, 0, 0).tolist(), "fov": 118},
    "below": {"pos": P(330, -560, 880).tolist(), "target": P(0, 0, 0).tolist(), "fov": 118},
}
PARTS = {"nucleus": "Grove", "membrane": "Bakehouse", "cytoplasm": ("Acorn", "layers"), "sky": "Itisforthewinter"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Wisp", "Charge"), ("Butterfly", "Time"), ("Ant", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"))]
HIVES = []
