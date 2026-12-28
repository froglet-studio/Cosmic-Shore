"""Six cows with their chins on a fence all the way over the core, looking at a man with a trombone.

He was only practising. They came from the other end of the field.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cowsconcert"
SEED = 1594
NAME = "They Came From the Other End of the Field"
DESCRIPTION = "He's not allowed to do it in the house. So he took a chair out to the field and he sat down and played them a tune, and there wasn't anybody there. It's a big field. There were some dots. And he'd got as far as the chorus and he looked up, and the dots were bigger. They were coming over the hill in a line. They weren't running, cows don't like to be seen to run, but they were walking as quick as they could. And they came right up, and they stopped. They stood in a row, and they put their ears forward. All of them. Nobody coughed. He's played weddings, he's never had that. So he did them another one, he did them a slow one, and there's one at the front with its eyes shut. And when he stopped nobody moved. He said, well, that's all I know. And they waited. They stood there another twenty minutes. He had to go in for his tea, and he looked out of the window, and they were still looking at the chair."
SUBJECT = "Cows gathering at a fence to listen to a farmer playing the trombone in a field, curious herd."
PARTS = {"nucleus": "Itisgreener", "membrane": "Viaduct", "cytoplasm": ("Ploughing", "even"), "sky": "Sheissittingstill"}
ORIGIN = {
    "maker": "living cows, and a trombone",
    "today": "somebody who isn't allowed to do it in the house",
    "needs": "a field near Autrans, on a Sunday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FIELD, BRASS, COW = W.TEAMS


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


def cow(w, a, q):
    c = ring(a, 760, 60); d = ring(a, 1); f = W.unit(Z * 0.94 - Y * 0.20 - d * 0.10); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); sleepy = q == 2
    N = [c - f * (120 + 40 * i) + d * 16 * i for i in range(6)]; tube_(w, curve(N[::-1], 560, 1040, 26), [(0, 130), (1, 104)], "neck", 40, 11, lambda t, g, i, k: W.BLUE if i % 4 == 3 else COW, Y)
    w.part = "head"; L = 11
    for i in range(L):                                                     # a long face, the end towards you
        t = i / (L - 1); R = 150 - 46 * t; p0 = c + f * (32 * i - 120) - u * 7 * i
        for j in range(13):
            b = j / 13 * math.tau; o = s * math.cos(b) * 0.92 + u * math.sin(b); w.plate(p0 + o * R, o, f, (math.tau * R / 13 * 0.84, 8, 29), W.BLUE if (j in (3, 4) and i > 2) or (q % 2 and j in (8, 9, 10) and i < 7) else COW)
    e = c + f * 224 - u * 78; disc_(w, e, f, 118, W.BLUE, "muzzle", 12, 24)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(e + f * 24 + s * m * 40 + u * 12, f, u, (30, 18, 44), BRASS); o = W.unit(s * m * 0.80 + u * 0.34 + f * 0.50); g = c + o * 168 + f * 12
        if sleepy:
            w.part = "eye"; w.rod([g + f * 18 * k - u * 3 * k * k for k in (-1, 0, 1)], 18, 24, 18, BRASS, normal=o)
        else:
            eye_(w, g, o, u, 58, BRASS)
        w.part = "ear"; rd(w, [c - f * 60 + s * m * (146 + 25 * i) + u * (74 - 3 * i) + f * 5 * i for i in range(6)], 74, 18, 23, lambda i, *_: W.BLUE if i == 5 else COW, normal=f, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * t)); w.part = "horn"; rd(w, [c - f * 70 + s * m * (80 + 14 * i) + u * (146 + 20 * i) for i in range(4)], 30, 30, 20, BRASS, taper=lambda t: 1.3 - 0.8 * t)


def fence(w):
    for k in range(2):
        R = 575 - 44 * k; V = [ring(math.radians(-6 + 192 * i / 40), R, 150) for i in range(41)]; w.part = "rail"; rd(w, V, 36, 30, math.pi * 1.07 * R / 40 * 0.92, lambda i, *_: W.BLUE if i % 8 == 0 else FIELD, normal=Z)


def player(w):
    b = at(-40, -660, 560); h, s = man_(w, b, 230, W.unit(at(0.25, 0, 0.95)), BRASS, FIELD, "man")
    f = W.unit(at(0.72, 0.30, 0.62)); g = W.unit(np.cross(Y, f)); a = h + f * 50 - Y * 12       # he did them a slow one
    w.part = "slide"
    for o in (0, 1):
        rd(w, [a - Y * 46 * o + f * (20 + 28 * i) for i in range(11)], 15, 15, 27, lambda i, *_: W.BLUE if i % 4 == 0 else BRASS)
    e = a + f * 60 + Y * 58; w.part = "bell"
    for i in range(9):
        r = 16 + 5 * i + (0 if i < 5 else 13 * (i - 4)); n = max(5, int(math.tau * r / 26))
        for j in range(n):
            t = j / n * math.tau; o = g * math.cos(t) + np.cross(f, g) * math.sin(t); w.plate(e + f * 24 * i + o * r, W.unit(o - f * (0.1 * i)), f, (math.tau * r / n * 0.86, 26, 24), W.BLUE if i == 8 else BRASS)
    w.part = "note"
    for q in range(8):
        p = e + f * (250 + 20 * q) + Y * (40 * q) - X * 90 * math.sin(0.8 * q) - Z * 40 * q; p = hold(p, 520, 1050); w.plate(p, Z, X, (30, 18, 40), BRASS); w.rod([p + X * -20 + Y * (16 + 22 * i) for i in range(4)], 11, 11, 21, W.BLUE)
    w.part = "chair"; rd(w, [b + at(-60, -20 + 34 * i, -90) for i in range(8)], 110, 20, 30, lambda i, *_: W.BLUE if i % 2 else FIELD, normal=Z)
    for i in range(420):
        a1 = i * W.GOLDEN; r = 790 * math.sqrt((i + 0.5) / 420); b1 = 2.3 * i; p = at(r * math.cos(a1), -745 + 10 * math.sin(i), r * math.sin(a1)); w.part = "field"
        if np.linalg.norm(p) < 1100:
            w.plate(p, W.unit(at(math.cos(b1), 0.35, math.sin(b1))), W.unit(Y + at(math.cos(b1), 0, math.sin(b1)) * -0.35), (32, 12, 66), W.BLUE if i % 8 == 0 else FIELD)


def build(w):
    for q in range(6):
        cow(w, math.radians(-4 + 37.6 * q), q)
    fence(w)
    player(w)
    B.first(w, "nostril", "muzzle", "eye", "horn", "ear", "head", "neck", "rail", "bell", "slide", "manface", "man", "chair", "note", "field")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "cows": {"pos": at(260, 640, 1140).tolist(), "target": at(240, 660, 60).tolist(), "fov": 84},
    "man": {"pos": at(60, -420, 1110).tolist(), "target": at(20, -460, 520).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Hare", "Space"))]
HIVES = []
