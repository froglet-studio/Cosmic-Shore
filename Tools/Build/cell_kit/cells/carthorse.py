"""A cart horse rolling on its back in a field on a Sunday, with the core up between its feet.

It weighs a ton and it has forgotten.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "carthorse"
SEED = 1360
NAME = "It Is His Day Off"
DESCRIPTION = "From Monday to Saturday he pulls things. He's very good at it, he leans, and it comes. He has got feet like dinner plates and a brass sun on his forehead and everybody says how steady he is. On Sunday they take it all off him, the collar and the straps and the brass, and they open the gate. He walks out. He walks round in a small circle, twice, and his knees go, and then down he goes, all of him, and the ground shakes, and there he is upside down, with his legs in the air, making a noise. He's grinning. There are daisies stuck to him. If you were passing you'd think that something terrible had happened."
SUBJECT = "A shire horse, a heavy draught horse, rolling on its back in a meadow on its day off."
PARTS = {"nucleus": "Notanotherstep", "membrane": "Hehasgotoff", "cytoplasm": ("Farriery", "even"), "sky": "Downabitleftabit"}
ORIGIN = {
    "maker": "living cart horses, and a field with the gate open",
    "today": "a very heavy creature being silly",
    "needs": "a field with something in it that has fallen over on purpose",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DAISY, FEATHER, HORSE = W.TEAMS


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


def horse(w):
    """Upside down: a back like a boat underneath, and four feet up round the core."""
    P = curve([at(-640, -520, -40), at(-420, -730, -30), at(-60, -790, -20), at(320, -760, 0), at(600, -640, 30), at(830, -460, 120), at(900, -250, 220)], 640, 960, 28); n = len(P); W_ = [(0, 170), (0.16, 228), (0.42, 226), (0.62, 222), (0.76, 172), (0.92, 126), (1, 112)]
    b = B.Body(B.path(P), W_, W_, back=-Y); skin(w, b, n, 45, 7, lambda t, f, i, q: ("horse", W.BLUE if (i * 5 + q * 3) % 17 == 0 or i % 9 == 8 else HORSE))
    H = curve([P[-1] + at(-6, 20, 20), at(965, 40, 300), at(900, 330, 330)], 640, 1050, 26); k = len(H); V = [(0, 116), (0.35, 160), (0.65, 108), (0.85, 84), (1, 104)]
    h = B.Body(B.path(H), [(t, r * 1.12) for t, r in V], V, back=Z); skin(w, h, k, 34, 9, lambda t, f, i, q: ("head", DAISY if abs(f) < 0.42 or i > k - 4 else W.BLUE if i % 5 == 4 else HORSE))
    g = W.unit(H[-1] - H[-3])
    for m in (-1, 1):
        e = h.at(0.40, 0.95 * m, 14); w.part = "eye"; w.plate(hold(e, 474, 1140), W.unit(e - H[int(k * 0.34)]), g, (46, 34, 46), W.BLUE); w.plate(hold(e + W.unit(e - H[int(k * 0.40)]) * 34, 474, 1140), W.unit(e - H[int(k * 0.40)]), g, (26, 26, 26), DAISY)
        for j in range(5):                                                 # all its teeth
            w.part = "tooth"; w.plate(hold(H[-1] + g * (30 + 24 * (m > 0)) + at(-48 + 24 * j, 0, 0) + np.cross(g, X) * 26 * m, 474, 1140), Z, g, (21, 26, 46), DAISY if j % 2 == 0 else W.BLUE)
        w.part = "ear"; w.rod([hold(h.at(0.10, 1.3 * m, 10) + W.unit(at(0.7, -0.5, 0.5 * m)) * 23 * i, 474, 1130) for i in range(6)], 44, 24, 22, lambda i, *_: W.BLUE if i == 3 else HORSE, taper=lambda t: 1.1 - 0.6 * t)
    L = [((at(420, -590, 120), at(620, -260, 250), at(500, 120, 330), at(420, 540, 330)), 1), ((at(400, -600, -90), at(560, -330, -200), at(560, 160, -230), at(600, 560, -200)), 2),
         ((at(-440, -560, 110), at(-650, -260, 230), at(-560, 40, 200), at(-780, 380, 180)), 3), ((at(-430, -570, -100), at(-600, -340, -200), at(-690, 0, -210), at(-480, 330, -250)), 4)]
    for K, s in L:
        Q = [hold(v, 560, 1050) for v in W.resample(np.array(K), 27)]; k = len(Q); U = [(0, 150), (0.28, 96), (0.45, 78), (0.55, 84), (0.72, 60), (0.80, 66), (1, 92)]
        a = B.Body(B.path(Q), U, U, back=Z); skin(w, a, k, 33, 13, lambda t, f, i, q, k=k: ("leg", FEATHER if t > 0.80 else W.BLUE if i % 6 == 5 else HORSE))
        g = W.unit(Q[-1] - Q[-3]); u = W.unit(np.cross(g, Z)); v_ = np.cross(g, u); w.part = "hoof"
        for r, z, C in ((112, 26, DAISY), (108, 52, DAISY), (84, 62, W.BLUE), (54, 60, W.BLUE)):      # soup plates, with a shoe on
            m_ = max(6, int(math.tau * r / 40))
            for q in range(m_):
                t = q / m_ * math.tau; o = u * math.cos(t) + v_ * math.sin(t)
                w.plate(hold(Q[-1] + g * z + o * r, 474, 1135), o if r > 100 else g, g if r > 100 else o, (math.tau * r / m_ * 0.88, 30, 25), C)
        for q in range(9):                                                 # long white hair round the ankles, falling the wrong way
            t = q / 9 * math.tau; o = u * math.cos(t) + v_ * math.sin(t); w.part = "hair"; b0 = Q[int(0.80 * (k - 1))]
            w.rod([hold(b0 + o * (72 + 13 * i) - Y * (4 + 21 * i), 474, 1130) for i in range(4)], 21, 14, 21, lambda i, *_: W.BLUE if i == 3 else FEATHER)
    for j in range(9):
        w.part = "tail"; w.rod([hold(P[0] + at(-60 - 27 * i, -30 - 7 * i + 15 * (j - 4) * (0.4 + 0.10 * i) + 2.0 * i * i, 17 * ((j % 3) - 1)), 474, 1130) for i in range(12)], 17, 17, 26, lambda i, *_: W.BLUE if i % 5 == 4 else FEATHER)
    for i in range(15):
        q0 = b.at(0.64 + 0.32 * i / 15, 0, 12); d = W.unit(at(0.35, -0.75, 0.3 * math.sin(i * 1.7))); w.part = "mane"; w.rod([hold(q0 + d * 23 * j, 474, 1135) for j in range(4 + i % 2)], 22, 20, 22, lambda j, *_: W.BLUE if j == 3 else FEATHER)


def field(w):
    for i in range(-14, 15):
        for j in range(-12, 13):
            x, z = 74 * i + 37 * (j % 2), 74 * j; p = at(x, -1010 + 0.00006 * (x * x + z * z) + 12 * math.sin(i * 1.3 + j), z); w.part = "grass"
            if np.linalg.norm(p) < 1122:
                w.plate(p, Y, X, (62, 15, 62), W.BLUE if (i + 2 * j) % 5 == 0 else FEATHER)
    for q in range(64):                                                    # daisies, and some of them have been rolled on
        a = q * W.GOLDEN; r = 420 + 620 * ((q * 0.7549) % 1); x, z = r * math.cos(a), r * math.sin(a); c = at(x, -900 + 0.00016 * r * r + 40 * ((q * 0.5698) % 1), z); w.part = "daisy"
        if 500 < np.linalg.norm(c) < 1080:
            n_ = W.unit(at(0.3 * math.sin(q), 1, 0.5)); e = W.unit(np.cross(n_, X)); g = np.cross(n_, e); w.plate(c, n_, e, (22, 24, 22), W.BLUE)
            for i in range(7):
                t = i / 7 * math.tau; o = e * math.cos(t) + g * math.sin(t); w.plate(hold(c + o * 34, 474, 1130), n_, o, (21, 15, 36), DAISY)
            w.rod([hold(c - Y * (20 + 22 * i), 474, 1130) for i in range(2)], 14, 14, 21, FEATHER)
    for i in range(9):                                                     # the collar, on the fence, where it can stay
        t = i / 9 * math.tau
        w.part = "collar"; w.plate(hold(at(-820 + 96 * math.cos(t), -190 + 130 * math.sin(t), -520), 474, 1125), W.unit(at(math.cos(t), math.sin(t), 0)), Z, (72, 40, 56), W.BLUE if i % 3 == 0 else DAISY)
    for i in range(-11, 12):
        for h in range(4):
            p = at(88 * i, -640 + 60 * h, -560)
            if np.linalg.norm(p) < 1122:
                w.part = "fence"; w.plate(p, Z, Y if i % 3 == 0 else X, (30, 24, 56) if i % 3 == 0 else (26, 18, 84), W.BLUE if h == 3 else DAISY if i % 3 == 0 or h % 2 else FEATHER)


def build(w):
    horse(w)
    field(w)
    B.first(w, "eye", "tooth", "ear", "hoof", "hair", "head", "leg", "mane", "tail", "horse", "collar", "daisy", "fence", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 520, 1060).tolist(), "target": at(780, 100, 380).tolist(), "fov": 80},
    "feet": {"pos": at(-700, 860, 700).tolist(), "target": at(-300, 300, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Swallow", "Space"))]
HIVES = []
