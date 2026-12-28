"""An armadillo lizard rolled round the core with its own tail held in its teeth, all plates and points.

It does this when it is frightened. It cannot be swallowed like that. It also cannot go anywhere.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "girdled"
SEED = 479
NAME = "Hold That Thought"
DESCRIPTION = "A small armoured lizard has curled into a ring round the core and taken hold of its own tail. Fly right round the inside where it is soft, or outside over the rows of spikes, and out through its folded legs into the cracks in the rock."
PARTS = {"nucleus": "Shortarms", "membrane": "Dragonhoard", "cytoplasm": ("Mirage", "layers"), "sky": "Glasshouse"}
ORIGIN = {
    "maker": "a living lizard, surprised on a warm rock",
    "today": "a creature is the same shape to whatever attacks it, from any side",
    "needs": "a creature that makes a ring of itself: a closed loop of armour that can be rolled along and flown through, and that opens again when it is left alone",
}
Y = W.unit(np.array([0.06, 0.99, -0.10]))
Z = W.unit(np.array([0.70, 0.0, 0.71]) - Y * (np.array([0.70, 0.0, 0.71]) @ Y))        # the open side
X = np.cross(Y, Z)
ARMOUR, BELLY, ROCK = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
JOIN = 0.62                                                                  # where the mouth is, round the ring from the right


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def ring(q, r=790.0, z=0.0):
    """Round the ring from the mouth; q = 0 at the lips, growing back along the body."""
    a = JOIN + q
    return X * math.cos(a) * r + Y * math.sin(a) * r + Z * z


def lizard(w):
    q0, q1 = 0.40, 2 * math.pi + 0.15
    n = 58
    prof = [(0, 150), (0.05, 138), (0.13, 196), (0.30, 232), (0.48, 210), (0.60, 138), (0.80, 92), (1, 44)]
    R = lambda s: float(np.interp(s, [a for a, _ in prof], [b for _, b in prof]))
    zz = lambda s: 55 * math.sin(2 * math.pi * s) + (70 * max(0, s - 0.86) / 0.14)
    for i in range(n):
        s = (i + 0.5) / n
        q = q0 + (q1 - q0) * s
        c = ring(q, 790 + 20 * math.sin(3 * q), zz(s))
        g = W.unit(ring(q + 0.01, 790) - ring(q - 0.01, 790))
        e = W.unit(ring(q))
        r = R(s)
        m = max(8, int(2 * math.pi * r / 58))
        long_ = 790 * (q1 - q0) / n
        for k in range(m):
            f = 2 * math.pi * (k + 0.5 * (i % 2)) / m
            d = e * math.cos(f) + Z * math.sin(f)
            under = math.cos(f) < -0.35 and 0.13 < s < 0.62                          # the soft side, turned in
            p = c + d * r * (1 if not under else 0.92)
            if not 480 < np.linalg.norm(p) < 1130:
                continue
            w.part = "belly" if under else "tail" if s > 0.66 else "scale"
            w.plate(p, W.unit(d - g * (0.05 if under else 0.30)), g, (2 * math.pi * r / m * 0.90, 14 if under else 18, long_ * (0.94 if under else 1.05)), BELLY if under or s > 0.66 else ARMOUR)
            if not under:                                                    # one spike to a scale, pointing back
                w.part = "spike"
                L = (74 if s < 0.6 else 88) * (0.75 + 0.25 * math.cos(f))
                b = W.unit(d * 0.75 + g * 0.75)
                P = [p + d * 12 + b * t for t in (4, L * 0.5, L)]
                if np.linalg.norm(P[-1]) < 1150:
                    w.rod(P, 24, 18, L / 2 * 0.94, W.BLUE, normal=np.cross(d, g), taper=lambda u: 1.25 - 0.95 * u)
        if i % 12 == 5:
            w.sow(c + e * (r + 90), e, W.CLIMB)
    # the head: two jaws, shut on the tail
    for m, thick in ((1, 1.0), (-1, 0.62)):                                  # upper (outside) and lower
        for i in range(9):
            q = 0.42 - 0.052 * i
            c = ring(q, 790 + m * (34 + 60 * i / 8), 20 + 40 * (i / 8))
            g = W.unit(ring(q - 0.01) - ring(q + 0.01))
            e = W.unit(ring(q))
            half = (212 - 11 * i) * (1 if i < 7 else 0.82)
            for k in range(7):
                f = (k - 3) / 3 * 1.45
                d = e * m * math.cos(f) + Z * math.sin(f)
                p = c + e * m * math.cos(f) * 172 * thick * (1 - 0.062 * i) + Z * math.sin(f) * half
                w.part = "head"
                w.plate(p, d, g, (half * 0.42, 19, 38), W.BLUE if i == 8 else ARMOUR)
        w.part = "tooth"
        for i in range(2, 9):
            q = 0.42 - 0.052 * i
            for h in (-1, 1):
                p = ring(q, 790 + m * (20 + 58 * i / 8), 20 + 40 * i / 8 + h * (196 - 11 * i))
                w.plate(p, Z * h, W.unit(ring(q)), (24, 15, 30), W.BLUE)
    for h in (-1, 1):
        q = 0.27
        c = ring(q, 790 + 128, 24) + Z * h * 158
        o = W.unit(Z * h + W.unit(ring(q)) * 0.35)
        w.part = "eye"
        w.plate(c + o * 30, o, W.unit(ring(q)), (50, 16, 50), BELLY)
        for i, r in enumerate((50, 80)):
            w.ring(c + o * (20 - 13 * i), o, r, 20, 17, (10, 14)[i], (W.BLUE, ARMOUR)[i], face="axis")
        w.part = "crest"                                                    # the crown of thorns at the back of the head
        for j in range(4):
            f = h * (0.25 + 0.42 * j)
            d = W.unit(ring(0.46)) * math.cos(f) + Z * math.sin(f)
            p = ring(0.45, 790, 10) + d * 196
            b = W.unit(d * 0.7 + W.unit(ring(0.5) - ring(0.4)))
            w.rod([hold(p + b * t, 480, 1165) for t in (6, 56, 106, 150)], 44, 28, 48, ARMOUR, normal=np.cross(d, b), taper=lambda u: 1.3 - 0.95 * u)
    # legs, folded flat against it
    for s, h, way in ((0.16, 1, 1), (0.16, -1, 1), (0.47, 1, -1), (0.47, -1, -1)):
        q = q0 + (q1 - q0) * s
        a = ring(q, 790, h * 150)
        kn = ring(q + way * 0.20, 850, h * 330)
        ft = ring(q + way * 0.40, 760, h * 300)
        leg = B.Body(B.path(np.array([hold(p, 520, 1080) for p in B.bezier([a, kn, kn, ft], 24)])), [(0, 78), (0.5, 56), (1, 38)])
        w.part = "leg"
        B.tufts(w, leg, 12, 34, lambda s_, f, i, j: W.BLUE if (i + j) % 6 == 0 else ARMOUR, along=1, out=0.12, long=1.3, thick=15, seed=int(s * 100) + h)
        w.part = "toe"
        g = W.unit(ft - kn)
        o = W.unit(ft)
        x = np.cross(o, g)
        for j in range(5):
            b = (j - 2) * 0.36
            d = W.unit(g * math.cos(b) + x * math.sin(b))
            w.rod([hold(ft + d * t, 480, 1130) for t in (16, 48, 80, 108)], 18, 19, 31, BELLY, normal=o, taper=lambda u: 1.2 - 0.7 * u)


def rock(w):
    """Slabs, split along straight lines, with room between them to squeeze into."""
    rm = D.Room(w)
    seeds = [W.unit(d + 0.16 * np.array([math.sin(5 * i), math.cos(3 * i), math.sin(7 * i)])) for i, d in enumerate(W.fibonacci(46))]
    S = np.array(seeds)
    w.part = "rock"
    n = 0
    for d in W.fibonacci(5200):
        if d @ W.unit(-Y * 0.75 - Z * 0.66) < 0.32:
            continue
        c = np.sort(S @ d)[::-1]
        if c[0] - c[1] < 0.022:
            continue
        j = int(np.argmax(S @ d))
        nrm = W.unit(S[j] + 0.22 * np.array([math.sin(j * 2.1), math.cos(j * 1.3), math.sin(j * 3.7)]))      # each slab is flat
        depth = (1096 - 34 * (j % 3)) * (S[j] @ nrm) / max(0.3, d @ nrm)
        p = d * min(1142, max(960, depth))
        if not rm.free(p, 22, 3):
            continue
        g = W.unit(X - nrm * (X @ nrm))
        w.plate(p, -nrm, g, (46, 18, 46), W.BLUE if j % 6 == 0 else ROCK)
        if n % 80 == 0:
            w.sow(p - d * 26, -d, W.CLIMB)
        n += 1


def build(w):
    lizard(w)
    rock(w)
    B.first(w, "eye", "tooth", "crest", "toe", "head", "leg", "tail", "scale", "spike", "belly")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 30, 1150).tolist(), "target": at(0, 10, 0).tolist(), "fov": 108},
    "mouth": {"pos": at(560, 330, 900).tolist(), "target": at(640, 440, 40).tolist(), "fov": 92},
    "over": {"pos": at(-900, 640, 420).tolist(), "target": at(-120, 60, -60).tolist(), "fov": 104},
    "cracks": {"pos": at(330, -260, 960).tolist(), "target": at(-100, -640, -260).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Lithops", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "RockTripe", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "DesertRose", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weevil", "Mass"), ("Gecko", "Time"), ("Scarab", "Space"), ("AntLion", "Charge"))]
HIVES = []
