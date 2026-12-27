"""One squirting cucumber the instant after, a bristly pod round the core with its cork blown out, and everything it had going all the way round the cell in one jet.

It had been feeling a bit full.
"""
import math

import numpy as np

import land as order
import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "squirtingcucumber"
SEED = 2939
NAME = "Stand Well Back"
DESCRIPTION = "Do not touch it. It has been filling up since June. It is a small fat hairy cucumber on a bent stalk, and it is under more pressure than a lorry tyre, and it is trying to think about something else. A bee went past earlier and it was a very near thing. Then a leaf comes down, one leaf, and just brushes it, and off it goes. The whole cucumber jumps off its own stalk backwards, and everything it has ever had comes out of the hole at sixty miles an hour, seeds and all, and goes right round and very nearly hits it in the back of the head. It feels so much better. Fly along the jet, in at the hole where the stalk was, round the core, and do not brush against anything."
ORIGIN = {
    "maker": "a hot roadside, a long summer, and one leaf",
    "today": "a flora spreads by sowing the sites beside it",
    "needs": "a flora that stores what it eats and, at one touch, throws all its seed right across the cell",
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


def pod(w, c, k, ax, x, skin, line, spike, big=True, mouth=True):
    """A fat bristly pod along `ax`, its hole at the far end of -ax."""
    y = np.cross(ax, x)
    ok = (lambda p: 442 < np.linalg.norm(p) < 1108 and clear(p, 190)) if big else (lambda p: np.linalg.norm(p) < 1108)
    prof = lambda v: (590 * math.sin(math.pi * (0.12 + 0.88 * v) ** 0.92) ** 0.62 + 6, -790 + 1640 * v)
    na, nv = (36, 32) if big else (9, 8)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0, 1, nv + 1)
    def f(a, v, more=0.0):
        r, h = prof(v)
        return c + ((x * math.cos(a) + y * math.sin(a)) * (r + more) + ax * h) * k
    split = lambda i, j: big and abs((A[i] + math.pi / na + math.pi) % math.tau - math.pi) < 0.50 and 9 < j < 24
    part = w.part
    w.part = part + " skins"
    T.sheet(w, f, A, V, (lambda i, j: line if i % 6 == 0 or j < 2 else skin) if big else skin, thick=13 if big else 11,
            skip=lambda i, j: split(i, j) or not ok(f((A[i] + A[i + 1]) / 2, (V[j] + V[j + 1]) / 2)))
    w.part = part + " bristles"
    for j in range(2, nv - 1, 3 if big else 4):
        for i in range(0, na, 3):
            a, v = (i + 1.5 * (j % 2) + 0.5) * math.tau / na, (j + 0.5) / nv
            if split(int(i + 1.5 * (j % 2)) % na, j):
                continue
            p, e = f(a, v, 16 / k), f(a, v, 16 / k + (88 if big else 150))
            e = e + ax * 26 * k
            if ok(p) and ok(e):
                w.rod([p, e], 15 if big else 10, 13 if big else 10, 86 if big else 150 * k, spike)
    w.part = part


def build(w):
    leaf_, jet, skin = W.TEAMS
    ax = W.unit(-S * 0.80 + U * 0.52 + G * 0.10)                # the way it jumped
    x = W.unit(G - ax * (G @ ax)); y = np.cross(ax, x)
    w.part = "great"
    pod(w, U * 0, 1.0, ax, x, skin, jet, skin)
    w.part = "jet"                                              # and everything else, the other way, and round
    n = W.unit(U * 0.93 + G * 0.36)                             # the pole it goes round
    e0 = W.unit(-ax - n * (-ax @ n)); e1 = np.cross(e0, n)
    def way(t, r, h):
        a = 0.10 + 4.6 * t
        o = e0 * math.cos(a) + e1 * math.sin(a)
        rad = 850 + 60 * math.sin(2.2 * a)
        lift = (-ax @ n) * 830 * (1 - t) ** 2 + 60 * math.sin(3 * t)
        return o * (rad + r) + n * (lift + h), o
    for q in range(9):
        pts, run = [], []
        for i in range(90):
            t = i / 89
            b = math.tau * q / 9 + 7.5 * t
            R = 44 + 74 * t
            pts.append(way(t, R * math.cos(b), R * math.sin(b))[0])
        pts = list(W.resample(pts, 38))
        pts = pts[:int(len(pts) * (0.72 + 0.28 * ((0.618 * q) % 1)))]
        for p in pts + [None]:
            if p is not None and 640 < np.linalg.norm(p) < 1100 and clear(p, 170):
                run.append(p)
            else:
                if len(run) > 3:
                    w.rod(run, 24, 15, 36, jet)
                run = []
    w.part = "seeds"
    for i in range(46):
        t = (i + 0.5) / 46
        b = 2.39996 * i
        R = (26 + 40 * t) * math.sqrt((0.618 * i) % 1)
        p, o = way(t, R * math.cos(b), R * math.sin(b))
        fwd = W.unit(way(min(1, t + 0.01), 0, 0)[0] - way(t, 0, 0)[0] + 1e-6 * U)
        if 650 < np.linalg.norm(p) < 1080 and clear(p, 200):
            w.plate(p, o, fwd, (28, 20, 56), leaf_)
    w.part = "stalk"                                            # with nothing on the end of it now
    b = P(520, land(520, -240), -240)
    pts = [b, b + U * 250, P(600, 60, -260), P(690, 40, -120), -ax * 1000 + U * 60 - G * 60]
    pts = [p for p in W.resample(pts, 33) if 560 < np.linalg.norm(p) < 1090 and clear(p, 250)]
    if len(pts) > 5:
        T.stem(w, pts, lambda t: 40 - 10 * t, 8, 32, leaf_, thick=12)
    w.part = "others"                                           # trying to think about something else
    for q, (s, g) in enumerate(((-560, 520), (330, 660), (-800, 60), (820, 200), (-700, -430), (-240, -780), (300, -770), (-160, 720), (640, -560))):
        b = P(s, land(s, g), g)
        h = 210 + 60 * (q % 3)
        o = T.round_about(U, 1.9 * q)
        c = b + U * h * 0.72 + o * 90
        if not clear(c, 300) or np.linalg.norm(c) < 560:
            continue
        a2 = W.unit(-U * 0.75 + o * 0.6)
        w.rod([b, b + U * h * 0.7, b + U * h + o * 26, b + U * (h + 10) + o * 60, c - a2 * 84], 15, 14, 56, leaf_)
        pod(w, c, 0.092, a2, T.round_about(a2, q), skin, jet, skin, big=False)
        for m in range(4):                                      # big soft leaves
            e = T.round_about(U, math.tau * m / 4 + q)
            T.leaf(w, b + U * (30 + 26 * m) + e * 16, W.unit(e + 0.45 * U), U, 180, 130, leaf_, fold=0.14, thick=11)
    w.part = "leaf"                                             # this one
    c = P(-330, 700, 480)
    if clear(c, 260):
        T.leaf(w, c, W.unit(S * 0.7 - U * 0.5 + G * 0.3), W.unit(U + 0.4 * G), 170, 110, jet, fold=0.3, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, jet, leaf_, q, n=16, L=185)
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

    order.first(w, "seeds")
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(40, 160, 1110).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "side": {"pos": P(900, 330, 640).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "above": {"pos": P(240, 980, 470).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-360, -360, 1000).tolist(), "target": P(0, 80, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Gyroid", "membrane": "Brambles", "cytoplasm": ("Barb", "layers"), "sky": "Dandelions"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ant", "Charge"), ("Butterfly", "Charge"), ("Beetle", "Mass"), ("Wisp", "Time"), ("Ant", "Space"), ("Beetle", "Time"))]
HIVES = []
