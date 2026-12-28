"""A clematis gone to seed, a whorl of long feathers all combed the same way round the core.

In the summer it was a flower and people stopped to look. Now it is this, and it is much more comfortable.
"""
import math

import numpy as np

import land as order
import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "clematis"
SEED = 2459
NAME = "Overdue for a Haircut"
DESCRIPTION = "In June it was the best thing on the wall, and it was photographed. Then its petals fell off, and everybody went to look at something else, and it thought, well, that is that then, and let its hair grow. It has not been near a comb since August. It goes all the way round and starts again. The wind keeps offering to do something about it, and one of these days it is going to say yes. Fly down the middle of the whorl, round the core with the feathers, not against them, and let them throw you out."
ORIGIN = {
    "maker": "an old wall, and a gardener who has gone indoors",
    "today": "when a flower in a cell is over it falls",
    "needs": "a flora that grows a feather on every seed, and lets go of them all when a pilot goes by fast enough",
}
U = W.unit(np.array([0.04, 0.99, 0.03]))
G = W.unit(np.array([0.7, -0.05, 0.71]) - U * (np.array([0.7, -0.05, 0.71]) @ U))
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


AXIS = W.unit(G * 0.80 + U * 0.55 + S * 0.15)


def whorl(w, c, k, ax, plume, hair, seed, n=52, hairs=12, wide=15, turn=1.75):
    """Feathers from every side of a middle, all swept the same way round ax."""
    x = W.unit(np.cross(ax, U + 0.01 * S))
    y = np.cross(ax, x)
    ok = lambda p: 424 < np.linalg.norm(p) < 1118
    part = w.part
    for i in range(n):
        z = 0.80 - 1.72 * (i + 0.5) / n
        a = W.GOLDEN * i
        long_ = 1 + 0.10 * math.sin(2.3 * i)
        def f(t):
            b = a + turn * t ** 0.85
            lat = math.asin(z) * (1 - 0.30 * t) + 0.16 * math.sin(1.7 * i) * t
            r = 445 + 560 * t ** 0.9 * long_
            return c + ((x * math.cos(b) + y * math.sin(b)) * math.cos(lat) + ax * math.sin(lat)) * r * k
        pts = [p for p in W.resample([f(t) for t in np.linspace(0, 1, 30)], 42 if k > 0.5 else 32) if ok(p)]
        if len(pts) < 4:
            continue
        w.part = part + " plumes"
        w.rod(pts, wide, wide - 2, 41 if k > 0.5 else 31, plume, taper=lambda t: 1 - 0.35 * t)
        w.part = part + " seeds"
        d = W.unit(pts[0] - c)
        if ok(pts[0] + d * 4):
            w.plate(pts[0] + d * 26 * k + np.cross(d, ax) * 26 * k, d, W.unit(np.cross(d, ax) + 0.01 * S), (44 * max(k, 0.4), 20, 70 * max(k, 0.4)), seed)
        w.part = part + " down"
        for h in range(hairs):                                  # both sides, longest in the middle
            m = int((0.16 + 0.80 * h / max(1, hairs - 1)) * (len(pts) - 1))
            m = min(max(m, 1), len(pts) - 2)
            p, v = pts[m], W.unit(pts[m + 1] - pts[m - 1])
            o = W.unit(np.cross(v, p - c))
            L = (92 if k > 0.5 else 30) * (0.55 + 0.45 * math.sin(math.pi * h / max(1, hairs - 1)))
            for e in (-1, 1):
                q = p + (o * e * 0.8 + v * 0.6) * (wide * 0.5 + 12)
                s = p + W.unit(o * e * 0.72 + v * 0.7) * (L + 16)
                if ok(s) and clear(p, 170):
                    w.rod([q, s], 11, 10, L, hair)
    w.part = part


def bloom(w, c, d, r, petal, eye, vein, turn=0.0):
    """Four broad pointed petals and a brush, about c and looking along d."""
    x = T.round_about(d, turn)
    y = np.cross(d, x)
    for q in range(4):
        a = math.tau * q / 4
        o = x * math.cos(a) + y * math.sin(a)
        T.leaf(w, c + o * 20, W.unit(o + 0.12 * d), d, r, r * 0.40, petal, fold=0.12, thick=11)
    for q in range(9):
        a = math.tau * q / 9
        o = x * math.cos(a) + y * math.sin(a)
        w.rod([c + d * 20 + o * 12, c + d * 64 + o * 34], 12, 11, 40, eye)


def build(w):
    leaf_, down, plume = W.TEAMS
    w.part = "head"
    whorl(w, U * 0, 1.0, AXIS, plume, down, leaf_)
    w.part = "stalk"
    line = [p for p in W.resample([-AXIS * 445, -AXIS * 640, P(-120, -640, -640), P(-140, land(-140, -700), -700)], 38) if 440 < np.linalg.norm(p) < 1112]
    T.stem(w, line, lambda t: 34, 7, 38, leaf_, thick=12)
    w.part = "vine"                                             # over everything, and round it twice
    for q in range(4):
        a0 = 1.5708 * q + 0.5
        pts = []
        for t in np.linspace(0, 1, 60):
            a = a0 + 2.1 * t
            u = -700 + 1500 * t
            r = 760 + 60 * math.sin(9 * t + q)
            p = P(r * math.cos(a), u, -abs(r * math.sin(a)) * 0.9 - 180 * math.sin(math.pi * t))
            n = np.linalg.norm(p)
            pts.append(p * min(1, 1050 / n) * max(1, 860 / min(n, 1050) if n < 860 else 1))
        pts = [p for p in W.resample(pts, 38) if clear(p, 260)]
        if len(pts) < 5:
            continue
        T.stem(w, pts, lambda t: 21, 5, 38, leaf_, thick=11)
        for i in range(4, len(pts) - 3, 6):
            v = W.unit(pts[i + 1] - pts[i - 1])
            inn = -W.unit(pts[i])
            for e in (-1, 1):
                o = W.unit(np.cross(v, inn) * e + 0.35 * inn)
                b = pts[i] + o * 34
                if clear(b, 300):
                    w.rod([pts[i] + o * 28, pts[i] + o * 76], 13, 12, 42, leaf_)
                    T.leaf(w, pts[i] + o * 82, W.unit(o + 0.3 * v), inn, 130, 68, leaf_, fold=0.15, thick=11)
        for i, k in ((11, 0), (23, 1), (35, 0)):
            if i < len(pts) - 2:
                inn = -W.unit(pts[i])
                c = pts[i] + inn * 110
                if np.linalg.norm(c) > 700 and clear(c, 330):
                    w.rod([pts[i] + inn * 26, c - inn * 14], 14, 13, 40, leaf_)
                    if (q + k) % 2:
                        bloom(w, c, W.unit(inn + 0.5 * G), 150, down, plume, leaf_, turn=i)
                    else:
                        whorl(w, c, 0.135, W.unit(inn + 0.5 * G), plume, down, leaf_, n=20, hairs=3, wide=12)
    w.part = "floor"                                            # a few that have already said yes
    for q in range(11):
        a = 2.39996 * q + 0.3
        s, g = 520 * math.cos(a) * (0.6 + 0.05 * q), 420 + 330 * abs(math.sin(a))
        if math.hypot(s, g) > 720:
            continue
        d = W.unit(P(math.cos(3 * q), 0, math.sin(3 * q)))
        o = np.cross(U, d)
        b = P(s, land(s, g) + 34, g)
        pts = [b + d * 130 * t + o * 70 * t * t + U * 26 * math.sin(math.pi * t) for t in np.linspace(0, 1, 6)]
        w.rod(pts, 13, 11, 28, plume)
        w.plate(b - d * 24, U, d, (30, 16, 44), leaf_)
        for i in range(1, 6):
            for e in (-1, 1):
                w.rod([pts[i] + o * e * 13, pts[i] + W.unit(o * e + 0.7 * d) * 46], 10, 10, 30, down)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 940 or foot @ G > 200):
            tree(w, foot, 980, 48, down, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not (math.hypot(p @ S, p @ G) < 940 or p @ G > 200):
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    order.first(w, "vine seeds")
    room.open_starts(w)
SHOTS = {
    "whole": {"pos": P(110, 380, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 122},
    "above": {"pos": P(-330, 1000, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "side": {"pos": P(1110, 60, 280).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "below": {"pos": P(-480, -420, 940).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Satonawall", "membrane": "Idontknowhowitstaysup", "cytoplasm": ("Pappus", "layers"), "sky": "Atouchoffthetop"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Hornet", "Charge"), ("Gecko", "Time"))]
HIVES = []
