"""A sandgrouse father just back from the river, standing over the core with his front soaked, and three chicks who are drinking it.

The feathers were made for this and nothing else.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sandgrouse"
SEED = 1243
NAME = "He Has Brought It on His Front"
DESCRIPTION = "He sat down in a river twenty miles away and rocked about until his front was wet through, and then he flew home with it. The feathers on his chest are coiled like wool and hold more water than a sponge. The nest is a dent in the desert with no water in it at all, so the chicks come out from under a stone, and line up, and suck his feathers like calves. He does this every morning until they can fly. Come in low, along the line of chicks, up through the wet feathers with the core shining behind them, and out over his back."
PARTS = {"nucleus": "Onehumportwo", "membrane": "Canyon", "cytoplasm": ("Nesting", "even"), "sky": "Theycantseeme"}
ORIGIN = {
    "maker": "a living sandgrouse in a stony desert",
    "today": "a creature that is thirsty goes to the water",
    "needs": "a creature that goes and gets it, and wears it home",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, STONE, BIRD = W.TEAMS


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


def father(w):
    P = curve([at(-620, 330, -330), at(-330, 610, -170), at(40, 700, 0), at(390, 620, 170), at(560, 560, 330)], 560, 1060, 34); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 70), (0.3, 230), (0.62, 270), (0.88, 160), (1, 108)], [(0, 60), (0.3, 150), (0.62, 178), (0.88, 140), (1, 104)], back=Y), n, 42, 15, lambda s, f, i, q: ("body", W.BLUE if i % 6 == 5 or (i + 2 * q) % 9 == 0 else BIRD))
    c = at(620, 640, 460); f = W.unit(at(0.30, -0.34, 1.0)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (128, 122, 132), 170, (36, 18, 36), lambda q, d: W.BLUE if d[1] > 0.72 else BIRD, keep=lambda d: d[2] > -0.75)
    for m in (-1, 1):
        n_ = W.unit(f * 0.70 + s * m * 0.72 + u * 0.12); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); e = c + n_ * 124; w.part = "eye"
        w.plate(hold(e + n_ * 14, 470, 1130), n_, b_, (32, 30, 32), W.BLUE)
        for q in range(11):
            t = q / 11 * math.tau; g = a_ * math.cos(t) + b_ * math.sin(t); w.part = "eye ring"
            w.plate(hold(e + n_ * 9 + g * 46, 470, 1130), n_, W.unit(g), (27, 32, 24), STONE)
    w.part = "bill"
    w.rod([hold(c + f * (138 + 26 * j) - u * (14 + 5 * j * j), 470, 1130) for j in range(4)], 58, 46, 30, W.BLUE, taper=lambda t: 1.1 - 0.75 * t)
    for i in range(3):                                                     # collars: he has one of every colour
        k = int(n * (0.72 + 0.08 * i)); g = W.unit(P[k + 1] - P[k - 1]); s_ = W.unit(np.cross(Y, g)); v = np.cross(g, s_); r = (268, 232, 190)[i]; rv = (198, 180, 160)[i]
        for q in range(26):
            a = q / 26 * math.tau; o = s_ * math.sin(a) * r + v * math.cos(a) * rv; w.part = "collar"
            w.plate(hold(P[k] + o, 470, 1130), W.unit(s_ * math.sin(a) / r + v * math.cos(a) / rv), g, (46, 26, 34), (STONE, W.BLUE, STONE)[i])
    for m in (-1, 1):                                                      # wings, half shut, long in the hand
        for row in range(3):
            for j in range(9):
                t = j / 8; k = int(n * (0.78 - 0.42 * t - 0.05 * row)); g = W.unit(P[k + 1] - P[k - 1]); s_ = W.unit(np.cross(Y, g)) * m; o = W.unit(s_ * (0.92 - 0.12 * row) + Y * (0.42 + 0.30 * row))
                b = P[k] + s_ * (250 - 24 * row) * math.sin(math.pi * (0.2 + 0.6 * (1 - t))) ** 0.5 + Y * (40 + 54 * row); d = W.unit(-g + s_ * 0.18 - Y * 0.16); w.part = "wing"
                w.rod([hold(b + o * (20 + 6 * row) + d * 40 * i, 480, 1125) for i in range(4 + (row == 0) * 3)], 46, 14, 38, lambda i, *_, r=row: W.BLUE if i % 4 == 3 else BIRD, normal=o)
    for q in range(9):
        a = (q - 4) * 0.12; g = W.unit(W.unit(P[0] - P[3]) + W.unit(np.cross(Y, P[3] - P[0])) * a); w.part = "tail"
        w.rod([hold(P[0] + g * (20 + 40 * j), 480, 1125) for j in range(9 - abs(q - 4))], 34, 14, 38, lambda j, *_: W.BLUE if j % 4 == 3 else BIRD, normal=Y)
    for m in (-1, 1):                                                      # legs, in feather trousers to the toes
        Q = curve([at(-400, 520, m * 170), at(-600, 250, m * 230), at(-640, -160, m * 260), at(-600, -560, m * 250)], 500, 1080, 32); k = len(Q)
        skin(w, B.Body(B.path(Q), [(0, 96), (0.5, 62), (1, 40)], [(0, 96), (0.5, 62), (1, 40)], back=X), k, 32, 15, lambda s, f, i, q: ("leg", W.BLUE if i % 6 == 5 else BIRD))
        for d in (-0.6, 0, 0.6):
            w.part = "toe"
            w.rod([hold(Q[-1] + W.unit(X + Z * d) * (20 + 30 * j) - Y * (20 + 3 * j), 480, 1130) for j in range(5)], 40, 30, 28, lambda j, *_: W.BLUE if j == 4 else BIRD, normal=Y)


def front(w):
    """His wet front, in locks, hanging down round the core on every side with water at the end of each."""
    for ring, (h, m_, L) in enumerate(((0.80, 13, 12), (0.60, 20, 15), (0.38, 26, 15))):
        for q in range(m_):
            a = (q + 0.5 * (ring % 2)) / m_ * math.tau; r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); R = 470 + 58 * ring; T = []
            for j in range(L - (q * 5) % 4):
                th = math.acos(h) + 0.068 * j; e = at(math.sin(a + 0.03 * math.sin(j + q)) * math.sin(th), math.cos(th), math.cos(a + 0.03 * math.sin(j + q)) * math.sin(th)); T.append(e * (R + 9 * math.sin(0.9 * j + q)))
            w.part = "lock"
            w.rod(T, 58, 20, 34, lambda j, *_, n=len(T): W.BLUE if j >= n - 2 or j % 5 == 4 else WATER, normal=d, taper=lambda t: 1.15 - 0.75 * t)
            for j in range(3):                                             # drops, on their way
                p = T[-1] - Y * (62 + 78 * j + 13 * ((q * 7) % 5)); w.part = "drop"
                if 470 < np.linalg.norm(p) < 1100 and (q + j) % 2 == 0:
                    ball(w, p, (X, Y, Z), (17, 25, 17), 6, (18, 14, 22), WATER)


def chick(w, o, look, k, seed):
    f0 = W.unit(look - Y * (look @ Y)); s0 = np.cross(Y, f0); p = lambda x, y, z: o + (s0 * x + Y * y + f0 * z) * k
    w.part = "chick"
    ball(w, p(0, 118, -20), (s0, Y, f0), (104 * k, 96 * k, 128 * k), 110, (34, 22, 34), lambda q, d: W.BLUE if abs(abs(d[0]) - 0.35) < 0.09 and d[1] > 0 else BIRD, keep=lambda d: d[1] > -0.7)
    f = W.unit(look); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); c = p(0, 250, 74)
    ball(w, c, (s, u, f), (68 * k, 66 * k, 70 * k), 52, (30, 20, 30), lambda q, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > 0.2 else BIRD, keep=lambda d: d[2] > -0.85)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.86 + f * 0.5 + u * 0.2); w.part = "eye"
        w.plate(c + n_ * 74 * k, n_, u, (28, 26, 28), W.BLUE)
        w.part = "bill"
        w.rod([c + f * (76 + 23 * j) * k + u * m * (15 + 4 * j) * k for j in range(3)], 32 * k, 17 * k, 25 * k, WATER)
        w.part = "chick leg"
        w.rod([p(m * 42, 34 - 25 * j, 4) for j in range(3)], 22 * k, 22 * k, 25 * k, BIRD)


def desert(w):
    for q, d in enumerate(W.fibonacci(2900)):
        if d @ Y > -0.66 + 0.04 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "ground"
        w.plate(d * (1138 - 7 * (q % 3)), -d, W.unit(np.cross(d, X)), (54, 20, 54), W.BLUE if q % 9 == 0 else STONE)
    for q in range(24):
        a = q * W.GOLDEN; h = -0.72 - 0.25 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); R = 24 + 26 * ((q * 0.5698) % 1); w.part = "stone"
        u = W.unit(np.cross(d, X))
        ball(w, d * (1106 - R * 0.4), (u, -d, np.cross(u, -d)), (R * 1.5, R * 0.8, R), int(18 + R * 0.4), (32, 24, 32), lambda q_, d_: W.BLUE if q_ % 7 == 0 else STONE, keep=lambda d_: d_[1] > -0.4)


def build(w):
    father(w)
    front(w)
    for q, (x, y, z, k) in enumerate(((520, -620, 400, 1.35), (-330, -760, 470, 1.15), (130, -830, 420, 1.1), (640, -680, -60, 1.2))):
        o = at(x, y, z); chick(w, o, W.unit(at(-x * 0.9, 420, -z * 0.55 + 60)), k, q)
    desert(w)
    B.first(w, "eye", "bill", "eye ring", "head", "chick", "chick leg", "drop", "lock", "collar", "body", "leg", "toe", "wing", "tail", "stone", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "chicks": {"pos": at(-160, -560, 1110).tolist(), "target": at(20, -420, 420).tolist(), "fov": 96},
    "face": {"pos": at(760, 560, 1120).tolist(), "target": at(560, 560, 300).tolist(), "fov": 88},
    "side": {"pos": at(-1050, 120, 420).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "QuiverTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lithops", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Stapelia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "OldManCactus", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Jerboa", "Mass"), ("Solifuge", "Charge"), ("Fennec", "Time"), ("Dart", "Space"))]
HIVES = []
