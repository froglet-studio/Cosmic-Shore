"""Two dik-diks, one each side of the core, with a twig apiece, and each of them's putting a tear on the end of it.

It's not upset. It's a sort of a signature.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dikdiktears"
SEED = 1548
NAME = "He Has Signed It Here, and Here"
DESCRIPTION = "They're as big as a hare on stilts. They've got a nose that goes on for longer than you'd expect and it bends, and huge eyes, and in front of each eye there's a black hole with something like treacle in it. And he comes along the edge of the bush and he stops, and he puts his face down very carefully, and he gets the end of a twig to go in the hole. He doesn't blink. It'd take your eye out. And he goes on to the next one, and there's a black bead on that. It says it's theirs up to here. They've been married for six years. She does it and he goes round after her and does it again on top, so nobody'd know that she was there, he says, but really it's so it's got both of them on. If you frighten them they go off in zigzags, both together, saying zik, dik, and that's all they've ever said, and it's how they were introduced."
SUBJECT = "Two dik-dik antelopes marking twigs with the tears from their eyes."
PARTS = {"nucleus": "Onehumportwo", "membrane": "Veins", "cytoplasm": ("Drop", "even"), "sky": "Neitherletgo"}
ORIGIN = {
    "maker": "living dik-diks, and thorny twigs",
    "today": "two people who do everything together",
    "needs": "the edge of a thicket in Tsavo",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
THORN, TREACLE, DIKDIK = W.TEAMS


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


def dikdik(w, m, dy):
    A = lambda x, y, z: at(x * m, y + dy, z)
    P = curve([A(930, -150, -60), A(860, 30, -40), A(740, 150, 0), A(640, 210, 50)], 600, 1000, 20); tube_(w, P, [(0, 92), (0.25, 158), (0.7, 142), (1, 104)], "dikdik", 32, 4, lambda t, f, i, q: W.BLUE if i % 6 == 5 else DIKDIK, Y)
    N = curve([A(660, 230, 60), A(640, 360, 110), A(600, 480, 170)], 600, 900, 20); tube_(w, N, [(0, 96), (1, 74)], "neck", 28, 4, lambda t, f, i, q: W.BLUE if i % 6 == 5 else DIKDIK, X * m)
    c = A(560, 560, 240); f = W.unit(at(-0.80 * m, -0.12, 0.58)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (118, 110, 132), 210, (30, 5, 30), lambda i, d: W.BLUE if i % 15 == 0 else DIKDIK)
    w.part = "muzzle"; V = [c + f * (112 + 20 * i) - u * (18 + 1.9 * i * i) for i in range(8)]; w.rod(V, 74, 70, 21, lambda i, *_: W.BLUE if i == 7 else TREACLE if i == 6 else DIKDIK, taper=lambda t: 1.2 - 0.35 * t)   # and it bends
    for q in (-1, 1):
        o = W.unit(s * q * 0.80 + u * 0.22 + f * 0.55); w.part = "eye"; w.plate(c + o * 136, o, u, (64, 34, 60), TREACLE); w.plate(c + o * 158, o, u, (30, 17, 32), W.BLUE); t0 = c + f * 128 + s * q * 66 - u * 14; w.part = "gland"; w.plate(t0 + W.unit(s * q + f * 0.4) * 14, W.unit(s * q + f * 0.4), f, (22, 24, 38), TREACLE)
        w.part = "ear"; w.rod([c + s * q * (86 + 21 * i) + u * (74 + 25 * i) - f * 30 for i in range(7)], 92, 18, 32, lambda i, *_: W.BLUE if i == 6 else TREACLE if i in (2, 3) else DIKDIK, normal=f, taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * t)); w.part = "horn"; w.rod([c + s * q * 32 + u * (112 + 21 * i) - f * (16 + 6 * i) for i in range(5)], 22, 22, 21, lambda i, *_: W.BLUE if i == 4 else TREACLE, taper=lambda t: 1.3 - 0.8 * t) if m > 0 else None
        for K in ([(650, 130, 20 + 60 * q), (620, -60, 60 + 60 * q), (650, -260, 40 + 60 * q), (630, -470, 60 + 60 * q)], [(890, -120, -40 + 70 * q), (800, -290, -30 + 70 * q), (870, -400, -40 + 70 * q), (820, -580, -30 + 70 * q)]):
            L = curve([A(*k) for k in K], 520, 1060, 21); w.part = "leg"; w.rod(list(L), 44, 36, 21, lambda i, *_: TREACLE if i > len(L) - 3 else W.BLUE if i % 6 == 5 else DIKDIK, taper=lambda t: 1.4 - 0.75 * t)
    for i in range(6):                                                     # a mop on the top
        w.part = "crest"; w.rod([c + u * (110 + 20 * j) + s * (i - 2.5) * 19 - f * (8 * j - 20) for j in range(4)], 15, 14, 20, lambda j, *_: W.BLUE if j == 3 else TREACLE)
    return c + f * 128 - s * m * 88 * (1 if True else 0) - u * 14, f, s, u


def bush(w):
    for m, dy in ((1, 0), (-1, 40)):
        tip, f, s, u = dikdik(w, m, dy)
        g = tip + f * 14; Q = curve([g + at(-20 * m, -6, 26), g + at(-110 * m, -120, 90), at(-0 * m + 260 * m, 230, 520), at(300 * m, -120, 580), at(330 * m, -480, 480), at(260 * m, -760, 260)], 500, 1080, 22); w.part = "twig"; w.rod(list(Q), 26, 25, 22, lambda i, *_: W.BLUE if i % 6 == 5 else THORN, taper=lambda t: 0.6 + 1.4 * t)
        w.part = "tear"; ball(w, Q[0], (X, Y, Z), (27, 27, 27), 16, (22, 15, 22), lambda i, d: W.BLUE if i % 5 == 0 else TREACLE)
        for i in range(5, len(Q), 4):
            e = 2.4 * i; o = W.unit(at(m * abs(math.cos(e)) + 0.2 * m, math.sin(e), 0.45)); w.part = "thorn"; w.rod([Q[i] + o * (22 + 20 * k) for k in range(4)], 17, 17, 20, lambda k, *_: W.BLUE if k == 3 else THORN, taper=lambda t: 1.4 - 1.0 * t)
    for q in range(17):                                                    # and there's a black bead on that
        a = math.radians(-180 + 180 * (q + 0.5) / 17); V = [at((560 + 36 * i) * math.cos(a + 0.03 * i * math.sin(q)), (560 + 36 * i) * math.sin(a + 0.03 * i * math.sin(q)) - 60, -260 + 34 * math.sin(2 * q)) for i in range(12)]; V = [v for v in V if 520 < np.linalg.norm(v) < 1085]; w.part = "twig"; w.rod(V[::-1], 38, 36, 36, lambda i, *_: W.BLUE if i % 5 == 4 else THORN, taper=lambda t: 1.4 - 0.9 * t)
        w.part = "tear"; ball(w, V[0] + W.unit(V[0]) * -8, (X, Y, Z), (24, 24, 24), 13, (22, 14, 22), lambda i, d: W.BLUE if i % 5 == 0 else TREACLE)
        for i in range(2, len(V) - 1, 2):
            for sg in (-1, 1):
                d = W.unit(at(-math.sin(a) * sg + 0.4 * math.cos(a), math.cos(a) * sg + 0.4 * math.sin(a), 0.2))
                for k in range(3):
                    p = V[i] + d * (34 + 27 * k); w.part = "leaf"
                    if 500 < np.linalg.norm(p) < 1105:
                        w.plate(p, Z, d, (30 - 7 * k, 11, 28), W.BLUE if k == 2 else THORN)


def build(w):
    bush(w)
    B.first(w, "gland", "eye", "tear", "horn", "crest", "ear", "muzzle", "head", "neck", "leg", "dikdik", "twig", "thorn", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 620, 1040).tolist(), "target": at(500, 540, 240).tolist(), "fov": 76},
    "twig": {"pos": at(-420, 60, 1080).tolist(), "target": at(-400, 300, 300).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Hare", "Space"))]
HIVES = []
