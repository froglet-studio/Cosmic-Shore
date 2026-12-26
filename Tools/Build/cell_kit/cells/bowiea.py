"""One climbing onion, a great green bulb split down the front with a tangle of curling stem coming out of the top and going everywhere, and the core in the bulb.

It went up the curtain on Monday.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room
from land import first

KEY = "bowiea"
SEED = 3457
NAME = "It Has Got Out"
DESCRIPTION = "It is an onion. It sits on a shelf, on top of the soil, not in it, and it is as big as a grapefruit, and it is green, and it does nothing whatever for six months. You dust it. And then one day there is a little green point at the top. And the next day it is a foot long. And the day after that it has got hold of the curtain. It has no leaves. It has just got curls, it is all curls, thin and green and going round and round, up the string, along the pole, round the clock. It does about a yard a week. It has got no plan at all. I have watched it, it goes past the window, and back past the window. And in the autumn it all goes brown and falls down behind the radiator, and there is the onion, on the shelf, looking as though it has been there the whole time. Fly in at the split, round the light, up out of the neck, and see if you can follow it."
ORIGIN = {
    "maker": "a hot dry shelf, no rain for six months, and one good look at a curtain",
    "today": "a flora comes up out of the ground and has leaves",
    "needs": "a flora that is all bulb for half the year and all curl for the other half",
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
    A, V = np.linspace(0, math.tau, 53), np.linspace(0.0, 1, 27)
    rad = lambda v: 690 * math.sin(math.pi * (0.10 + 0.78 * v ** 0.92)) ** 0.62 * (1 - 0.52 * max(0, v - 0.72) / 0.28)
    y_ = lambda v: -720 + 1400 * v
    split = lambda a, v: abs((a - math.pi / 2 - 0.08 * math.sin(9 * v) + math.pi) % math.tau - math.pi) < 0.74 * math.sin(math.pi * min(1, max(0, (v - 0.08) / 0.92))) ** 0.6
    coat = lambda R_, s0: (lambda a, v: P(rad(v) * R_ * math.cos(a), y_(v) * (0.5 + 0.5 * R_) + s0, rad(v) * R_ * math.sin(a)))
    f = coat(1.0, 0.0)
    w.part = "great bulb"
    T.sheet(w, f, A, V, lambda i, j: second if i % 13 == 0 else subject, thick=13, skip=lambda i, j: split(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))) or (i % 13 in (6, 7) and 7 < j < 17 and i > 26))
    w.part = "great coats"                                      # there is always another one
    f2 = coat(0.83, 0.0); A2 = np.linspace(0, math.tau, 45)
    T.sheet(w, f2, A2, V, leaf_, thick=11, skip=lambda i, j: split(mid(A2, i), mid(V, j)) or not 470 < np.linalg.norm(f2(mid(A2, i), mid(V, j))) or (i % 11 in (5, 6) and 7 < j < 17 and i > 22))
    w.part = "great edges"
    for z in (-1, 1):
        run = []
        for v in np.linspace(0.12, 0.97, 60):
            q = 0.74 * math.sin(math.pi * min(1, max(0, (v - 0.08) / 0.92))) ** 0.6 + 0.03
            a = math.pi / 2 + 0.08 * math.sin(9 * v) + z * q
            run.append(P(rad(v) * math.cos(a), y_(v), rad(v) * math.sin(a)) * 1.02)
        w.rod([p for p in W.resample(run, 40) if ok(p)], 40, 28, 37, second)
    def stem_run(t):                                            # past the window, and back past the window
        a = -math.pi / 2 + 13.5 * t; r = 90 + 860 * min(1, 2.6 * t) ** 0.8
        y = 700 + 260 * math.sin(min(1, 5 * t) * math.pi / 2) - 820 * max(0, t - 0.25) / 0.75 + 110 * math.sin(17 * t)
        p = P(r * math.cos(a), y, r * math.sin(a))
        return p * min(1, 1040 / np.linalg.norm(p))
    main = [stem_run(t) for t in np.linspace(0, 1, 500)]
    main = [p for p in W.resample(main, 38) if ok(p) and clear(p, 230) and np.linalg.norm(p) > 560]
    w.part = "great stem"
    keep, cur = [], [main[0]]
    for p in main[1:]:
        if np.linalg.norm(p - cur[-1]) > 60:
            keep.append(cur); cur = []
        cur.append(p)
    for run in keep + [cur]:
        if len(run) > 4:
            T.stem(w, run, lambda t: 30, 7, 38, leaf_, thick=11)
    w.part = "great curls"
    for k in range(4, len(main) - 2, 3):
        d = W.unit(main[k + 1] - main[k - 1]); n_ = W.unit(main[k])
        e = W.unit(np.cross(d, n_) * (1 if k % 2 else -1) + n_ * 0.35 + U * 0.25)
        q_ = np.cross(d, e)
        L = 150 + 60 * math.sin(1.7 * k)
        run = [main[k] + e * (40 + L * t) + (d * math.cos(9 * t) + q_ * math.sin(9 * t)) * 62 * t ** 0.8 * (1.25 - t) for t in np.linspace(0, 1, 22)]
        run = [p for p in W.resample(run, 32) if ok(p) and clear(p, 210)]
        if len(run) > 4:
            w.rod(run, 15, 14, 31, leaf_ if k % 9 else second)
    w.part = "great flowers"
    for k in range(7, len(main) - 2, 8):
        n_ = W.unit(main[k])
        c = main[k] + n_ * -74
        if ok(c) and clear(c, 240):
            x = W.tangent_pair(n_)[0]
            for q in range(6):
                h = math.cos(math.tau * q / 6) * x + math.sin(math.tau * q / 6) * np.cross(n_, x)
                w.plate(c + h * 38, W.unit(-n_ + h * 0.4), h, (24, 12, 50), subject)
    w.part = "great roots"
    for q in range(15):
        a = math.tau * q / 15
        run = [P((300 + 480 * t) * math.cos(a + 0.35 * t), max(-700 - 230 * t ** 0.6, -915) + 20 * math.sin(7 * t + q), (300 + 480 * t) * math.sin(a + 0.35 * t)) for t in np.linspace(0, 1, 12)]
        run = [p for p in W.resample(run, 40) if ok(p) and clear(p, 230)]
        if len(run) > 3:
            w.rod(run, 30, 24, 38, second)
    w.part = "shelf"                                            # it is dusted on Fridays
    for i in range(-6, 7):
        for j in range(-5, 6):
            s, g_ = 150 * i + (75 if j % 2 else 0), 132 * j
            p = P(s, land(s, g_) + 32, g_)
            if ok(p) and clear(p, 220) and abs(g_) < 620:
                w.plate(p, U, S, (118, 14, 138), second)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    first(w, "great edges", "great flowers", "great stem")
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)

    room.open_starts(w)


SHOTS = {
    "whole": {"pos": P(0, 60, 1108).tolist(), "target": P(0, 20, 0).tolist(), "fov": 122},
    "side": {"pos": P(860, 180, 670).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "above": {"pos": P(-420, 900, 440).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
    "low": {"pos": P(-370, -400, 960).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Nest", "membrane": "Geckos", "cytoplasm": ("Helix", "even"), "sky": "Abyss"}
FLORA = [
    {"species": "AirPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silverfish", "Charge"), ("Butterfly", "Mass"), ("Gecko", "Time"), ("Wisp", "Space"), ("Silkmoth", "Time"), ("Ladybird", "Mass"))]
HIVES = []
