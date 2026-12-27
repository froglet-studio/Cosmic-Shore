"""One yucca flower, a white bell hanging mouth down round the core, and the moth that is the only person who knows how to look after it, with a ball of pollen under its chin.

Neither of them can do it alone.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "yuccamoth"
SEED = 3491
NAME = "They Have an Understanding"
DESCRIPTION = "There is a plant in the desert and there is a moth. And the plant cannot have any children without the moth, and the moth cannot have any children without the plant. That is it. Nobody else will do. If there is no moth there is no plant, and if there is no plant there is no moth, and it has been like that for forty million years. And nobody signed anything. And the moth comes at night, and it makes a ball of pollen, and it tucks it under its chin, and flies to another flower, and it pushes it down the hole. On purpose. It is not an accident, like a bee. It knows exactly what it is doing. And then it lays one egg. Not two. It could lay ten, and nobody would see. But it does not, because that would be the end of the arrangement. I know people who have been married forty years who could learn from that moth. Fly up into the bell, round the light, and out between two petals. Leave everything as you found it."
ORIGIN = {
    "maker": "a dry night, forty million years, and nobody else to ask",
    "today": "a flora is visited by whoever comes",
    "needs": "a flora and a fauna that will each only ever have the other",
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
    n = 6
    N = W.unit(U * 0.74 - G * 0.67)                              # it hangs, but it has turned to see who it is
    E = S; F = np.cross(E, N)
    for q in range(n):
        a = math.pi / 2 + math.tau * (q + 0.5) / n
        o = E * math.cos(a) + F * math.sin(a); sd = np.cross(N, o)
        inner = q % 2
        us, vs = np.linspace(-1, 1, 9), np.linspace(0, 1, 27)
        def f(u, v, m=0.0):                                     # hangs down, swells, and turns out at the lip
            r = 110 + 560 * math.sin(math.pi / 2 * min(1, 1.9 * v)) ** 0.9 - 60 * v + 330 * max(0, v - 0.74) ** 1.5 * 4 - 40 * inner + m
            wd = 262 * math.sin(math.pi * (0.06 + 0.86 * v ** 0.9)) ** 0.7
            return o * (r - 0.18 * wd * u * u) + sd * u * wd * 1.12 + N * (790 - 1330 * v)
        w.part = "great petals"
        T.sheet(w, f, us, vs, lambda i, j: subject, thick=7, skip=lambda i, j: not ok(f(mid(us, i), mid(vs, j))))
        w.part = "great ribs"
        run = [p for p in W.resample([f(0, v, 46) for v in np.linspace(0.06, 0.97, 50)], 38) if ok(p)]
        w.rod(run, 26, 20, 36, second, normal=o)
        w.part = "great stamens"                                # fat, and turned out of the way
        run = [o * (478 + 40 * math.sin(3 * t)) + sd * 90 + N * (330 - 620 * t) for t in np.linspace(0, 1, 14)]
        run = [p for p in W.resample(run, 38) if ok(p)]
        if len(run) > 3:
            T.stem(w, run, lambda t: 17 + 9 * t, 6, 38, leaf_, thick=9)
    w.part = "great stalk"
    run = [p for p in W.resample([N * (800 + 190 * t) + U * 260 * t * t for t in np.linspace(0, 1, 12)], 38) if ok(p)]
    T.stem(w, run, lambda t: 64 - 18 * t, 9, 38, second, thick=13)
    # the moth, who is quite small, really
    m0 = P(-590, -330, 640); d = W.unit(P(0.62, 0.70, -0.25)); bk = W.unit(P(-0.25, 0.55, 0.8)); bk = W.unit(bk - d * (bk @ d)); sw = np.cross(d, bk)
    w.part = "great moth"
    run = [m0 + d * (-190 + 330 * t) for t in np.linspace(0, 1, 12)]
    T.stem(w, run, lambda t: 58 * math.sin(math.pi * (0.10 + 0.78 * t)) ** 0.6, 9, 30, lambda k, i: leaf_ if k % 3 == 0 else second, thick=11)
    w.part = "great moth head"
    hd = m0 + d * 196
    T.turned(w, hd - d * 46, d, lambda v: (52 * math.sin(math.pi * (0.10 + 0.80 * v)) ** 0.7, 96 * v), 9, 4, leaf_, thick=11)
    w.part = "great ball"                                       # under the chin
    b = hd + d * 26 - bk * 96
    for e in W.fibonacci(18):
        if ok(b + e * 44):
            w.plate(b + e * 44, e, T.round_about(e, 1), (28, 15, 28), second)
    for z in (-1, 1):
        w.part = "great wings"
        us, vs = np.linspace(0, 1, 9), np.linspace(0, 1, 9)
        for fore in (1, 0):
            def g(u, v):
                sp = sw * z * (56 + 285 * u) + d * ((115 * u if fore else -80 - 50 * u) - (70 + (130 if fore else 170) * math.sin(math.pi * (0.25 + 0.55 * u))) * v) + bk * (60 + 170 * u + (0 if fore else -16))
                return m0 + d * (60 if fore else -20) + sp
            T.sheet(w, g, us, vs, lambda i, j: leaf_ if (i == 7 or j == 7) else second, thick=11, skip=lambda i, j: not ok(g(mid(us, i), mid(vs, j))) or not clear(g(mid(us, i), mid(vs, j)), 260))
        w.part = "great feelers"
        run = [hd + d * 40 + (d * 0.8 + sw * z * 0.7) * 190 * t + bk * 60 * math.sin(2 * t) for t in np.linspace(0.1, 1, 8)]
        run = [p for p in run if ok(p)]
        if len(run) > 2:
            w.rod(W.resample(run, 34), 13, 13, 32, second)
    for q in range(17):                                         # the rest of the bells
        a = -math.pi / 2 + (q % 9 - 4) * 0.42 + 0.2 * (q // 9)
        c = P(880 * math.cos(a), 620 - 520 * (q // 9) + 60 * math.sin(3 * q), 880 * math.sin(a))
        c = c * min(1, 960 / np.linalg.norm(c))
        if not clear(c, 420):
            continue
        k = 0.17
        w.part = "others"
        T.turned(w, c - U * 700 * k, U, lambda v: ((640 - 420 * v ** 3 + 180 * max(0, 0.25 - v) * 3) * k, 1330 * k * v), 12, 6, lambda i, j: second if j > 3 else subject, thick=7, skip=lambda i, j: i % 4 == 0 and j < 4)
    w.part = "great swords"                                     # and nobody else is to come near
    for i in range(64):
        a = i * W.GOLDEN; o = P(math.cos(a), 0, math.sin(a)); el = 0.20 + 0.62 * ((i * 0.7549) % 1)
        b0 = P(0, -905, 0) + o * 210
        h = W.unit(o * math.cos(el) + U * math.sin(el) * 0.75)
        L = 560 - 210 * el
        run = [b0 + h * L * t - U * 60 * t * t for t in np.linspace(0.05, 1, 9)]
        if min(clear(p, 380) for p in run):
            for x, y in zip(run, run[1:]):
                p = (x + y) / 2; t = np.linalg.norm(p - b0) / L
                if ok(p):
                    w.plate(p, W.unit(np.cross(np.cross(h, U), h)), W.unit(y - x), (58 * (1 - t) ** 0.6 + 10, 13, np.linalg.norm(y - x) * 0.9), leaf_)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great ball", "great moth head", "great moth", "great ribs", "great feelers")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(300, -560, 900).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, -160, 680).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 860, 540).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(60, -60, 1104).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Flowerpot", "membrane": "Butterflies", "cytoplasm": ("Meadow", "streams"), "sky": "Owlposts"}
FLORA = [
    {"species": "Hoodia", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Charge", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Silkmoth", "Mass"), ("Jerboa", "Space"), ("Nightjar", "Charge"), ("Wisp", "Mass"), ("Beetle", "Time"))]
HIVES = []
