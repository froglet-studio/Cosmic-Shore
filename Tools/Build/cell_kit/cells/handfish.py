"""A handfish walking over the core on its hands.

It can swim. It has tried it and it did not care for it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "handfish"
SEED = 1208
NAME = "It Would Rather Walk"
DESCRIPTION = "It is a fish, and it has fins, and at the end of each fin there is a hand. It goes about the bottom of one cold bay on them, slowly, with its elbows out, looking cross. There are not many left, so it takes care where it puts its fingers. The core was in the way and it has decided to go over the top. Come in between its two hands, round the core, up past its chin, over the sail on its head, and along its back to the tail, which it hardly ever uses."
PARTS = {"nucleus": "Everythingisfreshtoday", "membrane": "Kelp", "cytoplasm": ("Downscope", "even"), "sky": "Mindyourheads"}
ORIGIN = {
    "maker": "a living handfish on the floor of a cold bay",
    "today": "a creature swims or flies",
    "needs": "a creature that has a way to get about and prefers another",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, SPOT, SKIN = W.TEAMS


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


SPINE = [at(-420, 560, -860), at(-330, 660, -600), at(-160, 730, -300), at(0, 730, 0), at(40, 690, 260), at(50, 640, 440)]


def fish(w):
    P = curve(SPINE, 560, 1000, 38); b = B.path(P)
    r = [(0, 48), (0.2, 96), (0.5, 190), (0.78, 236), (0.92, 226), (1, 180)]

    def coat(s, f, i, q):
        x, y = s * 11, f * 1.9                                             # big round spots in rows
        c = (x - math.floor(x) - 0.5) ** 2 * 1.4 + (y + 0.5 * (math.floor(x) % 2) - math.floor(y + 0.5 * (math.floor(x) % 2)) - 0.5) ** 2
        return "body", SPOT if c < 0.12 and abs(f) < 2.3 else W.BLUE if i % 7 == 6 else SKIN
    skin(w, B.Body(b, r, r, back=Y), len(P), 42, 20, coat)
    A = W.unit(P[-1] - P[-4]); S = W.unit(np.cross(Y, A)); V = np.cross(A, S); c = P[-1]
    w.part = "face"
    ball(w, c, (S, V, A), (196, 188, 96), 130, (44, 24, 44), lambda q, d: W.BLUE if q % 11 == 0 else SKIN, keep=lambda d: d[2] > 0.05)
    for k in (0, 1):                                                       # the mouth, turned down at both ends
        for q in range(-5, 6):
            x = q / 5; o = S * x * 172 + V * (-20 - 44 * k * (1 - 0.8 * x * x) - 74 * x * x)
            w.part = "lip"
            w.plate(hold(c + A * (150 - 74 * x * x) + o, 486, 1134), W.unit(A + S * x * 0.6), W.unit(S - V * x * 0.9), (34, 44, 33), SPOT)
    for t in (-1, 1):
        n_ = W.unit(S * t * 0.80 + V * 0.42 + A * 0.42); e = c + A * 24 + S * t * 150 + V * 132; u = W.unit(np.cross(n_, V)); v = np.cross(n_, u)
        w.part = "eye"
        for q in range(12):
            a = q / 12 * math.tau; o = u * math.cos(a) + v * math.sin(a)
            w.plate(hold(e + n_ * 34 + o * 66, 486, 1134), n_, o, (33, 32, 32), SPOT)
        w.plate(hold(e + n_ * 46, 486, 1134), n_, v, (70, 32, 70), W.BLUE)
    q0 = c - A * 90 + V * 190                                              # the lure, which has never worked
    w.part = "lure"
    L = [hold(q0 + V * 40 * i + A * 9 * i * i, 486, 1130) for i in range(6)]
    w.rod(L, 20, 20, 36, SKIN)
    ball(w, hold(L[-1] + V * 34, 486, 1090), (S, V, A), (42, 42, 42), 20, (28, 24, 28), SPOT)
    for lo, hi, top, n in ((0.60, 0.80, 250, 9), (0.12, 0.54, 170, 17)):   # a sail, and a long low one
        for i in range(n):
            s = lo + (hi - lo) * i / (n - 1); p = b(s); g = W.unit(b(min(1, s + 0.01)) - b(max(0, s - 0.01))); up = W.unit(Y - g * (Y @ g))
            ht = top * math.sin(math.pi * (0.16 + 0.76 * i / (n - 1))); rad = np.interp(s, [x[0] for x in r], [x[1] for x in r]); lean = W.unit(up - g * 0.35)
            for j in range(max(2, int(ht / 42))):
                w.part = "sail"
                w.plate(hold(p + up * (rad + 34) + lean * 42 * j, 486, 1132), W.unit(np.cross(g, lean)), lean, (34, 22, 38), SPOT if j == int(ht / 42) - 1 or i % 4 == 3 else W.BLUE if j == 0 else SKIN)
    g = W.unit(P[0] - P[3])                                                # tail
    for q in range(-3, 4):
        d = W.unit(g + Y * 0.42 * q)
        for j in range(5):
            w.part = "tail"
            w.plate(hold(P[0] + d * (46 + 40 * j), 500, 1130), W.unit(np.cross(g, Y)), d, (22 + 5 * j, 22, 36), SPOT if j == 3 else W.BLUE if j == 0 else SKIN)


def hands(w):
    for m in (-1, 1):                                                      # shoulder, elbow well out, and a hand laid on the core
        P = curve([at(m * 250, 640, 230), at(m * 520, 660, 260), at(m * 790, 460, 250), at(m * 760, 170, 360), at(m * 470, 30, 470)], 520, 1010, 34)
        r = [(0, 92), (0.5, 66), (0.85, 60), (1, 84)]
        skin(w, B.Body(B.path(P), r, r, back=Z), len(P), 34, 20, lambda s, f, i, q: ("arm", W.BLUE if i % 6 == 5 else SPOT if (i * 3 + q * 5) % 17 < 2 else SKIN))
        n = W.unit(at(m * 400, 10, 440)); t = n * 560; d0 = at(-m * 0.80, -0.55, 0.45); d0 = W.unit(d0 - n * (d0 @ n)); s_ = np.cross(n, d0)
        w.part = "palm"
        ball(w, t, (s_, n, d0), (112, 40, 104), 44, (40, 24, 40), SKIN, keep=lambda d: np.linalg.norm(t + s_ * d[0] * 112 + n * d[1] * 40 + d0 * d[2] * 104) > 480)
        for e in range(5):                                                 # five fingers, spread, following the round of the core
            a = (e - 2) * 0.42; d = d0 * math.cos(a) + s_ * math.sin(a)
            R = [(n * math.cos(x) + d * math.sin(x)) * 535 for x in np.linspace(0.24, 0.86 - 0.06 * abs(e - 2), 10)]
            w.part = "finger"
            w.rod(R, 46, 34, 33, lambda j, *_: W.BLUE if j == 2 else SPOT if j > 7 else SKIN)
    for m in (-1, 1):                                                      # the small back pair, on the floor
        P = curve([at(m * 170, 560, -470), at(m * 480, 380, -640), at(m * 560, -60, -640), at(m * 420, -520, -560), at(m * 380, -780, -470)], 560, 1010, 36)
        r = [(0, 74), (1, 50)]
        skin(w, B.Body(B.path(P), r, r, back=Z), len(P), 34, 20, lambda s, f, i, q: ("leg", W.BLUE if i % 6 == 5 else SPOT))
        for e in range(4):
            a = (e - 1.5) * 0.45
            w.part = "toe"
            w.rod([hold(P[-1] + at(math.sin(a), -0.45, math.cos(a)) * (60 + 34 * j), 560, 1060) for j in range(5)], 32, 28, 32, SPOT)


def bay(w):
    for q, d in enumerate(W.fibonacci(2500)):
        if d @ Y > -0.72 + 0.04 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        h = math.sin(11 * (d @ X) + 3 * (d @ Z))
        w.part = "sand"
        w.plate(d * (1092 + 20 * h), -d, W.unit(np.cross(d, at(0.3, 0, 1))), (60, 34, 60), W.BLUE if h > 0.86 else SAND)
    for q in range(5):                                                     # its eggs, wound round a stalk
        a = 2.3 + 0.30 * q; d = W.unit(at(math.sin(a) * 0.62, -0.80, math.cos(a) * 0.62)); b_ = d * 1060
        w.part = "stalk"
        R = [hold(b_ + at(12 * math.sin(i), 36 * i, 10 * math.cos(i)), 520, 1130) for i in range(8 + q % 3)]
        w.rod(R, 20, 20, 32, W.BLUE)
        w.part = "egg"
        for i in range(8):
            p = R[3 + i % (len(R) - 3)]; o = at(math.cos(i * 2.4), 0.2, math.sin(i * 2.4))
            ball(w, p + o * 46, (X, Y, Z), (24, 26, 24), 8, (22, 20, 22), SPOT)


def build(w):
    fish(w)
    hands(w)
    bay(w)
    B.first(w, "eye", "lip", "lure", "face", "finger", "palm", "sail", "tail", "arm", "toe", "leg", "body", "stalk", "egg", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 430, 1080).tolist(), "target": at(20, 560, 420).tolist(), "fov": 96},
    "hand": {"pos": at(60, -430, 1060).tolist(), "target": at(400, -330, 420).tolist(), "fov": 104},
    "behind": {"pos": at(-760, 500, -660).tolist(), "target": at(0, 240, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "Halimeda", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gurnard", "Mass"), ("Krill", "Charge"), ("Seahorse", "Time"), ("Octopus", "Space"))]
HIVES = []
