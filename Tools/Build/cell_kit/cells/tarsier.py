"""A tarsier on a bamboo with the core in both hands. Each of its eyes is as big as its brain.

It cannot move them. If it wants to look at something else it has to turn its whole head, and it does not want to.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "tarsier"
SEED = 499
NAME = "Up All Night"
DESCRIPTION = "A tarsier has the core in its long fingers and is looking at it with both enormous eyes. Fly in under its chin, through the fingers, up between the eyes to the ears, and away through the bamboo."
PARTS = {"nucleus": "Donotlook", "membrane": "Somebodythere", "cytoplasm": ("Tracks", "even"), "sky": "Peacocks"}
ORIGIN = {
    "maker": "a living tarsier, at about three in the morning",
    "today": "every creature sees as well as every other, by day and by night",
    "needs": "a night hunter: a creature that sees a long way when the cell is dark, turns its whole head to look, and jumps from stem to stem without ever touching the ground",
}
Y = W.unit(np.array([0.08, 0.99, -0.12]))
Z = W.unit(np.array([0.94, 0.0, 0.34]) - Y * (np.array([0.94, 0.0, 0.34]) @ Y))
X = np.cross(Y, Z)
FUR, EYE, CANE = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tarsier(w):
    c = at(0, 770, 30)
    f_ = W.unit(Z * 0.95 - Y * 0.30)                                        # where it is looking
    u_ = W.unit(Y - f_ * (Y @ f_))
    for m in (-1, 1):
        o = W.unit(f_ + X * m * 0.30)
        e = c + X * m * 128 + f_ * 176 + u_ * 14
        for i, (r, lift, team, wd) in enumerate(((22, 40, W.BLUE, 20), (54, 34, W.BLUE, 27), (84, 20, EYE, 32), (112, 2, EYE, 32), (138, -22, FUR, 26))):
            w.part = "pupil" if i < 2 else "iris" if i < 4 else "lid"
            if i == 0:
                w.plate(e + o * lift, o, u_, (34, 14, 34), team)
            else:
                w.ring(e + o * lift, o, r, 27, 28 if 1 < i < 4 else 15, int(2 * math.pi * r / wd), team, face="axis")
        # the ear: a thin dish, ribbed, turned forward
        base = c + X * m * 205 + u_ * 120 - f_ * 20
        ax = W.unit(X * m * 0.72 + u_ * 0.70)
        o = W.unit(f_ * 0.9 + X * m * 0.35)
        side = W.unit(np.cross(o, ax))
        for j in range(7):
            a = (j - 3) * 0.34
            d = W.unit(ax * math.cos(a) + side * math.sin(a) + o * 0.10 * abs(j - 3))
            L = 212 * math.cos(a * 0.62)
            w.part = "ear"
            w.rod([hold(base + d * (34 + L * t) + o * 40 * t * t, 480, 1160) for t in np.linspace(0, 1, 6)], 40, 13, L / 5 * 0.94, W.BLUE if j == 3 else FUR, normal=o, taper=lambda u: 0.45 + 0.75 * math.sin(math.pi * min(1, u * 0.8 + 0.08)))
    w.part = "nose"
    n0 = c + f_ * 214 - u_ * 66
    for m in (-1, 1):
        w.plate(n0 + X * m * 14, W.unit(f_ + X * m * 0.5), u_, (22, 16, 22), EYE)
    w.part = "mouth"                                                        # a very wide, very thin smile
    for j in range(13):
        a = (j - 6) * 0.155
        w.plate(c + (f_ * math.cos(a) + X * math.sin(a)) * 206 - u_ * (128 - 34 * abs(a) ** 1.5), W.unit(f_ * math.cos(a) + X * math.sin(a)), X * math.cos(a) - f_ * math.sin(a), (9, 14, 28), EYE)
    w.part = "face"
    for i, d in enumerate(W.fibonacci(330)):
        p = c + X * (d @ X) * 238 + u_ * (d @ u_) * 192 + f_ * (d @ f_) * 188
        if d @ f_ > 0.45 and abs(d @ u_) < 0.42 and abs(d @ X) > 0.12:
            continue
        if np.linalg.norm(p) < 486:
            continue
        g = W.unit(-f_ + d * (f_ @ d) + d * 0.1)
        w.plate(p + d * 6, W.unit(d - g * 0.25), g, (38, 11, 58), W.BLUE if i % 19 == 0 else FUR)
    trunk = B.Body(B.path(B.bezier([at(0, -520, -760), at(0, -120, -880), at(0, 330, -820), at(0, 650, -330)], 50)), [(0, 120), (0.3, 196), (0.7, 176), (1, 130)], [(0, 100), (0.3, 170), (0.7, 156), (1, 120)], back=-Z)
    limbs = []
    for m in (-1, 1):
        hand = at(m * 500, -70, 250)
        arm = B.Body(B.path(B.bezier([at(m * 150, 400, -640), at(m * 720, 330, -560), at(m * 760, -80, -120), hand], 44)), [(0, 74), (0.5, 52), (1, 38)])
        limbs.append((arm, 9))
        g0 = W.unit(W.unit(np.cross(hand, X * m)) * 0 + Z * 0.8 - X * m * 0.75)
        o = W.unit(hand)
        side = W.unit(np.cross(o, g0))
        for j in range(5):                                                  # the fingers, bent round the core, with a pad on each
            b = (j - 2) * 0.40
            P = []
            for e in np.linspace(0, 330 - 40 * abs(j - 2), 8):
                d = W.unit(g0 * math.cos(b) + side * math.sin(b))
                q = hand + d * e + side * (j - 2) * 12
                P.append(W.unit(q) * (548 - 0.16 * e))
            w.part = "finger"
            w.rod(W.resample(np.array(P), 38), 26, 31, 36, EYE, normal=W.unit)
            w.part = "pad"
            tip = P[-1]
            for r, L in ((11, 16), (27, 8)):
                w.ring(tip + W.unit(tip) * L, W.unit(tip), r, 17, 14, max(3, int(r / 4)), EYE, face="axis")
        knee, foot = at(m * 640, 60, -700), at(m * 105, -700, -700)
        leg = B.Body(B.path(B.bezier([at(m * 120, -300, -800), knee, at(m * 660, -420, -560), foot], 44)), [(0, 118), (0.4, 84), (1, 40)])
        limbs.append((leg, 21))
        for j in range(4):
            d = W.unit(-X * m * 0.5 + Z * 0.35 * (j - 1.5) - Y * 0.5)
            w.part = "toe"
            w.rod([hold(foot + d * e - Z * 0.0016 * e * e, 480, 1140) for e in (22, 62, 102, 140)], 24, 24, 38, EYE, normal=Z)
            w.part = "pad"
            w.ring(hold(foot + d * 166 - Z * 40, 480, 1140), Z, 20, 17, 14, 6, EYE, face="axis")
    w.part = "tail"
    T = B.bezier([at(0, -560, -800), at(0, -1080, -620), at(420, -1010, -60), at(560, -760, 380)], 60)
    T = np.array([hold(p, 480, 1110) for p in T])
    w.rod(W.resample(T, 36), 29, 29, 34, EYE, normal=X)
    tuft = B.Body(B.path(T[-18:]), [(0, 18), (0.5, 44), (1, 14)])
    w.part = "tuft"
    B.tufts(w, tuft, 7, 30, lambda *_: EYE, along=1, out=0.35, long=2.0, thick=26, seed=9)
    for arm, sd in limbs:
        w.part = "limb"
        B.tufts(w, arm, 16, 32, lambda s, f, i, q: W.BLUE if (3 * i + q) % 19 == 0 else FUR, along=1, out=0.12, long=1.6, thick=9, seed=sd)
    w.part = "coat"
    B.tufts(w, trunk, 20, 38, lambda s, f, i, q: W.BLUE if (3 * i + q) % 19 == 0 else FUR, along=-1, out=0.10, long=1.6, thick=9, seed=3)
    w.sow(at(0, 60, -1090), -Z, W.LEDGE)


def bamboo(w):
    """Canes as straight as they can grow, jointed, with the leaves all at the joints."""
    rm = D.Room(w)
    canes = [(0, -1010, 44)] + [(math.sin(a) * r, math.cos(a) * r, k) for a, r, k in (
        (0.62, 940, 30), (1.02, 1010, 36), (1.45, 930, 28), (1.90, 1030, 34), (-0.55, 985, 34), (-1.00, 930, 28), (-1.38, 1040, 36), (-1.86, 960, 30), (2.4, 1060, 26), (-2.35, 1055, 28), (2.95, 1080, 30))]
    for n, (x, z, r) in enumerate(canes):
        half = math.sqrt(max(0, 1150 ** 2 - x * x - z * z))
        ys = np.arange(-half, half, 36)
        for i, y in enumerate(ys):
            p = at(x, y, z)
            joint = i % 6 == 3
            if n and not rm.free(p, r + 10, 3):
                continue
            w.part = "joint" if joint else "cane"
            rr = r + (7 if joint else 0)
            m = 7 if r > 32 else 6
            w.ring(p, Y, rr, 32 if not joint else 22, 10, m, W.BLUE if joint else CANE)
            if joint and (i // 6 + n) % 2 == 0:
                for q in range(6):
                    b = 1.05 * q + n
                    d = W.unit(X * math.cos(b) + Z * math.sin(b) + Y * 0.45)
                    P = [p + d * (r + 14 + e) - Y * 0.0022 * e * e for e in np.linspace(0, 190, 6)]
                    if max(np.linalg.norm(q_) for q_ in P) > 1160 or min(np.linalg.norm(q_) for q_ in P) < 640:
                        continue
                    if not all(rm.free(q_, 24, 3) for q_ in P[1:]):
                        continue
                    w.part = "leaf"
                    w.rod(P, 30, 10, 36, CANE, normal=W.unit(np.cross(d, np.cross(Y, d))), taper=lambda u: 0.5 + 0.9 * math.sin(math.pi * min(1, 0.1 + 0.85 * u)))
                w.sow(p + W.unit(-p + Y * (p @ Y)) * 90, W.unit(-p), W.CLIMB)


def build(w):
    tarsier(w)
    bamboo(w)
    B.first(w, "pupil", "iris", "nose", "mouth", "pad", "lid", "finger", "toe", "ear", "tail", "tuft", "face", "limb", "coat")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 120, 1140).tolist(), "target": at(0, 130, 0).tolist(), "fov": 108},
    "eyes": {"pos": at(-240, 520, 960).tolist(), "target": at(0, 740, 60).tolist(), "fov": 86},
    "hands": {"pos": at(520, -230, 940).tolist(), "target": at(100, 40, -60).tolist(), "fov": 104},
    "back": {"pos": at(-480, 900, -420).tolist(), "target": at(60, 60, -300).tolist(), "fov": 108},
}
FLORA = [
    {"species": "JugVine", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bamboo", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Charge"), ("Cicada", "Space"), ("Gecko", "Mass"), ("Firefly", "Time"))]
HIVES = []
