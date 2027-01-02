"""A barn owl coming up the aisle with the ring, and the core's the stone in it.

It's been told to go to the best man. It can see somewhere better.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "owlrings"
SEED = 1643
NAME = "It Has Got the Rings"
DESCRIPTION = "They'd seen it in a magazine. You stand there, and there's a bit of music, and it comes in from the back, white, it doesn't make a sound, and it's got the rings tied on its leg, and it lands on the best man's glove. Everybody goes ah. So there's a man at the back with a box, he's done it a hundred times, and he lets it go. And it comes up over all the hats. It's lovely. It's like somebody shaking out a sheet. And the best man's got his arm out, he's shut his eyes. And it goes over him. It goes up. There's a beam. So it's on the beam. It's had a turn round, it's done its feathers, it's got its eyes closed. The vicar's looked at his watch. They've tried a mouse. They've tried a longer mouse. Somebody's gone for a ladder. It was an hour. They all sat down in the end and somebody passed the sandwiches along, and the bride had her shoes off, and she said, well, I'm not going anywhere."
SUBJECT = "A living barn owl as ring bearer carrying the wedding ring up the aisle."
PARTS = {"nucleus": "Betterorworse", "membrane": "Weddingday", "cytoplasm": ("Petal", "even"), "sky": "Twittwoisfour"}
ORIGIN = {
    "maker": "a living barn owl, and a glove",
    "today": "a man at the back with a box",
    "needs": "Holy Trinity, at about ten past two",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GLASS, GOLD, OWL = W.TEAMS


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


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def owl(w):
    P = curve([at(0, 560, 60), at(0, 660, 130), at(0, 760, 200)], 540, 900, 20); tube_(w, P, [(0, 80), (0.4, 150), (1, 130)], "owl", 34, 20, lambda t, f, i, q: W.BLUE if (i + q) % 5 == 0 else OWL, Z)
    c = at(0, 850, 290); f = W.unit(at(0, -0.36, 0.93)); s, u = hd(w, c, f, (140, 130, 90), 200, (34, 14, 34), lambda i, d: OWL)
    for r, n, k, C in ((34, 8, 24, W.BLUE), (68, 15, 28, OWL), (104, 22, 28, W.BLUE), (138, 28, 26, GOLD)):   # a face like an apple cut in half
        for i in range(n):
            a = (i + 0.5) / n * math.tau; q = r * (1 - 0.20 * max(0, math.sin(a)) ** 6); w.part = "face"; w.plate(c + f * (112 - r * 0.22) + s * q * math.cos(a) * 1.05 + u * q * math.sin(a), W.unit(f + (s * math.cos(a) + u * math.sin(a)) * 0.2), s * math.cos(a) + u * math.sin(a), (math.tau * r / n * 0.86, 18, k), C)
    w.part = "beak"; rd(w, [c + f * (126 + 9 * i) - u * (4 + 24 * i) for i in range(4)], 34, 28, 24, GOLD, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        eye_(w, c + f * 124 + s * m * 54 + u * 14, f, u, 46, GOLD)
        for j in range(3):                                                 # like somebody shaking out a sheet
            for i in range(17):
                t = i / 16; b = at(m * (130 + 830 * t), 760 + 200 * math.sin(math.pi * min(1, t * 1.05)) - 330 * t * t, 90 - 60 * t); d = W.unit(at(m * (0.10 + 0.75 * t), -1, 0)); ln = (70, 88, 118)[j]; p = b + d * (46 + (0, 84, 186)[j]) - Z * 14 * j; w.part = "wing"
                if 490 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(Z + d * 0.10), d, (46, 26, ln * (1 if j < 2 else 0.84)), W.BLUE if j == 1 and i % 2 or j == 2 and i % 4 == 3 else OWL)
        w.part = "arm"; rd(w, [hold(at(m * (130 + 52 * i), 760 + 200 * math.sin(math.pi * min(1, i / 16 * 1.05)) - 330 * (i / 16) ** 2 + 24, 106), 500, 1112) for i in range(17)], 40, 34, 48, W.BLUE)
        L = [at(m * (70 + 4 * i), 600 - 26 * i, 210 + 24 * i) for i in range(5)]; w.part = "leg"; rd(w, L, 48, 46, 28, W.BLUE)
        for g in (-1, 0, 1):
            w.part = "claw"; rd(w, [L[-1] + at(26 * g * i * 0.5, -8 * i, 24 * i) for i in range(1, 4)], 22, 22, 24, OWL)
    for i in range(-2, 3):
        w.part = "tail"; rd(w, [at(58 * i, 560 - 0 * i, -60 - 60 * k) for k in range(4)], 50, 16, 56, lambda k, *_: W.BLUE if k == 2 else OWL, normal=Y)


def gold(w):
    for r, z0, C in ((520, 0, GOLD), (556, 0, W.BLUE), (520, 1, GOLD)):    # the ring, and it's a size too big
        pass
    n = 60
    for i in range(n):
        a = i / n * math.tau
        for j in range(5):
            b = (j - 2) / 2 * 1.15; r = 508 + 62 * math.cos(b); z = 120 * math.sin(b); w.part = "band"; w.plate(ring(a, r, z), W.unit(ring(a, math.cos(b)) + Z * math.sin(b)), Z - ring(a, 1) * 0.01, (math.tau * r / n * 0.90, 15, 46), W.BLUE if j == 2 and i % 2 else GOLD) if a < math.radians(65) or a > math.radians(115) else None
    for i in range(6):                                                     # and a ribbon to tie it
        for m in (-1, 1):
            w.part = "ribbon"; rd(w, [at(m * (30 + 40 * k), 540 + 26 * math.sin(k) - 14 * k * (1 if i else 0), 270 + 16 * i) for k in range(6)], 14, 12, 40, GLASS) if i % 3 == 0 else None


def people(w):
    for m, C in ((-1, GLASS), (1, GOLD)):                                  # there's two of them
        b = at(m * 560, -800, 330); h, s = man_(w, b, 300, W.unit(at(-m * 0.55, 0.6, 0.55)), C, OWL, "bride" if m < 0 else "groom")
    c = at(-560, -560, 330)
    for j in range(5):
        r = 70 + 34 * j; n = 10 + 4 * j
        for i in range(n):
            a = i / n * math.tau; p = c + at(r * math.cos(a), -40 - 62 * j, r * math.sin(a)); w.part = "dress"
            if 488 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(at(math.cos(a), 0.5, math.sin(a))), Y, (math.tau * r / n * 0.86, 18, 58), W.BLUE if j == 4 or i % 4 == 0 else GLASS)
    for q in range(7):                                                     # over all the hats
        for m in (-1, 1):
            p = at(m * (330 + 0 * q), -760 - 0 * q, 620 - 0 * q) if q == 0 else at(m * (700 + 90 * (q % 3)), -560 + 70 * (q // 3), 560 - 260 * (q // 3)); w.part = "hat"
            if 520 < np.linalg.norm(p) < 1050 and q % 2 == 0:
                disc_(w, p, W.unit(Y + Z * 0.5), 78, GLASS, "hat", 12, 20); w.part = "crown"; w.plate(p + W.unit(Y + Z * 0.5) * 26, W.unit(Y + Z * 0.5), X, (62, 44, 62), GOLD if q % 4 else W.BLUE)
    for m in (-1, 1):                                                      # and the windows all down the side
        for q in range(3):
            c1 = at(m * 960, 40, 330 - 330 * q); n1 = -X * m
            for i in range(16):
                a = math.pi * i / 15; p = c1 + Z * 100 * math.cos(a) + Y * (190 * math.sin(a)); w.part = "arch"
                if np.linalg.norm(p) < 1112:
                    w.plate(p, n1, W.unit(Z * math.cos(a) + Y * math.sin(a)), (40, 30, 34), W.BLUE)
            for i in range(-1, 2):
                for j in range(-4, 4):
                    p = c1 + Z * 56 * i + Y * 46 * j
                    if np.linalg.norm(p) < 1110:
                        w.part = "glass"; w.plate(p, n1, Y, (50, 16, 41), GLASS if (i + j) % 2 else W.BLUE)


def build(w):
    owl(w)
    gold(w)
    people(w)
    B.first(w, "eye", "beak", "face", "head", "claw", "leg", "ribbon", "arm", "wing", "owl", "band", "brideface", "groomface", "bride", "groom", "dress", "crown", "hat", "glass", "arch", "tail")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 820, 1200).tolist(), "target": at(0, 800, 200).tolist(), "fov": 80},
    "bride": {"pos": at(-420, -380, 1180).tolist(), "target": at(-460, -620, 320).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Butterfly", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
