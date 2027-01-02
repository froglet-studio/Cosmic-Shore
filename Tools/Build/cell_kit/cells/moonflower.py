"""One moonflower at the moment of opening, a great white trumpet still wound half shut like an umbrella, the core coming up its throat.

It takes about a minute. People bring chairs.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "moonflower"
SEED = 3257
NAME = "People Bring Chairs"
DESCRIPTION = "All day long it is a green thing on a wall, wound up tight, like an umbrella somebody was cross with. And in the evening, at about ten past seven, when the light goes, people come out. They bring chairs. They bring a flask. They sit in a row in the garden and nobody says anything, and they look at a bud. And nothing happens, and nothing happens, and somebody says, is it that one, and then it gives a sort of a shiver. And it lets go. It goes round. It goes all the way round and out, in about the time it takes to say so, and there is a great white thing the size of a plate, with a star on it, that was not there before, and it smells of the whole of the summer. And they all say ah. And in the morning it is over, and there is another one for tonight. Fly in on the turn, round with the folds, down the throat, round the light, and out as it opens. You are just in time."
ORIGIN = {
    "maker": "a warm wall, the end of the light, and a moth that is very nearly here",
    "today": "a flora opens as it grows and never shuts",
    "needs": "a flora that stays wound shut until its cell goes dark, and then opens in a single turn",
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
    leaf_, star, white = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    ax = W.unit(G * 0.80 + U * 0.52 - S * 0.12)
    x = W.unit(U - ax * (U @ ax)); y = np.cross(ax, x)
    n, m_ = 70, 26
    A, V = np.linspace(0, math.tau, n + 1), np.linspace(0, 1, m_ + 1)
    def f(a, v, out=0.0):                                       # five pleats, each still lying over the next, all wound one way
        q = (a / math.tau * 5) % 1                              # where we are across the pleat
        b = a - 1.25 * v ** 1.3                                 # the turn that has not come out yet
        r = 455 + 90 * v + 440 * max(0, v - 0.30) ** 1.5 / 0.7 ** 1.5
        r += (150 * v ** 1.4) * (q - 0.5) + out
        h = -520 + 1040 * v - 330 * max(0, v - 0.55) ** 2 / 0.2025 * (0.55 + 0.45 * math.sin(math.pi * q))
        return (x * math.cos(b) + y * math.sin(b)) * r + ax * h
    w.part = "great trumpet"
    T.sheet(w, f, A, V, lambda i, j: star if 5 <= i % 14 <= 8 else white, thick=13,
            skip=lambda i, j: (i % 14 == 13) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great seams"                                      # the edge of each pleat, standing off, going round and round
    for q in range(5):
        a = math.tau * (q + 0.985) / 5
        run = [f(a - 0.02, v, 44) for v in np.linspace(0.04, 1.0, 26)]
        run = [p for p in W.resample(run, 44) if ok(p)]
        if len(run) > 3:
            w.rod(run, 40, 20, 42, leaf_, normal=ax)
    w.part = "great tube"                                       # and the long neck it came up
    run = [-ax * 560, -ax * 700 - U * 30, -ax * 820 - U * 100, -ax * 900 - U * 230 - S * 60]
    T.stem(w, [p for p in W.resample(run, 33) if ok(p)], lambda t: 210 * (1 - t) ** 1.6 + 60, 15, 32, white, thick=13)
    w.part = "great sepals"
    for q in range(5):
        a = math.tau * q / 5 + 0.3
        o = x * math.cos(a) + y * math.sin(a)
        b = -ax * 760 + o * 130
        if ok(b + ax * 180 + o * 90):
            T.leaf(w, b, W.unit(ax * 0.8 + o * 0.6), o, 330, 92, leaf_, fold=0.15, thick=12)
    # tomorrow's, and yesterday's
    vines = []
    for q in range(5):
        a0 = 0.5 + 0.9 * q
        run = [P((880 + 50 * math.sin(3 * t + q)) * math.cos(a0 + 0.5 * math.sin(2 * t + q)), -640 + 1330 * t, -(880 + 50 * math.sin(3 * t + q)) * abs(math.sin(a0 * 0.62 + 0.3 + 0.35 * math.sin(2 * t)))) for t in np.linspace(0, 1, 40)]
        run = [p for p in W.resample(run, 46) if 560 < np.linalg.norm(p) < 1085 and clear(p, 260)]
        w.part = "vines"
        if len(run) > 6:
            w.rod(run, 24, 22, 44, leaf_)
            vines.append(run)
    for q, run in enumerate(vines):
        for i in range(2, len(run) - 1, 3):
            p = run[i]
            d = W.unit(-p + 0.9 * T.round_about(U, i + q) * np.linalg.norm(p))
            if (i // 3) % 3:
                w.part = "vine leaves"                          # hearts
                for z in (-1, 1):
                    e = W.unit(d + z * 0.55 * np.cross(U, d) - 0.25 * U)
                    if np.linalg.norm(p + e * 150) < 1104:
                        T.leaf(w, p + d * 26, e, W.unit(U - 0.4 * W.unit(p)), 165, 74, leaf_, fold=0.1, thick=11)
            else:
                w.part = "buds"                                 # wound shut
                b0 = p + d * 30
                d = W.unit(d + 0.5 * U)
                bx = T.round_about(d, 0.0); by = np.cross(d, bx)
                if np.linalg.norm(b0 + d * 260) < 1104 and np.linalg.norm(b0 + d * 260) > 520:
                    aa, vv = np.linspace(0, math.tau, 9), np.linspace(0, 1, 8)
                    g_ = lambda a, v, b0=b0, d=d, bx=bx, by=by: b0 + d * 260 * v + (bx * math.cos(a + 3 * v) + by * math.sin(a + 3 * v)) * (16 + 46 * math.sin(math.pi * min(1, 0.05 + 0.97 * v)) * (0.5 + v))
                    T.sheet(w, g_, aa, vv, lambda i_, j: star if i_ % 4 == 0 else white, thick=11)
    w.part = "chairs"                                           # they have been here since six
    for q in range(11):
        a = math.radians(196 + 14.8 * q) + math.pi
        r = 640
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 40, g)
        to = W.unit(P(-s, 0, -g)); sd = np.cross(U, to)
        if not clear(p + U * 100, 330) or q == 5:
            continue
        w.plate(p + U * 84, U, to, (92, 14, 88), star)
        w.plate(p + U * 158 - to * 52, to, U, (92, 13, 118), star)
        for z in (-1, 1):
            for e in (-1, 1):
                w.plate(p + U * 34 + sd * z * 38 + to * e * 36, to, U, (13, 13, 78), star)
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
    first(w, "great sepals", "great seams")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-160, 330, 1050).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(920, 180, 580).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-620, 800, 430).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-200, -470, 990).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Broomsticks", "membrane": "Trellis", "cytoplasm": ("Midnight", "streams"), "sky": "Goingover"}
FLORA = [
    {"species": "MorningGlory", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Lavender", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MoonMoth", "Time"), ("MoonMoth", "Space"), ("Wisp", "Time"), ("Nightjar", "Mass"), ("Beetle", "Charge"), ("Wisp", "Mass"))]
HIVES = []
