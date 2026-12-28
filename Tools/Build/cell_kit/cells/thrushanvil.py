"""A song thrush standing over a stone with a snail in its beak, about to hit the stone with it, and the core is the stone.

It's always that stone.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "thrushanvil"
SEED = 1506
NAME = "It Has to Be That Stone"
DESCRIPTION = "There's a stone by the path with a mess round it. It's all broken snails, brown ones, yellow ones with a stripe on, hundreds, and there's plenty of other stones. You wait a bit. There's a thrush. It's got one by the edge of its house and it brings it along at a run, it goes past four perfectly good stones, and it gets up to that one and swings, tap, tap. It has a look at it. Then the other side. Tap. You can hear it from the kitchen, it's like somebody at a boiled egg. It wipes it on the grass before it eats it. It's got very good manners, apart from that. Nothing else has thought of it, the blackbird stands there, and when it's done the blackbird comes and takes it off it. It doesn't say anything. It goes and gets another one. It's got a lovely voice."
SUBJECT = "A song thrush breaking a snail on a stone anvil."
PARTS = {"nucleus": "Birdbath", "membrane": "Canyon", "cytoplasm": ("Sonata", "shell"), "sky": "Phonographs"}
ORIGIN = {
    "maker": "living thrushes, and one good stone",
    "today": "somebody with a system",
    "needs": "a garden path with a workshop on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNAIL, LEAF, THRUSH = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def songbird(w, K, radii, hc, hf, k, col, bill, tag="bird"):
    """a bird in profile: K its back to its neck, hc the head, hf where it looks"""
    P = curve([at(*p) for p in K], 560, 1000, 20); tube_(w, P, radii, tag, 30, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else col(t, f, i, q), Z)
    c = at(*hc); f = W.unit(at(*hf)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (k, k * 0.96, k * 1.08), 210, (k * 0.25, 15, k * 0.25), lambda i, d: W.BLUE if i % 14 == 0 else col(1, 0, 1, 1))
    for m in (-1, 1):
        e = c + W.unit(s * m + u * 0.30 + f * 0.40) * k * 1.04; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (38, 24, 38), bill); w.plate(hold(e + W.unit(e - c) * 20, 484, 1150), W.unit(e - c), u, (20, 17, 20), W.BLUE)
    return P, c, f, s, u


def thrush(w):
    col = lambda t, f, i, q: THRUSH if math.cos(f) < 0.25 else (SNAIL if (i * 2 + q * 3) % 5 == 0 else THRUSH)
    P, c, f, s, u = songbird(w, [(-600, 420, 0), (-360, 600, 0), (-40, 720, 0), (260, 740, 20), (450, 700, 60)], [(0, 84), (0.35, 190), (0.7, 196), (1, 118)], (600, 690, 130), (0.72, -0.62, 0.32), 128, col, SNAIL)
    for q in (-1, 1):
        w.part = "bill"; w.rod([hold(c + f * (126 + 20 * i) + u * q * (15 + 4 * i * (1 if q < 0 else 0.5)), 484, 1150) for i in range(7)], 34, 24, 20, lambda i, *_: W.BLUE if i == 6 else SNAIL, normal=u, taper=lambda t: 1.2 - 0.6 * t)
    h = c + f * 330 - Y * 34; g = W.unit(np.cross(Z, f))                    # tap, tap
    for k in range(64):
        t = k / 63; b = t * 5.0 * math.pi; rr = 128 * (1 - 0.88 * t); o = X * math.cos(b) + Y * math.sin(b); v = h + o * rr + Z * (20 + 66 * t); w.part = "snail"
        if 484 < np.linalg.norm(v) < 1150:
            w.plate(v, W.unit(o * (1 - 0.5 * t) + Z * (0.4 + t)), -X * math.sin(b) + Y * math.cos(b), (max(18, 58 * (1 - 0.6 * t)), 34, max(16, rr * 5 * math.pi / 63)), W.BLUE if k % 6 == 5 else SNAIL)
    for m in (-1, 1):                                                      # wings, folded
        for i in range(13):
            for j in range(5):
                v = at(230 - 52 * i, 730 - 5 * i - 1.3 * i * i + 44 * (2 - j) * (1 - i / 17), m * (188 - 7 * abs(j - 2) - 5 * i)); w.part = "wing"
                if 484 < np.linalg.norm(v) < 1130:
                    w.plate(v, W.unit(Z * m + Y * 0.2), X, (39 * (1 - i / 20), 18, 47), W.BLUE if i % 4 == 3 else THRUSH)
        L = curve([at(-60, 540, 90 * m), at(-330, 420, 170 * m), at(-480, 120, 200 * m), at(-560, -330, 210 * m)] if m > 0 else [at(60, 540, 90 * m), at(300, 430, 200 * m), at(470, 120, 260 * m), at(500, -330, 260 * m)], 500, 720, 20); w.part = "leg"; w.rod(list(L), 46, 46, 20, lambda i, *_: W.BLUE if i % 6 == 5 else SNAIL, taper=lambda t: 1.4 - 0.4 * t); e = L[-1]
        for a in (-0.5, 0, 0.5, math.pi):
            d = at(math.cos(a), -0.05, math.sin(a)); w.part = "toe"; w.rod([hold(e + d * (16 + 20 * i), 484, 1100) for i in range(6 if a < 3 else 4)], 28, 26, 20, lambda i, *_: W.BLUE if i == 3 else SNAIL)
    for j in range(-2, 3):
        d = W.unit(at(-1, -0.42, 0.07 * j)); w.part = "tail"; w.rod([v for v in [P[0] + Z * 34 * j + d * (40 + 23 * i) for i in range(15)] if np.linalg.norm(v) < 1120], 31, 16, 23, lambda i, *_: W.BLUE if i in (6, 12) else THRUSH, normal=Y)


def path(w):
    for i in range(420):
        a = i * W.GOLDEN; r = 52 * math.sqrt(i); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -560 - 0.00026 * r * r, z); w.part = "path"
        if 500 < np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Y + at(math.sin(3 * i), 0, math.cos(2 * i)) * 0.2), at(math.cos(3 * i), 0, math.sin(3 * i)), (74, 17, 56), W.BLUE if i % 9 == 0 else LEAF)
    for q in range(64):                                                    # hundreds
        a = q * W.GOLDEN; r = 470 + 380 * ((q * 0.7549) % 1) ** 1.3; k = 20 + 16 * ((q * 0.5698) % 1); c = at(r * math.cos(a), -500 - 0.00026 * r * r, 180 + r * math.sin(a) * 0.9); w.part = "bits"
        if 510 < np.linalg.norm(c) < 1080:
            for j in range(4 + q % 4):                                     # half a one each
                b = j * 0.8 + q; o = at(math.cos(b), 0.7 * math.sin(b), 0.6 * math.sin(b + q)); w.plate(c + o * k * 1.5, W.unit(o), W.unit(np.cross(o, at(0.2, 0.3, 0.9))), (k, 14, k * 1.1), W.BLUE if j == 2 else SNAIL)
    for x, z in ((760, -80), (-760, 200), (-600, -460)):                    # perfectly good stones
        w.part = "stone"; ball(w, at(x, -640, z), (X, Y, Z), (92, 60, 80), 60, (36, 18, 36), lambda i, d: LEAF)


def build(w):
    thrush(w)
    path(w)
    B.first(w, "eye", "bill", "snail", "head", "toe", "leg", "wing", "bird", "tail", "stone", "bits", "path")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(880, 660, 900).tolist(), "target": at(690, 570, 170).tolist(), "fov": 76},
    "bits": {"pos": at(-320, -260, 1130).tolist(), "target": at(-160, -540, 420).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Beetle", "Time"), ("Moth", "Charge"), ("Mouse", "Space"))]
HIVES = []
