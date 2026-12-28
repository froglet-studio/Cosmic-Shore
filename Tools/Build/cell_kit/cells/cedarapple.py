"""One cedar apple in the rain, a brown gall on a twig that has put out sixty long orange tongues of jelly, with the core inside it.

It was a perfectly dull object until Thursday.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "cedarapple"
SEED = 3329
NAME = "It Came Up in the Rain"
DESCRIPTION = "All winter there is a small brown knob on the cedar tree. It is about the size of a golf ball, it has dents in it, and nobody has ever said anything about it at all. And then one night in April it rains. And in the morning you look out, and it has got hold of about sixty long orange arms from somewhere, and they are wet, and they are waving. It looks like something that has come up from the bottom of the sea to see about a job. The dog will not go past it. And it is only going to do this the once. By Saturday it will have dried up, and it will be a knob, and you will bring somebody out especially, and they will look at the knob, and they will look at you. Fly in between the arms, in by a dent, round the light, and out along a tongue to the very end. It is quite soft. It is on its way to see an apple tree."
ORIGIN = {
    "maker": "a cedar twig, an apple tree half a mile off, and one wet night",
    "today": "a flora grows a little every day, and nobody can catch it at it",
    "needs": "a flora that does nothing for a year, and then everything at once, when its cell is wet",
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
    n = 60
    dirs = W.fibonacci(n)
    sock = lambda d: max(d @ e for e in dirs)
    na, nv = 58, 30
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.03, 0.97, nv + 1)
    def f(a, v):                                                # a lumpy ball, with a dent for every arm
        th = math.pi * v
        d = P(math.sin(th) * math.cos(a), math.cos(th), math.sin(th) * math.sin(a))
        k = sock(d)
        return d * (560 + 26 * math.sin(5 * a) * math.sin(3 * th) - 60 * max(0, (k - 0.955) / 0.045))
    door = lambda d: d @ W.unit(G + 0.12 * U) > 0.885 or d @ W.unit(-G + 0.5 * S) > 0.92 or d @ W.unit(-S - 0.3 * G) > 0.93
    w.part = "great gall"
    def out(i, j):
        p = f(mid(A, i), mid(V, j)); d = W.unit(p)
        return sock(d) > 0.985 or door(d) or not ok(p)
    T.sheet(w, f, A, V, second, thick=12, skip=out)
    w.part = "great rim"
    for i in range(30):
        c = W.unit(G + 0.12 * U); x = W.unit(S - c * (S @ c)); y = np.cross(c, x)
        a = math.tau * i / 30
        o = x * math.cos(a) + y * math.sin(a)
        p = W.unit(c * 0.875 + o * 0.484) * 590
        w.plate(p, W.unit(p), np.cross(c, o), (34, 26, 54), leaf_)
    w.part = "great tongues"                                    # jelly, and they hang
    for i, d in enumerate(dirs):
        if door(d):
            continue
        p = d * 560; v_ = np.array(d, float)
        L = 520 + 130 * math.sin(2.7 * i)
        run = [p]; side = T.round_about(d, 1.9 * i)
        for k in range(int(L / 26)):
            p = p + v_ * 26
            wall = max(0.0, np.linalg.norm(p) - 930) / 170
            v_ = W.unit(v_ - U * 0.062 + side * 0.035 * math.sin(k / 3.5 + i) - W.unit(p) * wall * 0.7)
            run.append(p)
        keep = []
        for p in run:
            if not (np.linalg.norm(p) < 1096 and clear(p, 200)) or p @ U < land(p @ S, p @ G) + 30:
                break
            keep.append(p)
        if len(keep) > 5:
            T.stem(w, W.resample(keep, 34), lambda t: 38 * (1 - t) ** 0.7 + 9, 6, 33, subject, thick=11)
    w.part = "twig"
    x_ = W.unit(S + 0.32 * U - 0.2 * G)
    for z in (-1, 1):
        run = [x_ * z * r + U * 40 * math.sin(r / 170) for r in range(600, 1100, 30)]
        run = [p for p in run if ok(p)]
        T.stem(w, W.resample(run, 34), lambda t: 62 - 14 * t, 9, 33, second, thick=12)
        for k, p in enumerate(run[2::3]):                       # cedar, in flat sprays of scales
            for y in (-1, 1):
                e = W.unit(U * y * 0.9 + x_ * z * 0.6 + G * 0.4 * math.sin(k + y))
                w.part = "sprays"
                for m in range(1, 7):
                    q = p + e * 46 * m
                    if ok(q):
                        w.plate(q, W.unit(np.cross(e, x_)), e, (24 + 34 * math.sin(math.pi * m / 7), 13, 42), leaf_)
                w.part = "twig"
    w.part = "others"                                           # those who have not had the rain yet
    for q in range(12):
        a = q * W.GOLDEN + 0.6
        r = 760 + 170 * ((q * 0.7549) % 1)
        c = P(r * math.cos(a), -330 + 800 * ((q * 0.5698) % 1), r * math.sin(a))
        c = c * min(1, 960 / np.linalg.norm(c))
        if c @ G > 330 or not clear(c, 340):
            continue
        w.part = "others"
        T.turned(w, c - U * 74, U, lambda v: (76 * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.7, 148 * v), 10, 6, second, thick=11)
        w.part = "others twigs"
        e = W.unit(np.cross(U, c) + 0.3 * U)
        for z in (-1, 1):
            run = [c + e * z * t for t in range(96, 330, 40)]
            run = [p for p in run if ok(p)]
            if len(run) > 2:
                w.rod(run, 22, 20, 38, second)
                w.part = "sprays"
                for p in run[1:]:
                    for y in (-1, 1):
                        h = W.unit(U * y + 0.5 * e * z)
                        if ok(p + h * 70):
                            w.plate(p + h * 58, W.unit(c), h, (36, 11, 80), leaf_)
                w.part = "others twigs"
    w.part = "rain"
    for i in range(130):
        a, r = i * W.GOLDEN, 540 + 520 * math.sqrt((i * 0.7549) % 1)
        p = P(r * math.cos(a), -700 + 1500 * ((i * 0.5698) % 1), r * math.sin(a))
        if 700 < np.linalg.norm(p) < 1080 and clear(p, 230):
            w.plate(p, S, W.unit(U + 0.10 * S), (9, 9, 84), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great rim")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-30, 120, 1108).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 240, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-520, 830, 520).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(330, -500, 930).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Stormcloud", "membrane": "Weatherworks", "cytoplasm": ("Lastofafly", "even"), "sky": "Justbehindtheears"}
FLORA = [
    {"species": "Cedar", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Charge"), ("Beetle", "Mass"), ("Nightjar", "Charge"), ("Ant", "Mass"), ("Wisp", "Time"), ("Colugo", "Space"))]
HIVES = []
