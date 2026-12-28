"""A goshawk going between two trees with one wing up and one wing down, because it doesn't fit the other way.

The core is in the gap too.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goshawkgap"
SEED = 1437
NAME = "It Measured That on the Way In"
DESCRIPTION = "The gap's got to be about eight inches. The goshawk's a yard and a bit across. It's doing forty miles an hour, in a wood, after a pigeon, and what it does is go sideways. It puts one wing at the sky and one at the ground and it's through, and then it's flat again, and it's all taken about as long as saying the word pigeon. They've got a special eyebrow for it. It keeps the twigs out and it makes them look as if you've parked across their drive. The eyes go orange, and then red as it gets older and crosser. The pigeon went round. It took the long way, by the path, and it's going to be so surprised."
SUBJECT = "A goshawk flying sideways through a gap between two trees."
PARTS = {"nucleus": "Holdmyscarf", "membrane": "Lasttoleave", "cytoplasm": ("Pinewood", "even"), "sky": "Couldifitried"}
ORIGIN = {
    "maker": "living goshawks, and a living wood close enough to need them",
    "today": "a bird that's too wide and goes anyway",
    "needs": "a wood at forty miles an hour",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BARRED, BARK, GOSHAWK = W.TEAMS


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


def goshawk(w):
    """Its back to the left, its front to us, and its wings bent right round the core."""
    b = at(610, 60, 90)
    for m in (-1, 1):
        n = 15
        for q in range(n):                                                 # long feathers off a bent arm
            t = q / (n - 1); a = 0.10 * m + m * (0.22 + 1.42 * t); r0 = 640 + 30 * math.sin(math.pi * t); root = ring(a, r0, 80); d = W.unit(ring(a, 1) * (1.0 - 0.15 * t) + ring(a + m * math.pi / 2, 1) * (0.15 + 0.95 * t * t)); L = 12 + round(5 * math.sin(math.pi * min(1, 0.2 + 0.7 * t))); V = [v for v in [root + d * (18 + 24 * i) + Z * 4 * (q % 2) for i in range(L)] if np.linalg.norm(v) < 1128]; w.part = "feather"
            w.rod(V, 62, 13, 24, lambda i, *_, N=len(V): W.BLUE if i == N - 1 else BARRED if i % 4 == 3 else GOSHAWK, normal=Z, taper=lambda t: 0.75 + 0.42 * math.sin(math.pi * min(1, t + 0.1)))
        A = curve([b + at(0, 60 * m, 10), ring(0.42 * m, 650, 110), ring(0.95 * m, 640, 110), ring(1.45 * m, 640, 100), ring(1.72 * m, 650, 90)], 590, 760, 23); tube_(w, A, [(0, 84), (0.4, 62), (1, 30)], "arm", 27, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else GOSHAWK, Z)
    for i, d in enumerate(W.fibonacci(230)):                               # barred across the chest
        d = at(*d); p = at(700, 0, 70) + X * (d @ X) * 215 + Y * (d @ Y) * 128 + Z * (d @ Z) * 130; w.part = "body"; w.plate(hold(p, 474, 1130), W.unit(X * (d @ X) / 215 + Y * (d @ Y) / 128 + Z * (d @ Z) / 130), Y if abs(d @ Y) < 0.9 else X, (31, 15, 31), BARRED if int((d @ X + 1) * 5.5) % 2 and d @ Z > -0.2 else GOSHAWK)
    c = at(560, 20, 300); f = W.unit(at(-0.42, -0.10, 0.90)); s = Y; u = W.unit(np.cross(f, s)); u = u if u @ X > 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (82, 84, 92), 96, (27, 16, 27), lambda i, d: BARRED if d[1] < -0.35 else W.BLUE if i % 12 == 0 else GOSHAWK)
    w.part = "beak"; w.rod([hold(c + f * (88 + 17 * i) - u * (12 + 3.5 * i * i), 474, 1145) for i in range(4)], 34, 36, 17, lambda i, *_: W.BLUE if i == 3 else BARK, taper=lambda t: 1.3 - 0.8 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.62 + u * 0.18 + f * 0.75) * 94; d = W.unit(e - c); w.part = "eye"; w.plate(hold(e, 474, 1145), d, u, (34, 22, 34), BARRED); w.plate(hold(e + d * 18, 474, 1145), d, u, (17, 17, 17), BARK); w.part = "eyebrow"; w.rod([hold(e + d * 10 + u * (25 + 4 * i) + s * m * (13 * i - 13), 474, 1145) for i in range(4)], 14, 24, 14, W.BLUE)
        leg_(w, [at(560, 70 * m, 190), at(440, 110 * m, 330), at(330, 100 * m, 440)], [(0, 46), (0.5, 30), (1, 22)], "leg", GOSHAWK, BARRED, 23, 13)
    for q in range(-3, 4):
        d = W.unit(at(1, 0.13 * q, -0.05)); w.part = "tail"; V = [v for v in [at(860, 13 * q, 60) + d * 23 * i for i in range(12)] if np.linalg.norm(v) < 1125]; w.rod(V, 42, 13, 23, lambda i, *_, N=len(V): W.BLUE if i == N - 1 else BARRED if i % 4 in (1, 2) else GOSHAWK, normal=Z)


def wood(w):
    for x0, z0, r in ((-560, 130, 112), (940, -260, 88), (-930, -130, 84), (-300, -760, 92), (330, -820, 86), (640, -700, 74), (-700, -640, 84), (0, -960, 80)):
        V = [at(x0 + 22 * math.sin(0.16 * i + x0), -1090 + 25 * i, z0) for i in range(89)]; V = [v for v in V if 474 + r * 0.8 < np.linalg.norm(v) < 1118 - r * 0.45]; parts = []; cur = []
        for v in V:
            if cur and np.linalg.norm(v - cur[-1]) > 40:
                parts.append(cur); cur = []
            cur.append(v)
        for g in parts + [cur]:
            if len(g) > 2:
                tube_(w, np.array(g), [(0, r), (1, r * 0.9)], "trunk", 32, 5, lambda t, f, i, q: W.BLUE if (i + 3 * q) % 13 == 0 else BARK, Z)
    for q in range(34):                                                    # twigs in the way
        a = q * W.GOLDEN; h = -620 + 1300 * ((q * 0.7549) % 1); b = at(880 * math.cos(a), h, -300 - 520 * abs(math.sin(a))); d = W.unit(at(math.cos(2 * q), 0.5, math.sin(3 * q))); w.part = "twig"; V = [v for v in [b + d * 25 * i for i in range(9)] if 480 < np.linalg.norm(v) < 1105]
        if len(V) > 3:
            w.rod(V, 16, 16, 25, lambda i, *_: BARK, taper=lambda t: 1.3 - 0.7 * t)
        for v in V[3::2]:
            for m in (-1, 1):
                p = v + W.unit(np.cross(d, at(0.2, 0.3, 0.9))) * m * 38
                if 480 < np.linalg.norm(p) < 1108:
                    w.part = "leaf"; w.plate(p, W.unit(Z + d * 0.3), d, (34, 12, 48), W.BLUE if q % 5 == 0 else BARRED)
    for i in range(150):
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 150); p = at(r * math.cos(a), -800 - 0.00016 * r * r, r * math.sin(a)); w.part = "floor"
        if np.linalg.norm(p) < 1105:
            w.plate(p, Y, ring(0.7 * i, 1) * 0 + X, (76, 8, 62), W.BLUE if i % 8 == 0 else BARK)


def build(w):
    goshawk(w)
    wood(w)
    B.first(w, "eye", "eyebrow", "beak", "head", "leg", "arm", "feather", "tail", "body", "leaf", "trunk", "twig", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 40, 1090).tolist(), "target": at(560, 20, 300).tolist(), "fov": 64},
    "wing": {"pos": at(460, 640, 860).tolist(), "target": at(300, 680, 80).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hobby", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Mouse", "Space"))]
HIVES = []
