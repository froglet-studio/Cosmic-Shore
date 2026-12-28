"""A pansy, five petals and a face on them, with the core just where the nose would be.

It has an opinion about you and it is being polite.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird
import room

KEY = "pansyface"
SEED = 2633
NAME = "It Has Thought About You"
DESCRIPTION = "Its name is only the French for a thought, and you can see that it is having one. It has two dark eyebrows, and a dark beard with whiskers combed out on both sides, and it has turned all the way round to look at you, and now it is waiting to see whether you will say something first. All the others in the bed have turned round as well. The whiskers are not whiskers. They are lines painted on a landing strip, and they all point to the same place. Fly in along the whiskers, over the lip, round the core, and out behind the eyebrows, where it cannot see you."
ORIGIN = {
    "maker": "a window box, and a long wet spring with nobody to talk to",
    "today": "a flora in a cell grows facing any way it likes",
    "needs": "a flora whose flowers turn to face the nearest pilot, slowly, and go on facing the last place that they saw one",
}
U = W.unit(np.array([0.05, 0.99, -0.03]))
G = W.unit(np.array([0.7, -0.04, 0.72]) - U * (np.array([0.7, -0.04, 0.72]) @ U))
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


FA = W.unit(G * 0.955 + U * 0.295)
FY = W.unit(U - FA * (U @ FA))
FX = np.cross(FY, FA)

# the way that a petal points, the half width, how long, how far behind, and how far round the dark part goes
PETALS = ((0.44, 0.72, 1095, -190, 0.0), (-0.44, 0.72, 1095, -270, 0.0),
          (1.46, 0.74, 1060, -60, 0.56), (-1.46, 0.74, 1060, -100, 0.56),
          (math.pi, 1.04, 1060, 50, 0.62))


def pansy(w, c, fa, fy, k, upper, face, dark, leaf_, big=True):
    fx = np.cross(fy, fa)
    fl = 440 if big else 560
    lim = lambda p: fl < np.linalg.norm(p) < 1116
    part = w.part
    for q, (a0, half, R, back, mark) in enumerate(PETALS):
        def f(v, t):
            # a fan that starts narrow and opens wide, with a round, ruffled edge
            a = a0 + half * v * (0.62 + 0.38 * t)
            edge = 1 - 0.17 * abs(v) ** 2.6 - (0.07 * (1 - min(1, abs(v) / 0.16)) if q == 4 else 0)
            r = 442 + (R * edge - 442) * t
            h = back + 60 * t * t + 30 * math.sin(7 * v + 1.7 * q) * t ** 3 - 70 * abs(v) ** 2 * t
            return c + ((fx * math.sin(a) + fy * math.cos(a)) * r + fa * h) * k
        nu, nt = (25, 17) if big else (8, 6)
        if q == 4 and big:
            nu = 33
        def dom(i, j, mark=mark, nu=nu, nt=nt, q=q):
            v, t = -1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1)
            if mark and t < mark * (1 - 0.55 * abs(v) ** 1.7):
                return dark
            return upper if q < 2 else face
        w.part = part + (" brows" if q < 2 else " face")
        T.sheet(w, f, np.linspace(-1, 1, nu), np.linspace(0, 1, nt), dom if mark else (upper if q < 2 else face), thick=12 if big else 11,
                skip=lambda i, j, f=f, nu=nu, nt=nt: not lim(f(-1 + 2 * (i + 0.5) / (nu - 1), (j + 0.5) / (nt - 1))) or not clear(f(0, (j + 0.5) / (nt - 1)), 150))
        if big and mark:                                        # whiskers, which all point at one place
            w.part = part + " whiskers"
            m = 9 if q == 4 else 5
            for i in range(m):
                v = (-1 + 2 * (i + 0.5) / m) * 0.80
                end = mark * (1.30 - 0.5 * abs(v)) + 0.05 * (-1) ** i
                pts = [f(v, t) + fa * 27 for t in np.linspace(0.02, end, 18)]
                pts = [p for p in W.resample(pts, 36) if np.linalg.norm(p) > 455]
                if len(pts) > 2:
                    w.rod(pts, 17, 12, 35, face, taper=lambda t: 1 - 0.55 * t)
    w.part = part


def build(w):
    leaf_, dark, face = W.TEAMS
    w.part = "great"
    pansy(w, U * 0, FA, FY, 1.0, dark, face, dark, leaf_)
    w.part = "sepals"
    for q in range(5):
        a = math.tau * q / 5
        d = FX * math.sin(a) + FY * math.cos(a)
        T.leaf(w, d * 330 - FA * 470, W.unit(d - 0.10 * FA), -FA, 420, 150, leaf_, fold=0.2, thick=11)
    w.part = "stalk"                                            # it comes up behind and bends over, like a lamp in the street
    b = P(60, land(60, -640), -640)
    pts = [b, P(60, -330, -860), P(40, 60, -900), P(20, 210, -760), -FA * 500 + U * 130]
    w.rod([p for p in W.resample(pts, 36) if np.linalg.norm(p) < 1112], 46, 42, 35, leaf_)
    w.part = "bed"                                              # they have turned round as well
    for q in range(24):
        a = 2.39996 * q + 0.3
        r = 400 + 520 * math.sqrt((q + 0.5) / 24)
        s, g = r * math.cos(a), r * math.sin(a)
        k = 0.125 + 0.025 * math.sin(3 * q)
        b = P(s, land(s, g), g)
        h = 150 + 50 * math.sin(2 * q)
        c = b + U * h
        if not clear(c, 300) or not 740 < np.linalg.norm(c) < 985:
            continue
        eye = P(-160, 120, 1125)
        fa = W.unit(W.unit(eye - c) + 0.25 * U)
        fy = W.unit(U - fa * (fa @ U))
        w.rod(list(W.resample([b + U * 6, b + U * h * 0.7 - fa * 50, c + U * 16 - fa * 74, c - fa * 58], 26)), 14, 13, 25, leaf_)
        pansy(w, c, fa, fy, k, dark if q % 2 else face, face if q % 2 else dark, dark if q % 2 else face, leaf_, big=False)
        for m in range(2):
            o = P(math.cos(3 * m + q), 0.25, math.sin(3 * m + q))
            T.leaf(w, b + U * 26 + W.unit(o) * 20, W.unit(o), U, 130, 60, leaf_, fold=0.15, thick=11)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not (math.hypot(foot @ S, foot @ G) < 960 or foot @ G > 200):
            tree(w, foot, 980, 48, leaf_, leaf_, q, n=16, L=185)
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
    "whole": {"pos": P(-160, 120, 1125).tolist(), "target": P(0, 10, 0).tolist(), "fov": 122},
    "above": {"pos": P(420, 760, 760).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "side": {"pos": P(1060, 200, 460).tolist(), "target": P(0, 0, 0).tolist(), "fov": 120},
    "low": {"pos": P(-420, -350, 1000).tolist(), "target": P(0, 20, 0).tolist(), "fov": 120},
}
PARTS = {"nucleus": "Neutralexpression", "membrane": "Lace", "cytoplasm": ("Daisychain", "layers"), "sky": "Settled"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"), ("Beetle", "Time"), ("Hornet", "Charge"))]
HIVES = []
