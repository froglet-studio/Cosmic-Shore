"""One three-leaved clover round the core with a fourth leaf stuck on to it with sticky tape, not quite the right size and not quite straight.

It has been entered for a competition.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "stickytape"
SEED = 3631
NAME = "It Does Not Count If You Stick One On"
DESCRIPTION = "There was a prize. It was a penknife. And it was for whoever found a four-leaved clover, and there were nineteen of us, and we were on our hands and knees all over that field. And there were threes. There were about nine million threes. And it got to four o'clock, and I had had an idea. I had some sticky tape. And I was very careful. You would have to have been right on top of it, and even then you would have thought, what a neat one. And Miss Alcott got her glasses out. And she looked at it, for a long time. And she said, that is a very lucky clover. It must be, because it has come all this way without falling off. And I got a sweet. I have still got the clover, and it is mostly tape. Fly in between two of the real ones, round the light, and out past the join. Do not breathe on it."
ORIGIN = {
    "maker": "a field with nine million threes in it, four o'clock, and a roll of tape",
    "today": "a flora has as many leaves as it has",
    "needs": "a flora that has been helped",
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
    N = W.unit(G * 0.94 + U * 0.22); 
    def heart(a, s, dom, edge, tag, tilt=0.0, off=0.0, wob=0.0):
        """One leaf, like a heart with its point on the light."""
        h = U * math.cos(a) + S * math.sin(a); h = W.unit(h - N * (h @ N)); h = W.unit(h + N * wob); sd = W.unit(np.cross(N, h) + N * tilt); n_ = np.cross(h, sd)
        wide = lambda v: 420 * s * math.sin(math.pi / 2 * min(1, 1.30 * v)) ** 0.9 * (1 if v < 0.72 else math.sqrt(max(0, 1 - ((v - 0.72) / 0.34) ** 2)))
        us, vs = np.linspace(-1, 1, 17), np.linspace(0.03, 1, 14)
        def f(u, v, k=0.0):
            notch = 0.17 * max(0, 1 - abs(u) * 2.2) * v ** 3
            return h * (440 + off + 590 * s * (v - notch)) + sd * u * wide(v) + n_ * (0.16 * abs(u) * wide(v) - 60 * v * v + k)
        w.part = tag
        T.sheet(w, f, us, vs, lambda i, j: edge if j in (6, 7) and 2 < i < 13 else dom, thick=30 if dom == subject else 6, skip=lambda i, j: not ok(f(mid(us, i), mid(vs, j))))
        w.part = tag + " rib"
        run = [p for p in W.resample([f(0, v, 26) for v in np.linspace(0.02, 0.92, 24)], 38) if ok(p)]
        for x, y in zip(run, run[1:]):
            w.plate((x + y) / 2, n_, W.unit(y - x), (24, 22, 37), edge)
        return f, h, sd, n_
    for a in (-0.80 + math.tau / 4, math.pi + 0.05, -math.pi / 2 - 0.10):
        heart(a, 0.98, leaf_, second, "great leaves")
    f, h, sd, n_ = heart(-0.05, 0.76, subject, second, "great extra", tilt=0.30, off=96, wob=0.18)   # what a neat one
    w.part = "great tape"                                       # mostly tape
    for q, (off, tl, L, k) in enumerate(((455, 0.16, 520, 74), (515, -0.42, 470, 98), (585, 0.62, 400, 122))):
        d = W.unit(sd + h * tl); e = np.cross(n_, d); c = h * off
        for i in range(int(L / 46)):
            for j in (-1, 1):
                x = -L / 2 + 46 * (i + 0.5); p = c + d * x + e * j * 31 + n_ * (k - 0.0011 * x * x)
                if ok(p) and np.linalg.norm(p) > 462:
                    w.plate(p, W.unit(n_ + d * x * 0.0022), d, (58, 10, 43), second)
        for z in (-1, 1):                                       # torn off with the teeth
            for j in range(4):
                p = c + d * z * (L / 2 + 20) + e * (-45 + 30 * j) + n_ * (k - 0.0011 * (L / 2) ** 2)
                if ok(p):
                    w.plate(p, n_, W.unit(d + e * 0.5 * (1 if j % 2 else -1)), (15, 9, 34), second)
    w.part = "roll"                                             # and there is some left
    c = P(-690, land(-690, 520) + 190, 520); ax = W.unit(P(0.50, 0.12, 0.85)); x, y = W.tangent_pair(ax)
    for r, wd, dm in ((165, 34, second), (128, 34, second), (92, 24, subject)):
        m = int(math.tau * r / 44)
        for i in range(m):
            a = math.tau * i / m; o = x * math.cos(a) + y * math.sin(a); p = c + o * r
            if ok(p):
                w.plate(p, o, np.cross(ax, o), (88, wd * 0.8, 42), dm)
    w.part = "stem"
    run = [P(-60 * math.sin(2 * t), -480 - 430 * t, -30 + 50 * t) for t in np.linspace(0, 1, 14)]
    run = [p for p in W.resample(run, 36) if ok(p)]
    T.stem(w, run, lambda t: 44, 8, 36, leaf_, thick=12)
    for i in range(64):                                         # about nine million threes
        a, r = i * W.GOLDEN, 380 + 650 * ((i * 0.7549) % 1); s, g_ = r * math.cos(a), r * math.sin(a); H = 80 + 130 * ((i * 0.5698) % 1)
        b0 = P(s, land(s, g_) + 24, g_); o = W.unit(U + 0.3 * T.round_about(U, 2.1 * i)); top = b0 + o * H
        if not ok(top) or not clear(top, 270) or top @ N > 700:
            continue
        w.part = "threes"
        w.rod([b0 + o * H * u for u in np.linspace(0, 0.9, 5)], 12, 12, 30, leaf_)
        x, y = W.tangent_pair(o)
        for q in range(3):
            b = math.tau * q / 3 + i; d = x * math.cos(b) + y * math.sin(b); e = np.cross(o, d)
            for z in (-1, 1):
                p = top + d * 40 + e * z * 17
                if ok(p):
                    w.plate(p, W.unit(o + 0.3 * e * z), W.unit(d + e * z * 0.25), (34, 11, 66), leaf_ if i % 5 else subject)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great tape", "great extra rib", "great extra", "great leaves rib", "roll")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(40, 120, 1102).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-700, 320, 810).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(300, -340, 1010).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Golfgreen", "membrane": "Guestsfordinner", "cytoplasm": ("Lawn", "clumps"), "sky": "Verypatient"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.5},
    {"species": "Clover", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Charge"), ("Ladybird", "Time"), ("Grasshopper", "Mass"), ("Butterfly", "Space"), ("Wisp", "Charge"), ("Beetle", "Time"))]
HIVES = []
