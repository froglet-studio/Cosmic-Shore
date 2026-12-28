"""One white egret orchid, a fringed flower that is a heron coming down with its wings out, and the core under its breast.

It has been arriving since July.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "egretorchid"
SEED = 3221
NAME = "Arriving Since July"
DESCRIPTION = "There is a bog in Japan, and over the bog, about nine inches up, there is a white heron coming in to land. It has its wings right out and every feather spread, and its tail down, and its legs trailing, and it is doing it perfectly. You stand and you wait for it to come down. And after a bit you notice there is another one behind it. And there are forty or so behind that, all coming in, all with their wings out, and nobody has landed. It is a flower. It has been arriving since July. It has got nowhere to be. The real ones do come, in the evening, and stand about on one leg at the edge, and look at it, and you can see them trying to remember how they used to do it. Fly in under one wing, round the light, through the feathers, and away over the head. You may land if you like. Somebody ought to."
ORIGIN = {
    "maker": "a wet meadow, a hot July, and a great many herons to copy",
    "today": "a flora opens its petals and then they stay as they are",
    "needs": "a flora that beats its petals once in a gust, and settles, and never leaves its stem",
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


def build(w):
    leaf_, fringe, white = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    for m in (-1, 1):                                           # a wing is one fan, torn into feathers from halfway out
        c = P(m * 60, -40, 0)
        n = 46
        A, R = np.linspace(math.radians(68), math.radians(-52), n + 1), np.linspace(0, 1, 17)
        def reach(a):
            d = math.degrees(a)
            return 930 + 120 * math.exp(-((d - 24) / 26) ** 2) - 150 * max(0, (-d - 10) / 42) - 90 * max(0, (d - 50) / 18)
        def f(a, v, m=m, c=c):
            r = 470 + (reach(a) - 470) * v
            return c + P(m * r * math.cos(a), r * math.sin(a), 40 + 250 * math.sin(1.7 * v) * math.cos(a) - 130 * v * v + 50 * math.sin(6 * a))
        def torn(i, j):
            q, k = i % 6, j / 16
            if k < 0.42:
                return False
            if q == 5:
                return True
            return k > 0.68 + 0.05 * (i // 6 % 3) and q == 2 or k > 0.86 and q in (0, 4)
        w.part = "great wings"
        T.sheet(w, f, A, R, lambda i, j: fringe if j / 16 > 0.60 else white, thick=13,
                skip=lambda i, j, f=f: torn(i, j) or not ok(f(mid(A, i), mid(R, j))))
        w.part = "great quills"                                 # standing proud, one to a feather
        for q in range(7):
            a = float(A[min(n, 6 * q + 2)]) if q else float(A[2])
            run = [f(a, v) + G * 40 for v in np.linspace(0.02, 0.64, 12)]
            run = [p for p in W.resample(run, 40) if ok(p)]
            if len(run) > 2:
                w.rod(run, 20, 16, 38, leaf_, normal=G)
    w.part = "great tail"                                       # the middle lobe, straight down
    us, vs = np.linspace(-1, 1, 8), np.linspace(0, 1, 13)
    f = lambda u, v: P(u * (70 + 120 * v), -480 - 470 * v, 70 + 130 * math.sin(2.2 * v))
    T.sheet(w, f, us, vs, lambda i, j: fringe if j > 8 else white, thick=13, skip=lambda i, j: (j > 5 and i % 2 == 1) or not ok(f(mid(us, i), mid(vs, j))))
    w.part = "great neck"                                       # an S, drawn back, as they do
    neck = [P(0, 420, 190), P(0, 530, 60), P(0, 660, 20), P(0, 770, 90), P(0, 800, 190)]
    T.stem(w, [p for p in W.resample(neck, 30)], lambda t: 88 - 40 * t, 11, 29, white, thick=13)
    w.part = "great head"
    T.turned(w, P(0, 790, 150), W.unit(G + 0.08 * U), lambda v: (84 * math.sin(math.pi * (0.10 + 0.86 * v)) ** 0.6, 210 * v), 11, 7, white, thick=12)
    w.part = "great beak"
    T.stem(w, W.resample([P(0, 800, 372), P(0, 770, 470), P(0, 720, 590)], 30), lambda t: 30 - 22 * t, 6, 29, fringe, thick=12)
    w.part = "great eyes"
    for m in (-1, 1):
        w.plate(P(m * 92, 830, 270), W.unit(S * m + 0.5 * G), U, (40, 14, 40), fringe)
    w.part = "great crest"                                      # two small petals, blown back
    for m in (-1, 0, 1):
        T.leaf(w, P(m * 40, 860, 110), W.unit(U * 0.35 - G + S * m * 0.55), U, 330, 60, leaf_, fold=0.2, thick=11)
    w.part = "great legs"                                       # which is where the nectar is
    for m in (-1, 1):
        run = [P(m * 60, -470, -60), P(m * 90, -640, -250), P(m * 70, -740, -470), P(m * 120, -700, -700)]
        T.stem(w, [p for p in W.resample(run, 31) if ok(p)], lambda t: 30 - 8 * t, 7, 30, leaf_, thick=13)
        for q in range(3):
            T.leaf(w, P(m * 120, -700, -700), W.unit(-G + S * (q - 1) * 0.7 - U * 0.2), U, 130, 22, leaf_, fold=0.1, thick=11)
    first(w, "great beak", "great eyes", "great head", "great neck")
    # everybody else, coming in behind
    for q, (s, u, g, k) in enumerate(((-560, 560, -640, 0.30), (520, 640, -580, 0.27), (-900, -80, -420, 0.27), (900, 20, -440, 0.30), (30, 480, -880, 0.32), (-380, 40, -930, 0.26), (430, 60, -920, 0.28), (0, 930, -330, 0.2), (-700, -430, -520, 0.24), (720, -430, -500, 0.23), (-330, 850, -420, 0.2), (930, -330, 90, 0.17), (-930, -330, 90, 0.17), (-250, 640, -760, 0.24), (300, 300, -950, 0.22), (-700, 200, -720, 0.22), (740, 330, -650, 0.2), (0, -200, -960, 0.24), (-250, -330, -900, 0.18), (280, -350, -880, 0.18))):
        c = P(s, u, g)
        if not clear(c, 340) or np.linalg.norm(c) > 1010:
            continue
        w.part = "flock"
        for m in (-1, 1):
            for j in range(5):
                a = math.radians(56 - 25 * j)
                d = W.unit(S * m * math.cos(a) + U * math.sin(a) + G * 0.15)
                L = 760 * k * (1.0 if j in (1, 2) else 0.82)
                w.plate(c + d * L * 0.42, G, d, (190 * k, 12, L * 0.62), white)
                w.plate(c + d * L * 0.92, G, d, (100 * k, 11, L * 0.32), fringe)
        w.plate(c - U * 330 * k, G, U, (170 * k, 12, 520 * k), white)
        w.plate(c + U * 330 * k + G * 40 * k, G, U, (110 * k, 40 * k, 330 * k), white)
        w.part = "stems"
        foot = P(s * 1.0, land(s, g), g)
        run = [c - U * 610 * k, (c - U * 610 * k + foot) / 2 + S * 40 * math.sin(q), foot]
        run = [p for p in W.resample(run, 56) if 560 < np.linalg.norm(p) < 1105 and clear(p, 230)]
        if len(run) > 2:
            w.rod(run, 17, 15, 54, leaf_)
            for z in (0.35, 0.7):
                T.leaf(w, run[int(z * (len(run) - 1))], W.unit(U + 0.6 * S * (1 if z < 0.5 else -1)), G, 170, 24, leaf_, fold=0.15, thick=11)
    w.part = "reeds"
    for i in range(70):
        a, r = i * W.GOLDEN, 600 + 400 * ((i * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        foot = P(s, land(s, g) + 30, g)
        h = 260 + 190 * abs(math.sin(2.3 * i))
        lean = T.round_about(U, a) * 0.12 + U
        run = [p for p in W.resample([foot, foot + lean * h], 52) if np.linalg.norm(p) < 1105 and clear(p, 400)]
        if len(run) > 3:
            w.rod(run, 14, 13, 50, leaf_)
            w.rod([run[-1], run[-1] + W.unit(lean) * 110], 34, 34, 100, fringe)
    w.part = "bog"                                              # and the water, going away from under them in rings
    for q in range(3):
        for i in range(22 + 8 * q):
            a = math.tau * i / (22 + 8 * q)
            r = 330 + 200 * q
            p = P(r * math.cos(a), land(r * math.cos(a), r * math.sin(a)) + 56, r * math.sin(a))
            if np.linalg.norm(p) < 1110 and clear(p, 200) and (i + q) % 5:
                w.plate(p, U, P(-math.sin(a), 0, math.cos(a)), (26, 12, 60), fringe)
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
    "whole": {"pos": P(-400, 470, 930).tolist(), "target": P(40, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(60, -60, 1114).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(560, 760, 590).tolist(), "target": P(0, 40, 0).tolist(), "fov": 120},
    "low": {"pos": P(-360, -560, 900).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Twostepsback", "membrane": "Iusuallycutitup", "cytoplasm": ("Saltlake", "streams"), "sky": "Rushes"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.5},
    {"species": "CottonGrass", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("FlyingFrog", "Time"), ("Wisp", "Charge"), ("Beetle", "Space"), ("OrchidMantis", "Mass"), ("Wisp", "Space"), ("MoonMoth", "Time"))]
HIVES = []
