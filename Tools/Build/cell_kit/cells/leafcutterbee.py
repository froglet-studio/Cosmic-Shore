"""One leafcutter bee cell, a thimble made of neat ovals cut out of the rose leaves, with the core in it and the round lid half on, and roses all round with holes in them as neat as a ticket.

She is on her way back with another piece.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "leafcutterbee"
SEED = 3593
NAME = "Somebody Has Been at the Roses"
DESCRIPTION = "I went out to the roses, and every leaf had a hole in it. And not a nibble. A proper hole, round, as if somebody had gone along with a cup. And you think, that is very tidy, for vandals. And I sat down with a sandwich, and I waited, and it was a bee. She lands on the edge, and she goes round, snip, with her face, she does not measure it, and just as she gets to the end she starts flying, so that when it comes off she does not fall. And off she goes, with it under her, like a man on a surfboard. And she makes a little thimble out of them, ovals for the sides, circles for the lid, and she puts a dinner in, and one egg. And then she makes another one on top. She does about ten. And I had been going to spray them. I went round and thanked every one. Fly in at the top, past the lid, round the light, and out through the leaves by one of the holes. Tidily."
ORIGIN = {
    "maker": "a south wall, a rose in full leaf, and somebody with very good scissors",
    "today": "a flora has its leaves to itself",
    "needs": "a flora that is somebody's wallpaper",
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
    N = W.unit(U * 0.62 + G * 0.78); X = S; Y = np.cross(N, X)   # tipped, so that you can see in
    def wall(a, h, r):
        return N * h + (X * math.cos(a) + Y * math.sin(a)) * r
    def oval(c, n_, along, L, wd, dom, tag, k=0):
        """A piece she has cut: a patch of one curved sheet with an oval edge."""
        x = W.unit(along - n_ * (along @ n_)); y = np.cross(n_, x)
        us, vs = np.linspace(-1, 1, 8), np.linspace(-1, 1, 10)
        f = lambda u, v: c + y * u * wd + x * v * L - n_ * (0.00075 * (u * wd) ** 2)
        w.part = tag
        T.sheet(w, f, us, vs, dom, thick=11, skip=lambda i, j: mid(us, i) ** 2 + mid(vs, j) ** 2 > 0.98 or not ok(f(mid(us, i), mid(vs, j))))
    n = 7
    for lay, (r, h0, L, dm) in enumerate(((566, 40, 420, second), (640, -90, 380, subject))):
        for q in range(n):
            a = math.tau * (q + 0.5 * lay) / n + 0.2
            c = wall(a, h0, r); n_ = W.unit(X * math.cos(a) + Y * math.sin(a))
            oval(c, n_, W.unit(N + 0.22 * np.cross(N, n_)), L, 205, dm, "great ovals")
    w.part = "great bottom"
    for lay in range(2):
        B, V = np.linspace(0, math.tau, 31), np.linspace(0, 1, 5)
        g = lambda a, v: wall(a, -300 - (180 + 40 * lay) * v, (566 + 40 * lay) * (1 - 0.72 * v ** 1.6))
        T.sheet(w, g, B, V, subject if lay else second, thick=11, skip=lambda i, j: not ok(g(mid(B, i), mid(V, j))) or (i + 3 * lay) % 10 < 1)
    w.part = "great dinner"                                     # pollen, with honey in
    for i in range(80):
        a, r = i * W.GOLDEN, 420 * math.sqrt((i + 0.5) / 80)
        p = wall(a, -470 + 40 * math.sin(3 * i) * 0.5, r)
        if ok(p):
            w.plate(p, W.unit(N + 0.4 * T.round_about(N, i)), T.round_about(N, 2 * i), (52, 40, 52), leaf_)
    def disc(c, n_, R_, tag, dom):
        x, y = W.tangent_pair(n_)
        for ring in range(4):
            r = R_ * (ring + 0.5) / 4; m = max(5, int(math.tau * r / (R_ * 0.27)))
            for i in range(m):
                a = math.tau * (i + 0.5 * (ring % 2)) / m; h = x * math.cos(a) + y * math.sin(a); p = c + h * r
                if ok(p) and clear(p, 230):
                    w.part = tag
                    w.plate(p, n_, h, (R_ * 0.235, 12, R_ * 0.225), dom)
    disc(P(-560, 740, -60), W.unit(P(-0.5, 0.75, 0.25)), 330, "great lid", second)   # half on
    # she is on her way back, like a man on a surfboard
    def bee(c, d, up, L):
        d = W.unit(d); up = W.unit(up - d * (up @ d)); sd = np.cross(up, d)
        w.part = "great bee"
        T.stem(w, [c + d * L * (t - 0.5) for t in np.linspace(0, 1, 12)], lambda t: L * 0.23 * (0.45 + 0.55 * abs(math.sin(math.pi * (1.42 * t + 0.10)))), 10, L / 10, lambda k, i: leaf_ if (k // 2) % 2 else subject, thick=11)
        w.part = "great bee bits"
        for i, e in enumerate(W.fibonacci(18)):
            e = P(*e); w.plate(c + d * L * 0.60 + e * L * 0.13, e, T.round_about(e, i), (L * 0.10, 12, L * 0.10), leaf_)
        for z in (-1, 1):
            w.plate(c + d * L * 0.66 + sd * z * L * 0.14 + up * L * 0.04, W.unit(sd * z + 0.6 * d), up, (L * 0.10, 14, L * 0.15), subject)
            for fore in (0, 1):
                h = W.unit(sd * z * (0.95 if fore else 0.6) - d * (0.30 if fore else 0.85) + up * 0.6)
                for m in range(3):
                    w.plate(c + d * L * (0.14 - 0.08 * fore) + up * L * 0.22 + h * L * (0.62 if fore else 0.46) * (m + 0.6) / 3, W.unit(np.cross(h, d)), h, (L * (0.12 + 0.06 * math.sin(math.pi * (m + 1) / 4)), 9, L * (0.19 if fore else 0.14)), second)
            for m in range(3):
                h = W.unit(sd * z * 0.7 - up + d * (0.4 - 0.4 * m))
                w.plate(c + d * L * (0.16 - 0.13 * m) + h * L * 0.27, d, h, (13, 13, L * 0.20), leaf_)
        oval(c - up * L * 0.42 - d * L * 0.05, -up, d, L * 0.72, L * 0.40, second, "great piece")
    bee(P(640, 420, 520), P(-0.75, 0.05, -0.25), P(0.12, 0.9, 0.35), 300)
    for q in range(9):                                          # every leaf, as neat as a ticket
        a = -math.pi / 2 + (q - 4) * 0.52; o = P(math.cos(a), 0, math.sin(a)); sd = np.cross(U, o)
        run = [o * (930 - 60 * math.sin(math.pi * t)) + U * (-620 + 1130 * t) + sd * 150 * math.sin(2.4 * t + q) for t in np.linspace(0, 1, 32)]
        run = [p for p in W.resample(run, 46) if ok(p) and clear(p, 330) and np.linalg.norm(p) > 760]
        if len(run) < 6:
            continue
        w.part = "canes"
        T.stem(w, run, lambda t: 32 - 12 * t, 7, 46, leaf_, thick=11)
        for k in range(3, len(run) - 1, 4):
            z = 1 if (k // 4 + q) % 2 else -1; h = W.unit(sd * z + 0.35 * U + 0.2 * o); c = run[k] + h * 170; f_ = W.unit(-o + 0.3 * U)
            if not ok(c) or not clear(c, 380):
                continue
            x = h; y = W.unit(np.cross(f_, h)); us, vs = np.linspace(-1, 1, 9), np.linspace(-1, 1, 11)
            bx, by, br = 0.10 + 0.25 * math.sin(2.1 * k + q), 0.85 * (1 if (k + q) % 3 else -1), 0.62
            def lf(u, v):
                return c + x * v * 140 + y * u * 96 * math.sqrt(max(0.05, 1 - v * v * 0.92)) + f_ * 18 * u * u
            w.part = "bitten leaves"
            T.sheet(w, lf, us, vs, leaf_, thick=11, skip=lambda i, j: math.hypot((mid(vs, j) - bx) * 1.45, mid(us, i) - by) < br or not ok(lf(mid(us, i), mid(vs, j))))
        w.part = "roses"
        c = run[-1] + U * 40; c = c * min(1, 990 / np.linalg.norm(c))
        if ok(c) and clear(c, 380):
            for i, e in enumerate(W.fibonacci(46)):
                e = P(*e)
                if e @ W.unit(-o + 0.5 * U) < 0.75:
                    rr = 74 - 22 * ((i * 0.7549) % 1)
                    w.plate(c + e * rr, W.unit(e + 0.4 * T.round_about(e, i)), T.round_about(e, i), (44, 11, 44), subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great bee bits", "great bee", "great piece", "great lid", "roses")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(60, 330, 1056).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(-760, 460, 640).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -260, 1020).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Druse", "membrane": "Flowerbed", "cytoplasm": ("Orchard", "layers"), "sky": "Wildflowers"}
FLORA = [
    {"species": "Rose", "element": "Mass", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Time"), ("Bee", "Mass"), ("Ladybird", "Charge"), ("Butterfly", "Space"), ("Siskin", "Space"), ("Wisp", "Mass"))]
HIVES = []
