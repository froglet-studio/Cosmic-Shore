"""One sea holly on a beach, a thimble of tight florets round the core and a great spiked metal ruff under it.

Everybody else came in a towel.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "seaholly"
SEED = 2851
NAME = "Nobody Else Dressed Up"
DESCRIPTION = "The invitation said beach party. It read that twice. Then it put on the ruff. It is a very good ruff, it is stiff and silver-blue and it goes out a yard on every side and it has a spike at every corner, and it took all of June. Nobody can sit next to it. There is a ball going about, and a bucket, and somebody has buried somebody else up to the neck, and in the middle of it all stands a duchess up to the ankles in sand, having, although you would have to know it very well to tell, the time of its life. Fly in between two points of the ruff, up over the edge, in through the gaps in the thimble, round the core, and mind your sleeves."
ORIGIN = {
    "maker": "a dune, a salt wind, and good manners",
    "today": "a danger prism is a single long stinger",
    "needs": "a flora whose collar is all danger at the edge and safe to fly along the middle of every point",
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


def bract(w, c, o, up, L, wide, blade, rib, thick=12, n=16, ok=lambda p: True):
    """A stiff leaf with a tooth at every step of its edge, held out along `o` and dished up, and a pale rib."""
    s = np.cross(o, up)
    part = w.part
    def f(v, t):
        tooth = 1.0 if int(round(t * n)) % 2 else 0.40
        wd = wide * (math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.8) * (tooth if abs(v) > 0.9 else 1.0)
        return c + o * (L * t + (0.05 * L if abs(v) > 0.9 and tooth == 1.0 else 0)) + s * wd * v + up * (0.16 * L * t * t + 0.16 * wd * v * v)
    us, vs = (-1, -0.5, -0.07, 0.07, 0.5, 1), np.linspace(0, 1, n + 1)
    mid = lambda i, j: f((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)
    w.part = part + " blades"
    T.sheet(w, f, us, vs, lambda i, j: rib if i == 2 else blade, thick=thick, skip=lambda i, j: not ok(mid(i, j)))
    w.part = part + " spikes"                                   # one on every tooth, and the long one at the end
    for j in range(1, n + 1, 2):
        for v in (-1, 1):
            p = f(v, j / n)
            d = W.unit(s * v + o * 0.9 + up * 0.25)
            q = p + d * L * 0.10
            if ok(p) and ok(q):
                w.rod([p + d * 8, q], thick, thick * 0.8, L * 0.10, rib)
    e = f(0, 1.0)
    if ok(e) and ok(e + o * L * 0.12 + up * L * 0.06):
        w.rod([e + o * 6, e + (o * 0.12 + up * 0.06) * L], thick * 1.3, thick, L * 0.12, rib)
    w.part = part


def build(w):
    leaf_, pale, blue = W.TEAMS
    up = W.unit(U * 0.97 + G * 0.20 + S * 0.10)
    x = W.unit(G - up * (G @ up)); y = np.cross(x, up)
    big = lambda p: 446 < np.linalg.norm(p) < 1108 and clear(p, 190)
    w.part = "great"
    for q in range(9):                                          # the ruff
        a = math.tau * (q + 0.5) / 9
        o = W.unit(x * math.cos(a) + y * math.sin(a))
        bract(w, -up * 270 + o * 400, W.unit(o * 0.80 + 0.60 * up), W.unit(up * 0.80 - o * 0.60), 660, 225, blue, pale, n=12, ok=big)
    for q in range(8):                                          # and a short one under it, in the gaps
        a = math.tau * q / 8
        o = W.unit(x * math.cos(a) + y * math.sin(a))
        bract(w, -up * 470 + o * 300, W.unit(o - 0.30 * up), up, 520, 130, blue, pale, n=8, ok=big)
    w.part = "thimble"                                          # florets in two sets of spirals, each a little cup with a bristle
    prof = lambda v: (600 * math.sin(math.pi * (0.17 + 0.80 * v)) ** 0.75, -330 + 1130 * v)
    door = lambda i, j, n: abs((math.tau * (i + 0.5) / n + math.pi) % math.tau - math.pi) < 0.52 and 1 < j < 9
    x0, y0 = W.tangent_pair(up)
    k0 = math.atan2(x @ y0, x @ x0)
    T.turned(w, U * 0, up, prof, 34, 17, pale, k=k0, thick=13, skip=lambda i, j: (i + j) % 2 or door(i, j, 34) or not big(up * prof((j + 0.5) / 17)[1] + (x * math.cos(math.tau * (i + 0.5) / 34) + y * math.sin(math.tau * (i + 0.5) / 34)) * prof((j + 0.5) / 17)[0]))
    w.part = "bristles"                                         # one to every gap, long at the top
    for j in range(17):
        r, h = prof((j + 0.5) / 17)
        for i in range(34):
            if not (i + j) % 2 or door(i, j, 34) or j < 8 or (j > 13 and i % 4 > 1):
                continue
            a = math.tau * (i + 0.5) / 34
            o = x0 * math.cos(a + k0) + y0 * math.sin(a + k0)
            n_ = W.unit(o * r / 360000 + up * (h - 160) / 360000)
            c = o * r + up * h
            if big(c) and big(c + n_ * 100):
                w.rod([c + n_ * 14, c + n_ * (50 + 4 * j)], 12, 11, 60, blue)
    w.part = "stalk"
    line = list(W.resample([-up * 560, -up * 720, P(-20, land(-20, -60), -60)], 32))
    T.stem(w, [p for p in line if np.linalg.norm(p) < 1000], lambda t: 46 + 10 * t, 8, 31, leaf_, thick=13)
    w.part = "small ones"
    for q, (s, g, h) in enumerate(((-640, -330, 330), (650, -350, 360), (-820, 40, 250), (840, 60, 250), (-300, -760, 380), (330, -760, 340), (-560, 480, 170), (600, 450, 170))):
        b = P(s, land(s, g), g)
        c = b + U * h
        if not clear(c, 300) or np.linalg.norm(c) < 560:
            continue
        w.rod([b, b + U * h * 0.5, c - U * 40], 18, 17, h * 0.42, leaf_)
        for m in range(7):
            o = T.round_about(U, math.tau * m / 7 + q)
            bract(w, c - U * 34 + o * 20, o, U, 120, 32, blue, pale, thick=11, n=6)
        T.turned(w, c - U * 24, U, lambda v: (40 * math.cos(math.pi / 2 * v) ** 0.6 + 3, 92 * v), 9, 5, pale, thick=11)
    w.part = "ball"                                             # there is a ball going about
    c = P(-420, 330, 760)
    if clear(c, 300):
        T.turned(w, c - U * 74, W.unit(U + 0.5 * S), lambda v: (80 * math.sin(math.pi * (0.04 + 0.92 * v)), 80 - 80 * math.cos(math.pi * (0.04 + 0.92 * v))), 12, 7, lambda i, j: blue if (i // 2) % 2 else pale, thick=11)
    w.part = "bucket"
    for s, g, z in ((470, 640, 0), (560, 560, 1)):              # and one turned out, for a castle
        b = P(s, land(s, g) + 14, g)
        if clear(b + U * 60, 270):
            T.turned(w, b, U, (lambda v: (44 + 22 * v, 96 * v)) if z == 0 else (lambda v: (66 - 20 * v, 92 * v)), 12, 4, blue if z == 0 else leaf_, thick=11)
    w.part = "towels"
    for s, g, k in ((-330, 700, 0.3), (180, 760, -0.2), (-700, 330, 0.8), (760, 280, -0.7)):
        c = P(s, land(s, g) + 26, g)
        ax = G * math.cos(k) + S * math.sin(k); sd = np.cross(U, ax)
        if clear(c, 270) and np.linalg.norm(c) > 560:
            T.sheet(w, lambda u, v: c + sd * 66 * u + ax * 140 * v + U * 7 * math.sin(5 * v + u), np.linspace(-1, 1, 5), np.linspace(-1, 1, 10), lambda i, j: blue if j % 3 == 0 else pale, thick=10)
    w.part = "marram"                                           # the long grass on the dune
    for q in range(120):
        a = 2.39996 * q
        r = 420 + 560 * ((0.618 * q) % 1) ** 0.6
        s, g = r * math.cos(a), r * math.sin(a)
        b = P(s, land(s, g) + 6, g)
        if g > 330 or not clear(b + U * 120, 280) or np.linalg.norm(b) < 520:
            continue
        for m in range(4):
            o = T.round_about(U, 1.7 * m + q)
            h = 150 + 170 * ((0.37 * (q + 3 * m)) % 1)
            pts = [b + o * 10, b + o * 26 + U * h * 0.5, b + o * (60 + 0.2 * h) + U * h * 0.86, b + o * (110 + 0.4 * h) + U * h * 0.92]
            if np.linalg.norm(pts[-1]) < 1110:
                w.rod(pts, 13, 10, h * 0.33, leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(80, 120, 1110).tolist(), "target": P(0, 40, 0).tolist(), "fov": 122},
    "side": {"pos": P(-1040, 260, 440).tolist(), "target": P(0, 30, 0).tolist(), "fov": 120},
    "above": {"pos": P(330, 990, 420).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-430, -330, 990).tolist(), "target": P(0, 90, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Cactus", "membrane": "Nextplease", "cytoplasm": ("Desertisland", "layers"), "sky": "Inthecurl"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Beetle", "Time"), ("Wisp", "Mass"), ("Ant", "Space"), ("Butterfly", "Mass"), ("Beetle", "Space"))]
HIVES = []
