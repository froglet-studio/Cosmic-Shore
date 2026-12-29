"""One ghost orchid in the air of a swamp, white, with two long twisted legs and no leaves, leaping, and the core held to its chest.

It is a frog, if you ask the frog.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "ghostorchid"
SEED = 3343
NAME = "There Is Nothing There"
DESCRIPTION = "It is in a swamp in Florida, half way up a tree, and there is not a plant. That is the first thing you notice. There are some green roots, flat on the bark, like string that somebody has forgotten. No leaves. And about a foot out in front of that, in the air, in the dark, with nothing holding it up, there is a white frog. It is in the middle of a jump. It has its arms out, and it has two long legs, and they are trailing behind it and they have got a twist in them. And you can wait as long as you like, it does not come down. Men have waded in there up to here to see it. They have stood all night. And they tell people about it when they get home, and they have a photograph, and it is very dark, and somebody always says, where. Fly in under the arms, round the light, down one leg with the twist, and up the other. There is a moth that knows it quite well. But it only comes when nobody is there."
ORIGIN = {
    "maker": "a pond apple in a drowned wood, and a moth with a tongue ten inches long",
    "today": "a flora shows its leaves all year and its flower for a week",
    "needs": "a flora that is all root and flower, with nothing in between, so the flower seems to hang on nothing",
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
    w.part = "great body"                                       # the lip, wide at the chest, wrapped a little round what it is carrying
    A, V = np.linspace(-1, 1, 21), np.linspace(0, 1, 19)
    def f(u, v):
        a = math.radians(90) + u * 1.12 * math.sin(math.pi * (0.24 + 0.58 * v)) ** 0.8
        r = 560 + 40 * math.sin(math.pi * v) + 30 * u * u
        y = 470 - 1010 * v
        return P(r * math.cos(a) * 1.0, y, -r * math.sin(a))
    T.sheet(w, f, A, V, subject, thick=13, skip=lambda i, j: not ok(f(mid(A, i), mid(V, j))))
    for m in (-1, 1):
        w.part = "great arms"                                   # up and out, as you would
        us, vs = np.linspace(-1, 1, 7), np.linspace(0, 1, 15)
        g = lambda u, v, m=m: P(m * (430 + 560 * v), 300 + 330 * math.sin(1.7 * v), -330 + 560 * v) * 0.93 + (U * 0.8 + G * 0.3 - S * m * 0.35) * u * 105 * math.sin(math.pi * (0.16 + 0.74 * v))
        T.sheet(w, g, us, vs, lambda i, j: subject, thick=13, skip=lambda i, j, g=g: not ok(g(mid(us, i), mid(vs, j))))
        w.part = "great fingers"
        tip = g(0, 1)
        for z in range(4):
            e = W.unit(S * m * (0.6 - 0.2 * z) + U * (0.7 - 0.5 * z) + G * 0.3)
            if ok(tip + e * 120):
                w.rod([tip + e * 16, tip + e * 70, tip + e * 124], 30, 18, 50, subject)
        w.part = "great legs"                                   # with a twist in them
        run = [P(m * (170 + 640 * math.sin(2.2 * t) ** 1.0), -520 - 330 * math.sin(math.pi * 0.62 * t) + 120 * t * t, -430 + 1090 * t ** 1.15) for t in np.linspace(0, 1, 60)]
        run = [p for p in W.resample(run, 34) if ok(p)]
        L = len(run)
        for k in range(1, L - 1):
            t = k / L
            d = W.unit(run[k + 1] - run[k - 1])
            o = W.unit(U - d * (U @ d)); b = np.cross(d, o)
            tw = 7.0 * t * m
            nn = o * math.cos(tw) + b * math.sin(tw)
            wd = 165 * (1 - t) ** 0.6 + 34
            w.plate(run[k], nn, d, (wd, 15, 33), subject)
            if wd > 60:
                for z in (-1, 1):
                    p = run[k] + np.cross(d, nn) * z * (wd / 2 + 13)
                    if ok(p):
                        w.plate(p, nn, d, (18, 22, 36), second)
    w.part = "great petals"                                     # the rest of it, green, blown back like hair
    for q, a in enumerate((-0.95, -0.48, 0.0, 0.48, 0.95)):
        e = W.unit(U * math.cos(a) + S * math.sin(a) - G * 0.40)
        b = P(0, 470, -300) + S * math.sin(a) * 150
        if ok(b + e * 330):
            T.leaf(w, b + e * 40, e, G, 400, 62, second, fold=0.2, thick=13)
    w.part = "great face"
    c = P(0, 560, 60)
    T.turned(w, c - G * 40, W.unit(G + 0.25 * U), lambda v: (150 * math.sin(math.pi * (0.12 + 0.72 * v)) ** 0.7, 200 * v), 15, 7, subject, thick=13)
    w.part = "great eyes"
    for m in (-1, 1):
        p = c + P(m * 104, 128, 70); e = W.unit(P(m * 0.6, 0.7, 0.7))
        T.turned(w, p, e, lambda v: (50 * math.cos(math.pi / 2 * 0.92 * v), 56 * v), 9, 4, second, thick=13)
    w.part = "great spur"                                       # ten inches, for the moth
    run = [P(60 * math.sin(3 * t), -560 - 390 * t, -330 + 120 * math.sin(2.4 * t)) for t in np.linspace(0, 1, 20)]
    run = [p for p in W.resample(run, 36) if ok(p)]
    w.rod(run, 24, 24, 34, second)
    # the tree it is on, and the string
    w.part = "trunks"
    for q, (a, r0) in enumerate(((-90, 86), (-128, 60), (-52, 64), (-165, 56), (-15, 58))):
        o = P(math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
        run = [o * (900 - 60 * math.sin(math.pi * t)) + U * (-620 + 1230 * t) + S * 30 * math.sin(5 * t + q) for t in np.linspace(0, 1, 30)]
        run = [p for p in W.resample(run, 36) if ok(p) and clear(p, 330)]
        if len(run) > 4:
            T.stem(w, run, lambda t, r0=r0: r0 * (1.5 - 0.8 * t), 8, 46, second, thick=10)
        w.part = "roots"
        for z in range(5):
            i0 = 5 + 3 * z
            if i0 + 6 < len(run):
                rr = [run[i0 + j] * (1 - (r0 * 1.35 + 34) / 900) + np.cross(U, o) * (46 * math.sin(0.8 * j + z) * (-1) ** z) for j in range(7)]
                rr = [p for p in rr if ok(p)]
                if len(rr) > 3:
                    w.rod(W.resample(rr, 40), 22, 18, 38, leaf_)
        w.part = "trunks"
    w.part = "stalk"
    run = [P(0, 60, -700), P(40, 220, -640), P(20, 400, -520)]
    w.rod([p for p in W.resample(run, 36) if ok(p)], 20, 20, 34, second)
    w.part = "swamp"
    for q in range(4):
        for i in range(18 + 8 * q):
            a = math.tau * i / (18 + 8 * q)
            r = 260 + 190 * q
            p = P(r * math.cos(a), land(r * math.cos(a), r * math.sin(a)) + 56, r * math.sin(a))
            if np.linalg.norm(p) < 1110 and clear(p, 200) and (i + q) % 4:
                w.plate(p, U, P(-math.sin(a), 0, math.cos(a)), (24, 12, 60), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great face", "great eyes", "great arms")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(-120, 60, 1110).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(870, 80, 690).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-560, 770, 600).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(400, -330, 980).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Haunted", "membrane": "Crocodiles", "cytoplasm": ("Haunting", "twine"), "sky": "Countingonit"}
FLORA = [
    {"species": "NestFern", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.45},
    {"species": "Maidenhair", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("FlyingFrog", "Time"), ("FlyingFrog", "Space"), ("MoonMoth", "Mass"), ("MoonMoth", "Time"), ("Wisp", "Charge"), ("Nightjar", "Mass"))]
HIVES = []
