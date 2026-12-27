"""One truffle the size of a cottage, cut open under an oak, all marbled inside, with the core in it, and the pig that found it looking over the top.

There is some discussion about whose it is.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "trufflepig"
SEED = 3469
NAME = "The Pig Found It"
DESCRIPTION = "It is a lump. It lives under an oak tree, in the dark, and it looks like something you would have a word with the builder about. It costs three thousand pounds. And you cannot see it, and you cannot grow it, and nobody can find it. Except a pig. A pig can find it. A pig comes along on a bit of string, with a man, and stops, and digs, and there it is. And the pig is so happy. You have never seen anybody so happy. And the man says well done, and gives it an acorn. An acorn. And puts the thing in his pocket. And I have seen the look on that pig. So now they mostly take a dog, because a dog does not know what it has got. But this pig got here first, and there is no man, and there is no string. Fly in at the cut, round the light, through the marbling, and out past the left ear. It is not going to share."
ORIGIN = {
    "maker": "an oak root, a wet August, and somebody with a very good nose",
    "today": "a flora wants to be seen",
    "needs": "a flora that wants to be smelt, by the right person, from under the ground",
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
    warp = lambda p: math.sin(p[0] / 74 + 2.2 * math.sin(p[1] / 131) + 1.3 * math.sin(p[2] / 97)) * math.cos(p[1] / 83 + 1.7 * math.sin(p[0] / 118))
    marble = lambda p: leaf_ if abs(warp(p)) < 0.27 else second
    front = lambda d: d @ W.unit(G + 0.10 * U) > 0.46
    side = lambda d: d @ W.unit(-S - 0.25 * U - 0.3 * G) > 0.93 or d @ W.unit(S - 0.6 * G + 0.2 * U) > 0.94
    w.part = "great rind"                                       # warts, each with five or six flat faces
    for k, d in enumerate(W.fibonacci(430)):
        if front(d) or side(d) or not ok(d * 700):
            continue
        r = 668 * (1 + 0.05 * math.sin(4 * d[0] + 1) * math.sin(5 * d[1]))
        t_ = T.round_about(d, 1.1 * k)
        w.plate(d * r, d, t_, (92, 15, 92), second)
        w.plate(d * (r + 28), d, t_, (56, 24, 56), second)
    w.part = "great marble"
    A, V = np.linspace(0, math.tau, 53), np.linspace(0.03, 0.97, 27)
    f = lambda a, v: P(math.sin(math.pi * v) * math.cos(a), math.cos(math.pi * v), math.sin(math.pi * v) * math.sin(a)) * 560
    T.sheet(w, f, A, V, lambda i, j: marble(f(mid(A, i), mid(V, j))), thick=12, skip=lambda i, j: front(W.unit(f(mid(A, i), mid(V, j)))) or side(W.unit(f(mid(A, i), mid(V, j)))) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great cut"
    n0 = W.unit(G + 0.10 * U); y0 = W.unit(U - n0 * (U @ n0)); x0 = np.cross(n0, y0)
    for r in range(474, 680, 34):
        n = int(math.tau * r / 38)
        for k in range(n):
            a = math.tau * k / n
            h = x0 * math.cos(a) + y0 * math.sin(a)
            p = h * r + n0 * 312
            if ok(p):
                w.plate(p, n0, h, (math.tau * r / n * 0.88, 20, 30), marble(p * 1.0))
    # the pig
    hd = P(0, 742, 170); look = W.unit(P(0.0, -0.12, 1.0)); top = W.unit(U - look * (U @ look)); sd = np.cross(top, look)
    w.part = "great pig"
    T.turned(w, hd - look * 230, look, lambda v: (104 + 138 * math.sin(math.pi * min(1, 0.20 + 0.70 * v)) ** 1.2, 330 * v), 20, 8, subject, thick=13)
    w.part = "great snout"                                      # it is a very good one
    c = hd + look * 220 - top * 34
    for j in range(3):
        for k in range(14):
            b = math.tau * (k + 0.5) / 14; h = sd * math.cos(b) * 1.15 + top * math.sin(b)
            w.plate(c + h * (92 + 6 * j) + look * (-92 + 38 * j), W.unit(h), look, (44, 14, 34), subject)
    for ring, (r, m) in enumerate(((0, 1), (44, 8), (88, 15))):
        for k in range(m):
            b = math.tau * k / m + math.pi / 2
            h = sd * math.cos(b) + top * math.sin(b)
            if ring == 1 and k in (2, 6):
                w.plate(c + h * (r + 4) + look * 42, look, top, (40, 26, 62), leaf_)
            else:
                w.plate(c + h * r + look * 26, look, h, (36, 26, 38), second)
    w.part = "great eyes"
    for z in (-1, 1):
        p = hd + sd * z * 112 + top * 108 + look * 196
        w.plate(p, W.unit(look + 0.4 * top + 0.3 * z * sd), top, (52, 40, 62), leaf_)
        w.part = "great ears"
        us, vs = np.linspace(-1, 1, 5), np.linspace(0, 1, 8)
        e = hd + sd * z * 150 + top * 160 + look * 20
        g = lambda u, v: e + (sd * z * 0.75 + top * 0.55 + look * 0.1) * (30 + 190 * v) + look * (170 * v * v) - top * 150 * v * v + (sd * 0.3 * z + look * -0.8 + top * 0.3) * u * 84 * (1 - v) ** 0.7
        T.sheet(w, g, us, vs, subject, thick=12, skip=lambda i, j: not ok(g(mid(us, i), mid(vs, j))))
        w.part = "great trotters"                               # mine
        run = [P(z * 330, 700, 60), P(z * 440, 640, 200), P(z * 470, 540, 330), P(z * 440, 420, 450)]
        run = [p for p in W.resample(run, 38) if ok(p)]
        if len(run) > 3:
            T.stem(w, run, lambda t: 74 - 20 * t, 9, 40, subject, thick=12)
            d = W.unit(run[-1] - run[-3])
            for m in (-1, 1):
                w.plate(run[-1] + d * 62 + sd * m * 27, W.unit(look + 0.3 * top), d, (46, 60, 76), leaf_)
        w.part = "great eyes"
    w.part = "great back"
    run = [p for p in W.resample([hd - look * (170 + 520 * t) - U * 90 * t * t + U * 20 for t in np.linspace(0, 1, 14)], 44) if ok(p)]
    if len(run) > 3:
        T.stem(w, run, lambda t: 215 * math.sin(math.pi * (0.42 + 0.44 * t)), 16, 44, subject, thick=13)
        w.part = "great tail"
        e = run[-1]; d = W.unit(run[-1] - run[-3]); x = W.tangent_pair(d)[0]; y = np.cross(d, x)
        q_ = [e + d * (30 + 90 * t) + U * 150 * t + (x * math.cos(11 * t) + y * math.sin(11 * t)) * 44 for t in np.linspace(0, 1, 24)]
        q_ = [p for p in W.resample(q_, 28) if ok(p)]
        if len(q_) > 3:
            w.rod(q_, 22, 22, 27, subject)
    for q in range(9):                                          # the oak has not been asked
        a = math.pi / 2 + math.tau * (q + 0.5) / 9
        if abs((a - math.pi / 2 + math.pi) % math.tau - math.pi) < 0.6:
            continue
        o = P(math.cos(a), 0, math.sin(a)); sd_ = np.cross(U, o)
        w.part = "roots"
        run = [o * (975 - 210 * math.sin(math.pi * t) + 30 * math.sin(5 * t + q)) + U * (460 - 1180 * t) + sd_ * 150 * math.sin(3 * t + q) for t in np.linspace(0, 1, 40)]
        run = [p for p in W.resample(run, 42) if ok(p) and clear(p, 420) and np.linalg.norm(p) > 740]
        if len(run) > 4:
            T.stem(w, run, lambda t: 54 - 30 * t, 8, 42, leaf_, thick=12, furrow=0.10)
    w.part = "leaves"
    for i in range(110):
        a, r = i * W.GOLDEN, 1000 * math.sqrt((i + 0.5) / 110)
        s, g_ = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g_) + 52, g_)
        if ok(p) and clear(p, 230):
            T.leaf(w, p, W.unit(T.round_about(U, 2.1 * i) + 0.16 * U), W.unit(U + 0.3 * T.round_about(U, i)), 120, 56, subject if i % 4 == 0 else leaf_, fold=0.2, thick=11)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great snout", "great eyes", "great ears", "great trotters", "great pig")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 330, 1062).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(700, 560, 660).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-700, 800, 300).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-390, -380, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Pawprints", "cytoplasm": ("Oakfall", "clumps"), "sky": "Woodland"}
FLORA = [
    {"species": "GreatCap", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Time"), ("Beetle", "Charge"), ("Weevil", "Space"), ("Wisp", "Mass"), ("Owl", "Space"), ("Ladybird", "Charge"))]
HIVES = []
