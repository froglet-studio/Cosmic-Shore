"""One veiled lady, a bamboo mushroom in a net skirt to the ground, with the core behind the lace.

She came up at four in the morning, and she will be gone by lunch.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "veiledlady"
SEED = 3121
NAME = "Dressed by Six, Gone by Lunch"
DESCRIPTION = "She was an egg at midnight. At four in the morning she got up, in the dark, in the bamboo, so fast that you can hear it, it creaks. By five she had her hat on. By six she had let down her skirt, all the way to the floor, and it is lace, every bit of it, and nobody helped her, and there is not a stitch out. She has got until about lunch. There is no wedding. There is nobody here but flies. And she smells, there is no nice way to say this, she smells like something behind a butcher's, and the flies think that she is the most beautiful thing that they have ever seen in their lives, and do you know, they are right. Fly in through the net, round the light, and up under the hat. Mind the lace."
ORIGIN = {
    "maker": "a bamboo wood, a warm wet night, and an egg",
    "today": "a flora takes days to grow and stays",
    "needs": "a flora that stands up whole in one minute, lets a net down round itself, and is gone the same day",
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


def lady(w, c, k, up, lace, cap, big=True):
    """A pitted bell of a hat, a net let down from under it, a white leg, and the torn egg she got out of."""
    x = W.unit(G - up * (G @ up)); y = np.cross(up, x)
    ok = (lambda p: 446 < np.linalg.norm(p) < 1108 and clear(p, 190)) if big else (lambda p: 440 < np.linalg.norm(p) < 1108)
    part = w.part
    def net(a, v, m=0.0):                                       # from under the hat to the ground
        r = 170 + 640 * math.sin(math.pi / 2 * v) ** 0.95 + 34 * math.sin(6 * a) * v + m
        return c + ((x * math.cos(a) + y * math.sin(a)) * r + up * (560 - 1130 * v ** 1.45)) * k
    n = 22 if big else 7
    w.part = part + " lace"
    for z in (-1, 1):
        for i in range(n):
            run = [net(math.tau * i / n + z * 1.05 * v, v, 13 * z) for v in np.linspace(0.02, 1, 60 if big else 13)]
            if big:
                run = [p for p in W.resample(run, 38)]
                keep = []
                for p in run:                                   # broken where it would touch the light, or the pilot
                    if ok(p):
                        keep.append(p)
                    elif len(keep) > 2:
                        w.rod(keep, 27, 12, 36, lace); keep = []
                    else:
                        keep = []
                if len(keep) > 2:
                    w.rod(keep, 27, 12, 36, lace)
            else:
                run = [p for p in run if ok(p)]
                if len(run) > 2:
                    w.rod(run, 13, 11, 130 * k, lace)
    if big:
        w.part = part + " hem"
        run = [net(math.tau * i / 90, 1.0) for i in range(91)]
        w.rod([p for p in W.resample(run, 40) if ok(p)], 34, 15, 38, cap)
    w.part = part + " hat"
    na, nv = (26, 12) if big else (7, 3)
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.05, 1, nv + 1)
    def f(a, v):
        return c + ((x * math.cos(a) + y * math.sin(a)) * 345 * math.sin(math.pi / 2 * v) ** 0.8 + up * (1010 - 470 * v ** 1.7)) * k
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    T.sheet(w, f, A, V, cap, thick=16 if big else 11, skip=lambda i, j: (big and j > 1 and (i + (j // 2)) % 3 == 0 and j % 2 == 0) or not ok(f(mid(A, i), mid(V, j))))
    w.part = part + " leg"
    if big:
        leg = [p for p in W.resample([c - up * 440, c - up * 1000], 34) if 470 < np.linalg.norm(p) < 1100]
        T.stem(w, leg, lambda t: 118 + 26 * t, 15, 33, lace, thick=14)
        w.part = part + " egg"                                  # she did not stop to fold it
        for i in range(7):
            a = math.tau * i / 7
            o = x * math.cos(a) + y * math.sin(a)
            T.leaf(w, c - up * 990 + o * 170, W.unit(o * 0.7 + up), o, 270, 150, cap, fold=-0.2, thick=14)
    else:
        a_, b_ = c - up * 80 * k, c - up * 1000 * k
        if ok(b_):
            w.rod([a_, b_], 210 * k, 190 * k, 460 * k, lace)
    w.part = part


def build(w):
    leaf_, cap, lace = W.TEAMS
    w.part = "great"
    lady(w, U * 0, 1.0, W.unit(U + 0.05 * S), lace, cap)
    w.part = "others"                                           # all up at once, all in white
    for q, (s, u, g, k) in enumerate(((-690, 120, 520, 0.24), (720, 90, 500, 0.24), (-900, -40, -60, 0.28), (900, 10, -140, 0.28), (-560, 40, -760, 0.29), (590, 60, -740, 0.29), (20, 420, -850, 0.25), (-560, -480, 620, 0.17), (580, -500, 600, 0.17))):
        c = P(s, u, g)
        if not clear(c, 320) or not 680 < np.linalg.norm(c) < 960:
            continue
        lady(w, c, k, W.unit(U + 0.10 * T.round_about(U, 2.1 * q)), lace, cap, big=False)
        foot = P(s, max(land(s, g), u - 600), g)
        run = [p for p in W.resample([c - U * 1030 * k, foot], 60) if 540 < np.linalg.norm(p) < 1110]
        if len(run) > 2:
            w.rod(run, 30, 28, 58, lace)
    w.part = "bamboo"                                           # behind her, jointed
    for i in range(44):
        a = 2.4 * i + 0.3
        r = 760 + 230 * ((i * 0.618) % 1)
        s, g = r * math.cos(a), r * math.sin(a) - 120
        if g > 260 or math.hypot(s, g) > 1000:
            continue
        lo = land(s, g)
        hi = math.sqrt(max(0, 1085 ** 2 - s * s - g * g))
        run = [P(s + 20 * math.sin(0.004 * h), h, g) for h in np.arange(lo, hi, 20.0)]
        run = [p for p in run if clear(p, 260) and 500 < np.linalg.norm(p) < 1100]
        if len(run) < 8:
            continue
        w.rod(W.resample(run, 104), 34, 30, 96, leaf_)
        for j in range(8, len(run) - 2, 13):
            o = T.round_about(U, i + 2.0 * j)
            T.leaf(w, run[j] + o * 24, W.unit(o - 0.35 * U), U, 170, 30, leaf_, fold=0.1, thick=10)
    w.part = "flies"                                            # who are beside themselves
    for i in range(26):
        a = i * W.GOLDEN
        p = U * (800 + 170 * math.sin(1.7 * i)) + T.round_about(U, a) * (420 + 90 * math.sin(2.9 * i))
        if np.linalg.norm(p) < 1080 and clear(p, 210):
            h = T.round_about(U, a + 1.4)
            w.plate(p, U, h, (18, 14, 34), cap)
            for m in (-1, 1):
                o = W.unit(np.cross(U, h) * m + 0.5 * U - 0.4 * h)
                w.plate(p + o * 30, W.unit(U - o * (U @ o)), o, (17, 9, 34), leaf_)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, cap, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-60, 90, 1115).tolist(), "target": P(0, 90, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 220, 710).tolist(), "target": P(0, 90, 0).tolist(), "fov": 120},
    "above": {"pos": P(-430, 830, 640).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-330, -300, 1010).tolist(), "target": P(0, 130, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Netting", "cytoplasm": ("Ballgown", "streams"), "sky": "Seamstress"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "Haircap", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Space"), ("Beetle", "Mass"), ("Ant", "Charge"), ("Wisp", "Charge"), ("Beetle", "Time"), ("Ant", "Mass"))]
HIVES = []
