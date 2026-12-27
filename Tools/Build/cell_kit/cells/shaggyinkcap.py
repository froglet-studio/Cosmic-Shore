"""One shaggy ink cap, a tall white wig of curled scales, turning to ink from the hem up, with the core inside.

It began very well.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "shaggyinkcap"
SEED = 3217
NAME = "It Began So Well"
DESCRIPTION = "They call it the lawyer's wig. It comes up on the lawn overnight, white, tall, curled, beautifully turned out, and it stands there on Monday morning with something important to say. It says, Dear Sirs. And then it cannot think how to go on. And by Monday lunch it has started to go at the edges. It is turning into ink. That is what it does, it goes to ink, from the bottom up, all of it, by itself, drip, on the grass, and people used to collect it and write with it, wills and so on, so it did come to something in the end. By Tuesday there is a stalk, and a black ring, and a very large blot. Fly up under the hem, mind the drips, round the light, and out through a gap in the curls. It is not sad. It was only ever a draft."
ORIGIN = {
    "maker": "a wet lawn, a warm night, and something important to say",
    "today": "a flora that is finished falls apart in dry pieces",
    "needs": "a flora that melts from its hem upward and leaves a pool that other things can drink, and write with",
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
    leaf_, ink, wig = W.TEAMS
    ok = lambda p: 446 < np.linalg.norm(p) < 1104 and clear(p, 190)
    mid = lambda B, i: (B[i] + B[i + 1]) / 2
    ax = W.unit(U + 0.06 * S)
    x = W.unit(G - ax * (G @ ax)); y = np.cross(ax, x)
    def f(a, v, m=0.0):                                         # a tall bell, flared and ragged at the hem
        h = 960 - 1420 * v
        r = 640 * math.sin(math.pi / 2 * min(1.0, 1.55 * v)) ** 0.72 + 150 * max(0, v - 0.72) ** 1.3 / 0.28 ** 1.3 + m
        o = x * math.cos(a) + y * math.sin(a)
        return o * r + ax * (h + 40 * math.sin(5 * a) * max(0, v - 0.6))
    na, nv = 48, 26
    A, V = np.linspace(0, math.tau, na + 1), np.linspace(0.03, 1, nv + 1)
    gap = lambda a, v: abs((a + math.pi) % math.tau - math.pi) < 0.16 + 0.95 * max(0, v - 0.40) ** 0.7 and v > 0.40      # torn up the front
    w.part = "great wig"
    T.sheet(w, f, A, V, lambda i, j: ink if mid(V, j) + 0.06 * math.sin(2.1 * i) > 0.82 else wig, thick=15,
            skip=lambda i, j: gap(mid(A, i), mid(V, j)) or not ok(f(mid(A, i), mid(V, j))))
    w.part = "great curls"                                      # each one turned up at the end
    for j, v in enumerate(np.linspace(0.16, 0.78, 9)):
        n = int(9 + 13 * min(1, 1.5 * v))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n + 0.05 * math.sin(3 * i + j)
            if gap(a, v):
                continue
            o = x * math.cos(a) + y * math.sin(a)
            p = f(a, v, 34)
            q = p + o * 34 - ax * 74
            r_ = q + o * 58 - ax * 14
            e = r_ + o * 14 + ax * 44
            t_ = np.cross(ax, o)
            for s0, s1, wd in ((p, q, 104), (q, r_, 92), (r_, e, 66)):
                go = W.unit(s1 - s0)
                c = (s0 + s1) / 2
                if ok(c) and np.linalg.norm(s1) < 1100:
                    w.plate(c, W.unit(np.cross(t_, go)), go, (wd, 13, np.linalg.norm(s1 - s0) * 0.94), wig if j < 7 and s1 is not e else ink)
    w.part = "great drips"
    for i in range(38):
        a = math.tau * i / 38
        if gap(a, 0.98):
            continue
        p = f(a, 1.0) - ax * 22
        L = 60 + 190 * abs(math.sin(2.7 * i)) ** 1.6
        run = [p, p - U * L]
        run = [p_ for p_ in W.resample(run, 30) if ok(p_)]
        if len(run) > 1:
            w.rod(run, 24, 20, 29, ink)
        d = p - U * (L + 70)
        if ok(d) and d @ U > land(d @ S, d @ G) + 40:
            T.turned(w, d - U * 40, U, lambda v: (30 * math.sin(math.pi * v ** 0.6) ** 0.9, 90 * v), 6, 3, ink, thick=10)
    w.part = "great gills"                                      # going to black inside
    for i in range(30):
        a = math.tau * (i + 0.5) / 30
        if gap(a, 0.8):
            continue
        run = [f(a, v, -86) for v in np.linspace(0.34, 0.90, 12)]
        run = [p for p in W.resample(run, 48) if ok(p)]
        if len(run) > 2:
            w.rod(run, 13, 74, 46, ink)
    w.part = "great stalk"
    run = [p for p in W.resample([-ax * 450, -ax * 780, -ax * 1080], 33) if 450 < np.linalg.norm(p) < 1104]
    T.stem(w, run, lambda t: 104 + 30 * t, 15, 32, wig, thick=14)
    w.part = "blot"                                             # and what it had to say
    for i in range(110):
        a, r = i * W.GOLDEN, 520 * math.sqrt((i + 0.5) / 110)
        r *= 1 + 0.25 * math.sin(5 * a)
        p = P(r * math.cos(a), 0, r * math.sin(a)); p = p + U * (land(p @ S, p @ G) + 30)
        if np.linalg.norm(p) < 1130 and clear(p, 200) and math.hypot(p @ S, p @ G) > 170:
            w.plate(p, U, T.round_about(U, a), (52, 12, 60), ink)
    w.part = "others"                                           # at every stage of the letter
    for q, (s, g, k, melt) in enumerate(((-740, 380, 0.22, 0), (760, 340, 0.22, 1), (-880, -140, 0.27, 1), (880, -200, 0.28, 0), (-520, -780, 0.30, 0), (480, -820, 0.30, 1), (0, -960, 0.24, 0), (-420, 800, 0.13, 1), (430, 780, 0.13, 0))):
        lo = land(s, g)
        c = P(s, lo + 900 * k, g)
        if not clear(c, 300) or np.linalg.norm(c) > 1010:
            continue
        top = 960 if not melt else 420
        w.part = "others"
        w.rod([P(s, lo + 20, g), P(s, lo + 900 * k, g)], 26, 24, 50, wig)
        n, m_ = 8, (6 if not melt else 2)
        AA, VV = np.linspace(0, math.tau, n + 1), np.linspace(0.06, 1, m_ + 1)
        def g_(a, v, c=c, k=k, melt=melt):
            r = (600 * math.sin(math.pi / 2 * min(1, 1.5 * v)) ** 0.8) if not melt else 760 * v
            return c + (S * math.cos(a) + G * math.sin(a)) * r * k + U * ((960 - 1300 * v) if not melt else (420 - 260 * v)) * k
        T.sheet(w, g_, AA, VV, lambda i, j, m_=m_: ink if j == m_ - 1 else wig, thick=11, skip=lambda i, j, g_=g_: np.linalg.norm(g_(AA[i], VV[j])) > 1104)
    w.part = "lawn"
    for i in range(70):
        a, r = i * W.GOLDEN + 0.4, 560 + 440 * ((i * 0.7549) % 1)
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g) + 26, g)
        if np.linalg.norm(p) < 1100 and clear(p, 260):
            for j in range(3):
                o = T.round_about(U, math.tau * j / 3 + i)
                T.leaf(w, p + o * 16, W.unit(U + 0.45 * o), o, 120 + 30 * (i % 3), 24, leaf_, fold=0.1, thick=10)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, wig, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-50, -20, 1116).tolist(), "target": P(0, 60, 0).tolist(), "fov": 122},
    "side": {"pos": P(800, 120, 780).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "above": {"pos": P(-440, 800, 660).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
    "low": {"pos": P(-300, -520, 940).tolist(), "target": P(0, 60, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Parasols", "membrane": "Mudflat", "cytoplasm": ("Studio", "streams"), "sky": "Raindrop"}
FLORA = [
    {"species": "InkCap", "element": "Mass", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Charge"), ("Wisp", "Space"), ("Ant", "Time"), ("Cassida", "Mass"), ("Nightjar", "Time"), ("Wisp", "Mass"))]
HIVES = []
