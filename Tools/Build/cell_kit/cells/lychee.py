"""One lychee with its coat half off, a rough red shell in little points, peeled back in a curl, and the core for the fruit inside.

It looks a good deal worse than it is.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "lychee"
SEED = 3391
NAME = "Wearing Its Coat Half Off"
DESCRIPTION = "You would not pick it up. It is red, and it is hard, and it is covered in small points, and it looks like the egg of something that would come and find you. And somebody at the table shows you. You put your thumb in, at the top, and you push. And it goes crack, and the coat comes off in one piece, and there is the most beautiful thing you have ever seen in your life, and it is white, and it is wet, and it shines. It was in there all the time with nothing on. It is like finding out that the man who does the bins plays the harp. And you do feel you ought to look away for a moment. The Emperor had them brought six hundred miles, by horse, day and night, for a friend. She laughed when she saw the dust. Fly in where the coat is off, round the light, down inside the shell, and out through the crack. Mind the stone."
ORIGIN = {
    "maker": "a hot hill garden, a small brown bat, and one good thumb",
    "today": "a flora's fruit looks like what it is",
    "needs": "a flora whose fruit dresses to put people off, and undresses in one go",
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
    leaf_, second, subject = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    off = W.unit(G * 0.86 + U * 0.42 - S * 0.12)               # where the thumb went in
    bare = lambda d: d @ off > 0.36 + 0.07 * math.sin(7 * math.atan2(d @ np.cross(off, U), d @ U)) or d @ W.unit(-G + 0.4 * S) > 0.955
    dirs = W.fibonacci(560)
    w.part = "great shell"                                      # every scute with a point on it
    for k, d in enumerate(dirs):
        if bare(d):
            continue
        p = d * 640
        if not ok(p):
            continue
        t_ = T.round_about(d, 0.7)
        w.plate(p, d, t_, (92, 14, 92), subject)
    w.part = "great points"
    for k, d in enumerate(dirs):
        if bare(d) or not ok(d * 700):
            continue
        t_ = T.round_about(d, 0.7)
        w.plate(d * 668, d, t_, (54, 26, 54), second)
        w.plate(d * 702, d, t_, (24, 28, 24), second)
    w.part = "great lining"                                     # pale, and very smart
    A, V = np.linspace(0, math.tau, 45), np.linspace(0.04, 0.96, 23)
    f = lambda a, v: P(math.sin(math.pi * v) * math.cos(a), math.cos(math.pi * v), math.sin(math.pi * v) * math.sin(a)) * 566
    T.sheet(w, f, A, V, leaf_, thick=11, skip=lambda i, j: bare(W.unit(f(mid(A, i), mid(V, j)))) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great peel"                                       # the piece that came away, still on at one side
    S0 = W.unit(S - off * (S @ off)); T0 = np.cross(off, S0)
    us, vs = np.linspace(-1, 1, 10), np.linspace(0, 1, 15)
    def g(u, v, m=0.0):
        b = 1.20 - 0.1 * v
        c = S0 * (math.sin(b) * 640 + 300 * math.sin(2.0 * v)) + off * (math.cos(b) * 640 + 360 * (1 - math.cos(2.0 * v)) + 40 * v)
        n_ = W.unit(S0 * math.sin(2.0 * v + 0.2) * -1 + off * math.cos(2.0 * v) * 1)
        return c + T0 * u * 430 * math.sin(math.pi * (0.30 + 0.60 * v)) ** 0.8 - n_ * m - off * 60 * u * u
    T.sheet(w, g, us, vs, subject, thick=13, skip=lambda i, j: not ok(g(mid(us, i), mid(vs, j))))
    w.part = "great peel points"
    for i in range(9):
        for j in range(14):
            p, q_ = g(mid(us, i), mid(vs, j)), g(mid(us, i), mid(vs, j), 1.0)
            p = p + (p - q_) * -44
            if ok(p) and (i + j) % 2:
                w.plate(p, W.unit(q_ - g(mid(us, i), mid(vs, j))), T0, (40, 34, 40), second)
    w.part = "great stalk"
    k_ = W.unit(-off * 0.35 + U)
    run = [p for p in W.resample([k_ * (700 + 380 * t) + S * 60 * math.sin(2 * t) for t in np.linspace(0, 1, 12)], 40) if ok(p)]
    T.stem(w, run, lambda t: 40 - 8 * t, 8, 40, second, thick=13)
    for q, (s, v_, g_, R_) in enumerate(((-800, 330, -380, 165), (800, 400, -330, 175), (-560, 690, -420, 150), (560, 720, -380, 140), (0, 420, -900, 170), (-900, -60, -300, 150), (920, 0, -260, 155), (-420, 120, -880, 150), (440, 60, -890, 160))):
        c = P(s, v_, g_)                                        # the rest of the bunch, with their coats on
        c = c * min(1, 920 / np.linalg.norm(c))
        w.part = "others"
        T.turned(w, c - U * R_, U, lambda v: (R_ * math.sin(math.pi * (0.06 + 0.88 * v)) ** 0.9, 2 * R_ * v), 11, 7, subject, thick=11)
        w.part = "others points"
        for d in W.fibonacci(40):
            if ok(c + d * (R_ + 30)):
                w.plate(c + d * (R_ + 34), d, T.round_about(d, 1), (26, 20, 26), second)
        w.part = "others stalks"
        run = [c + U * R_ + (P(0, 900, -420) - c - U * R_) * t + U * 60 * math.sin(math.pi * t) for t in np.linspace(0.1, 0.92, 14)]
        run = [p for p in W.resample(run, 40) if ok(p) and np.linalg.norm(p) > 760]
        if len(run) > 2:
            w.rod(run, 20, 20, 38, second)
    w.part = "great leaves"
    for q in range(9):
        a = -math.pi / 2 + (q - 4) * 0.42
        c = P(780 * math.cos(a), 640 - 30 * (q % 3), 780 * math.sin(a))
        c = c * min(1, 1000 / np.linalg.norm(c))
        o = W.unit(c - P(0, c @ U, 0))
        for z in (-1, 0, 1):
            h = W.unit(o * 0.5 - U * 0.75 + np.cross(U, o) * 0.8 * z)
            if ok(c + h * 60) and ok(c + h * 290) and clear(c + h * 200, 300):
                T.leaf(w, c + h * 40, h, W.unit(o + U * 0.5), 290, 84, leaf_, fold=0.25, thick=11)
    w.part = "coats"                                            # somebody has been here some time
    for i in range(46):
        a, r = i * W.GOLDEN, 260 + 720 * ((i * 0.7549) % 1)
        s, g_ = r * math.cos(a), r * math.sin(a)
        c = P(s, land(s, g_) + 70, g_)
        if ok(c) and clear(c, 250):
            o = T.round_about(U, 2.3 * i)
            for z in (-1, 0, 1):
                w.plate(c + o * 54 * z + U * 18 * abs(z), W.unit(U - o * 0.6 * z), o, (70, 12, 46), subject if z else second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great peel", "great points")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-60, 120, 1102).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-880, 200, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 880, 470).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-380, -430, 950).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Fruitbowl", "membrane": "Vineyard", "cytoplasm": ("Strawberries", "layers"), "sky": "Onetoplease"}
FLORA = [
    {"species": "Orchid", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "NestFern", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Time"), ("Silkmoth", "Space"), ("Gecko", "Mass"), ("Butterfly", "Charge"), ("Wisp", "Space"), ("Raccoon", "Charge"))]
HIVES = []
