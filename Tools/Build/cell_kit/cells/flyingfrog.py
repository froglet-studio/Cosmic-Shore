"""A flying frog seen from underneath, on its way between two trees.

It does not fly. It falls, with a great deal of foot.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flyingfrog"
SEED = 1141
NAME = "It Is Mostly Feet"
DESCRIPTION = "It lives at the top of the forest and has never liked the stairs. When it wants to be somewhere else it jumps, and opens all four of its feet, and each of them is the size of the rest of it. Then it steers with whichever one it likes. It has never been known to look down. The core is its stomach, and is having a lovely time. Fly in under a foot, between two toes, and round behind it to see where it is going."
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Nearlyhadit", "cytoplasm": ("Croaking", "streams"), "sky": "Reedtip"}
ORIGIN = {
    "maker": "a living flying frog in a rainforest",
    "today": "a creature with no wings stays up only while it is standing on something",
    "needs": "a creature that opens its feet and comes down as slowly as it likes",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FROG, SPOT, WEB = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b




def flat(x, y, dz=0.0):
    """The frog lies on a shallow bowl, and the core sits in the bowl."""
    r2 = x * x + y * y
    return at(x, y, -330 + 0.00030 * r2 + dz)


def body(w):
    for j, r in enumerate(range(20, 545, 42)):                            # its back, which is all you see round the core
        n = max(1, int(round(math.tau * r / 50)))
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau
            x, y = r * math.cos(a) * 0.92, r * math.sin(a) * 1.10
            p = at(x, y, -math.sqrt(max(520.0 ** 2 - r * r * 0.80, 150 ** 2)))
            if np.linalg.norm(p) < 455:
                p = W.unit(p) * 455
            w.part = "back"
            w.plate(p, W.unit(p), W.unit(at(math.cos(a), math.sin(a), 0.2)), (math.tau * r / n * 0.86, 11, 38), SPOT if (i * 5 + j * 3) % 11 == 0 else W.BLUE if j % 4 == 3 else FROG)


def head(w):
    c = at(0, 690, 0)
    for j in range(7):                                                     # chin up, looking where it is going
        t = j / 6
        hw = 236 * math.cos(t * 1.05) ** 0.8
        n = max(3, int(round(2 * hw / 46)))
        for q in range(n):
            v = (q + 0.5) / n * 2 - 1
            for u in (1, -1):
                w.part = "head"
                w.plate(c + at(v * hw, -96 + 42 * j, 0) + Z * (u * 86 * math.sqrt(max(0.05, 1 - v * v * 0.8)) * (1 - 0.35 * t) + 40), W.unit(Z * u + X * v * 0.55 + Y * 0.35 * t), Y, (2 * hw / n * 0.9, 11, 38), W.BLUE if (u > 0 and j == 4) else FROG)
    for i in range(25):                                                    # a smile that goes all the way round
        f = (i - 12) / 12
        w.part = "mouth"
        w.plate(c + at(248 * math.sin(f * 1.45), -70 + 246 * math.cos(f * 1.45), 78 - 50 * f * f), Z, at(math.cos(f * 1.45), -math.sin(f * 1.45), 0), (40, 34, 28), WEB)
    for m in (-1, 1):
        e = c + at(m * 216, 40, 60)
        fr = (Y, Z, X * m)
        w.part = "eye"
        ball(w, e, fr, (84, 84, 70), 60, (32, 20, 32), lambda q, d: SPOT, keep=lambda d: d[2] > -0.3)
        w.part = "pupil"
        w.plate(hold(e + W.unit(X * m * 0.8 + Z * 0.6) * 92, 480, 1136), W.unit(X * m * 0.8 + Z * 0.6), Y, (74, 22, 30), W.BLUE)


def limb(w, P, wrist, aim, toes, L, half, thick):
    R = W.resample(np.array([hold(p, 520, 1040) for p in B.bezier(P, 70)]), 40)
    b = B.Body(B.path(R), [(0, thick), (0.5, thick * 0.78), (1, thick * 0.52)], [(0, thick * 0.8), (0.5, thick * 0.7), (1, thick * 0.5)], back=Z)
    skin(w, b, len(R), 40, 9, lambda s, f, i, q: ("limb", W.BLUE if i % 4 == 3 else FROG))
    a0 = math.atan2(aim[1], aim[0])
    A = [a0 + half * (2 * k / (toes - 1) - 1) for k in range(toes)]
    n = int(L / 40)
    for k, a in enumerate(A):
        d = at(math.cos(a), math.sin(a), 0)
        LL = L * (1 - 0.13 * abs(2 * k / (toes - 1) - 1))
        pts = [wrist + d * t - Z * 0.00022 * t * t for t in np.arange(26, LL, 40)]
        w.part = "toe"
        w.rod([hold(p, 480, 1132) for p in pts], 34, 32, 38, lambda i, *_: W.BLUE if i % 4 == 3 else FROG, normal=Z, taper=lambda t: 1.25 - 0.4 * t)
        e = hold(pts[-1] + d * 40, 480, 1078)
        w.part = "pad"
        ball(w, e, (X, Y, Z), (42, 42, 26), 18, (32, 26, 32), lambda q, dd: SPOT)
        if k == toes - 1:
            continue
        a2 = A[k + 1]
        for i in range(1, n):                                              # the web, that hangs a little
            t = 26 + 40 * i
            if t > LL * 0.93:
                break
            gap = t * (a2 - a) - 44
            if gap < 14:
                continue
            m = max(1, int(round(gap / 46)))
            for q in range(m):
                f = (q + 0.5) / m
                sag = 1 - 0.14 * math.sin(math.pi * f) * (t / LL)
                aa = a + (22 / t) + (a2 - a - 44 / t) * f
                dd = at(math.cos(aa), math.sin(aa), 0)
                w.part = "web"
                w.plate(hold(wrist + dd * t * sag - Z * (0.00022 * t * t + 26 * math.sin(math.pi * f)), 480, 1130), W.unit(Z + dd * 0.15), dd, (gap / m * 0.9, 34, 36 * sag), W.BLUE if i % 4 == 0 else WEB)


def limbs(w):
    for m in (-1, 1):
        limb(w, [at(m * 330, 470, -80), at(m * 470, 420, 40), at(m * 530, 330, 110), at(m * 540, 280, 150)], at(m * 545, 285, 160), (m * 0.90, 0.44), 4, 560, 0.74, 100)
        limb(w, [at(m * 260, -470, -80), at(m * 560, -240, 40), at(m * 520, -330, 130), at(m * 360, -480, 150)], at(m * 355, -490, 160), (m * 0.56, -0.83), 5, 560, 0.80, 116)


def canopy(w):
    """What is under it, a long way down."""
    for i in range(46):
        a = i * W.GOLDEN; t = 0.62 * ((i * 0.7549) % 1)
        z = -(1 - t); r = math.sqrt(1 - z * z)
        d = at(r * math.cos(a), r * math.sin(a), z); c = d * 1080
        u = W.unit(np.cross(d, Y)); v = np.cross(d, u)
        for k in range(6):
            b_ = k / 6 * math.tau + i
            g = u * math.cos(b_) + v * math.sin(b_)
            for q in range(2):
                w.part = "tree"
                w.plate(hold(c + g * (24 + 42 * q) + d * (14 - 14 * q), 480, 1150), W.unit(d - g * 0.3), g, (46 - 8 * q, 10, 39), W.BLUE if q == 0 else SPOT)


def build(w):
    body(w)
    head(w)
    limbs(w)
    canopy(w)
    B.first(w, "pupil", "eye", "mouth", "head", "pad", "toe", "limb", "web", "back", "tree")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 900, 900).tolist(), "target": at(0, 700, 40).tolist(), "fov": 104},
    "foot": {"pos": at(760, -560, 1000).tolist(), "target": at(560, -620, 60).tolist(), "fov": 104},
    "above": {"pos": at(560, 860, -560).tolist(), "target": at(0, -80, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "NestFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bromeliad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Heliconia", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("FlyingFrog", "Mass"), ("Firefly", "Charge"), ("Mayfly", "Time"), ("Draco", "Space"))]
HIVES = []
