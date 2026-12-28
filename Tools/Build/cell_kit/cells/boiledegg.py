"""A boiled egg in its cup on a tree stump, with the top off, and the core for the yolk.

The toast is standing by.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "boiledegg"
SEED = 1879
NAME = "Four Minutes Exactly"
DESCRIPTION = "Four minutes, and not a second over, and carried out to be eaten in the sun, because it was that sort of morning. Then the telephone went. Fly in over the broken edge, round the core, which is just as it should be, and out where somebody has tapped too hard. The soldiers have been told to stand until relieved. One of them has been buttered."
ORIGIN = {
    "maker": "a hen, a saucepan, and a very strict uncle",
    "today": "the wall of a cell can not be opened",
    "needs": "a dead flora with a shell, that a pilot can take the top off, once",
}
U = W.unit(np.array([0.05, 0.99, -0.09]))
G = W.unit(np.array([0.72, 0.02, 0.69]) - U * (np.array([0.72, 0.02, 0.69]) @ U))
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



def build(w):
    leaf_, clay, shell = W.TEAMS
    n = 48
    egg = lambda h: 575 * math.sqrt(max(0, 1 - (h / (690 if h < 0 else 830)) ** 2))       # radius at a height
    o_ = lambda a: P(math.cos(a), 0, math.sin(a))
    near = lambda a, b: abs((a - b + math.pi) % math.tau - math.pi)
    edge = lambda a: 330 + 34 * math.sin(5 * a) + 26 * math.sin(11 * a + 1) + 30 * abs(math.sin(8 * a))
    w.part = "shell"
    hs = np.linspace(-560, 420, 17)
    def gone(i, j):
        a, h = math.tau * (j + 0.5) / n, (hs[i] + hs[i + 1]) / 2
        hole = ((near(a, 1.30) - 0) / 0.46) ** 2 + ((h - 40 - 30 * math.sin(9 * a)) / 215) ** 2
        return h > edge(a) or hole < 1
    speck = lambda i, j: clay if (i * 7 + j * 13 + (i * j) % 5) % 29 == 0 else shell
    T.sheet(w, lambda h, a: o_(a) * egg(h) + U * h, hs, np.linspace(0, math.tau, n + 1), speck, skip=gone, thick=13)
    w.part = "cracks"                                           # running away from where it was tapped
    for q in range(7):
        a, h = 1.30 + 0.52 * math.cos(math.tau * q / 7 + 0.3), 40 + 235 * math.sin(math.tau * q / 7 + 0.3)
        da, dh = math.cos(math.tau * q / 7 + 0.3), math.sin(math.tau * q / 7 + 0.3)
        pts = []
        for j in range(5):
            if -380 < h < edge(a) - 20:
                pts.append(o_(a) * (egg(h) + 22) + U * h)
            a, h = a + 0.085 * da + 0.05 * math.sin(5 * j + q), h + 36 * dh + 24 * math.cos(4 * j + q)
        if len(pts) > 1:
            w.rod(pts, 11, 12, 34, clay)
    w.part = "white"                                            # a rim of it, showing inside the edge
    for k in range(46):
        a = math.tau * (k + 0.5) / 46
        h = edge(a) - 34
        w.plate(o_(a) * (egg(h) - 42) + U * h, W.unit(U + o_(a) * 0.3), np.cross(U, o_(a)), (46, 17, math.tau * 470 / 46 * 0.95), leaf_)
    w.part = "cup"
    prof = [(604, -130), (612, -190), (600, -290), (552, -400), (470, -500), (350, -590), (210, -660), (150, -720), (170, -780), (290, -835), (430, -872)]
    vs = np.linspace(0, 1, len(prof))
    m = 46
    T.sheet(w, lambda v, a: o_(a) * np.interp(v, vs, [p[0] for p in prof]) + U * np.interp(v, vs, [p[1] for p in prof]), np.linspace(0, 1, 15), np.linspace(0, math.tau, m + 1),
            lambda i, j: leaf_ if i in (2, 3) and (j // 2 + i) % 2 else clay, thick=14)
    for r, u, k_ in ((618, -122, 48), (446, -880, 38)):
        for k in range(k_):
            a = math.tau * (k + 0.5) / k_
            w.plate(o_(a) * r + U * u, W.unit(U + o_(a)), np.cross(U, o_(a)), (36, 26, math.tau * r / k_ * 0.95), shell)
    w.part = "top"                                              # the lid, put down tidily
    c = P(-690, land(-690, 470) + 30, 470)
    up = W.unit(P(0.45, 0.85, -0.15))
    T.turned(w, c, -up, lambda t: (225 * math.cos(1.40 * t), -150 * math.sin(1.40 * t) + 0 * t), 26, 6, shell, thick=13)
    w.part = "spoon"                                            # against the cup, ready
    a, b = P(655, land(655, 330) + 70, 330), P(740, 330, 70)
    d = W.unit(b - a)
    nn = W.unit(np.cross(d, np.cross(P(1, 0.2, 0.4), d)))
    x = np.cross(nn, d)
    for i in range(6):
        for j in range(5):
            u_, v_ = (i + 0.5) / 3 - 1, (j + 0.5) / 2.5 - 1
            if u_ * u_ + v_ * v_ < 1.05:
                w.plate(a + d * u_ * 118 + x * v_ * 78 + nn * 46 * (u_ * u_ + v_ * v_), W.unit(nn - (d * u_ + x * v_) * 0.7), d, (30, 14, 37), leaf_)
    w.rod([a + d * v + nn * 40 * math.sin(math.pi * min(1, (v - 110) / 500)) for v in np.linspace(120, np.linalg.norm(b - a), 13)], 34, 17, 46, leaf_)
    # toast, cut into soldiers, and in a line
    w.part = "soldiers"
    for k in range(7):
        a = [2.55, 2.85, 3.15, 3.45, 3.75, 5.55, 5.95][k]
        r = 830
        s, g = r * math.cos(a), r * math.sin(a)
        L = 235 + 12 * math.sin(3 * k)
        foot = P(s, land(s, g) + 20, g)
        up = W.unit(U + o_(a) * (-0.03 if k != 4 else 0.30))    # one is at ease
        y = np.cross(up, o_(a))
        if any(not clear(foot + up * v, 440) for v in (0, 200, 400)):
            continue
        for i in range(8):
            for z, t_ in ((o_(a), y), (-o_(a), y), (y, o_(a)), (-y, o_(a))):
                wide = 62 if abs(z @ y) < 0.5 else 38
                off = 38 if abs(z @ y) < 0.5 else 62
                for h in (-1, 1):
                    w.plate(foot + up * L * 2 * (i + 0.5) / 8 + z * off + t_ * h * wide / 2, z, up, (wide * 0.93, 13, L * 2 / 8 * 0.95), clay if abs(z @ y) > 0.5 else shell)
        w.plate(foot + up * (2 * L + 7), up, y, (70, 14, 118), clay)
        for z in (-1, 1):                                       # with eyes front
            w.plate(foot + up * L * 1.72 - o_(a) * 56 + y * z * 24, o_(a), up, (14, 14, 22), leaf_)
    w.part = "crumbs"
    for k in range(40):
        a, r = 2.4 * k, 700 + 260 * ((k * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 24, g)
        if np.linalg.norm(p) < 1160:
            w.plate(p, W.unit(U + 0.5 * T.round_about(U, k)), T.round_about(U, 2 * k), (24, 18, 27), shell if k % 2 else clay)
    w.part = "wood"
    for q in range(19):
        a = math.tau * q / 19 + 0.12 * math.sin(3 * q)
        foot = P(1010 * math.cos(a), 0, 1010 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 430) for v in (0, 250, 500)):
            fir(w, foot, 560 + 130 * math.sin(2 * q), 125, leaf_, 7, 9, None)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4, 470)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(90, 250, 1100).tolist(), "target": P(0, 0, 0).tolist(), "fov": 114},
    "edge": {"pos": P(-430, 880, 520).tolist(), "target": P(0, 60, 0).tolist(), "fov": 110},
    "soldiers": {"pos": P(1000, 160, -380).tolist(), "target": P(0, -60, 0).tolist(), "fov": 112},
    "cup": {"pos": P(-880, -420, 480).tolist(), "target": P(0, -40, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "SeedHead", "membrane": "Shelaiditherself", "cytoplasm": ("Sherd", "layers"), "sky": "Itsaideverytenminutes"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Ant", "Charge"), ("Hummingbird", "Mass"))]
HIVES = []
