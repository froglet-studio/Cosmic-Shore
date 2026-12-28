"""A very large owl on the outside of somebody's window, looking in, and the core's the lamp.

You're in the flat. You were only having your tea.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "owlflat"
SEED = 1726
NAME = "He Would Like to Know What You Are Watching"
DESCRIPTION = "It's New York, and there's an owl got out of the zoo. Somebody's cut the wire. And he's been in there all his life, he's twelve, he's had his dinner on a plate, and he's never flown further than from there to there. And they've said, he'll not last the week. And he's in the park. He's taught himself. He's having rats. And people have stopped on their way home, just to look up at him. And then he's found the windows. He'll land on your air conditioner. It's the fourteenth floor, you've got your slippers on. And there's these two eyes, they're like oranges. He'd look at you and he'd look at the telly and he'd look at you. He was a year out. There's people never spoken to their neighbours, and they'd ring them up. They'd say, he's on mine. Quick. Bring your tea."
SUBJECT = "Flaco the Eurasian eagle owl, escaped from the zoo in New York, looking in through an apartment window"
PARTS = {"nucleus": "Betterorworse", "membrane": "Foam", "cytoplasm": ("Feather", "even"), "sky": "Twittwoisfour"}
ORIGIN = {
    "maker": "a living eagle owl who has taught himself",
    "today": "somebody in their slippers",
    "needs": "the fourteenth floor, in Manhattan, in November",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FRAME, CITY, OWL = W.TEAMS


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


def slab(w, tag, c, a, b, na, nb, ph, look, th=22):
    """a flat piece, na by nb plates, a and b its two edges"""
    A, C = W.unit(a), W.unit(b); la, lb = np.linalg.norm(a) / na, np.linalg.norm(b) / nb; n = np.cross(A, C)
    for i in range(na):
        for j in range(nb):
            p = c + A * la * (i + 0.5 - na / 2) + C * lb * (j + 0.5 - nb / 2); w.part = tag
            if ph(p) and 500 < np.linalg.norm(p) < 1104:
                w.plate(p, n, C, (la * 0.92, th, lb * 0.92), look(i, j))


ANY = lambda p: True

def owl(w):
    c = at(0, 690, 60); f = W.unit(at(0.04, -0.08, 0.99)); s, u = hd(w, c, f, (218, 176, 150), 380, (35, 26, 35), lambda i, d: W.BLUE if i % 21 == 0 else OWL)
    for m in (-1, 1):                                                      # they're like oranges
        e = c + s * m * 92 + u * 12 + f * 142; n0 = W.unit(f + s * m * 0.22); a1 = W.unit(np.cross(u, n0)); w.part = "eye"
        for r, n, k, C in ((92, 20, 26, FRAME), (62, 13, 34, W.BLUE), (26, 6, 36, CITY)):
            for i in range(n):
                a = i / n * math.tau; o = a1 * math.cos(a) + u * math.sin(a); w.plate(e + o * r + n0 * 8, n0, o, (math.tau * r / n * 0.88, 34, k), C)
        w.part = "tuft"; rd(w, [c + s * m * (104 + 17 * k) + u * (146 + 25 * k) + f * 30 for k in range(7)], 58, 34, 28, lambda k, *_: W.BLUE if k == 3 else OWL, normal=f, taper=lambda t: 1.2 - 0.8 * t)
        for q in range(9):
            a = math.radians(38 - 13 * q); b = at(m * 235, 560 - 40 * q, -70 - 6 * q); d = at(m * math.cos(a), math.sin(a), 0); w.part = "wing"; rd(w, [b + d * (30 + 30 * g) for g in range(17 - abs(q - 3))], 60, 26, 29, lambda g, *_: CITY if g in (6, 7) else W.BLUE if g in (12,) else OWL, normal=Z, taper=lambda t: 1.0 - 0.25 * t)
        for g in range(3):
            w.part = "talon"; rd(w, [at((250 + 44 * g) * m, -425 - 6 * k * k, 170 + 24 * k) for k in range(5)], 32, 34, 25, CITY)
    w.part = "beak"; rd(w, [c + f * (160 + 9 * k) - u * (14 + 23 * k) for k in range(4)], 48, 44, 23, FRAME, normal=f, taper=lambda t: 1.2 - 0.8 * t); P = curve([at(0, 560, -100), at(0, 380, -360), at(0, 0, -540), at(0, -330, -460)], 520, 800, 21); tube_(w, P, [(0, 190), (1, 290)], "owl", 46, 22, lambda t, f1, i, q: CITY if (i + 2 * q) % 9 == 0 else W.BLUE if i % 5 == 4 else OWL, X)


def flat(w):
    H = lambda a, x, y: (abs(math.cos(a)) ** 6 / x ** 6 + abs(math.sin(a)) ** 6 / y ** 6) ** (-1 / 6)
    for x, y, z, C in ((760, 1010, 170, FRAME), (760, 1010, 230, W.BLUE), (705, 955, 200, FRAME)):
        for i in range(96):
            a = i / 96 * math.tau; p = ring(a, H(a, x, y), z); w.part = "frame"
            w.plate(p, W.unit(ring(a, 1)), Z, (H(a, x, y) * math.tau / 96 * 0.98, 30, 54), C) if np.linalg.norm(p) < 1106 else None
    slab(w, "sill", at(0, -560, 330), X * 1300, Z * 300, 20, 5, ANY, lambda i, j: W.BLUE if j == 4 else FRAME, 16); slab(w, "ledge", at(0, -480, 60), X * 960, Z * 260, 15, 4, ANY, lambda i, j: W.BLUE if i % 5 == 0 else FRAME, 16)
    for q in range(15):                                                    # there's people never spoken to their neighbours
        x = -910 + 130 * q; h = 5 + int(5 * abs(math.sin(2.3 * q + 0.6)))
        for j in range(h):
            for i in (-1, 0, 1):
                p = at(x + 37 * i, -640 + 60 * j, -600 + 60 * math.sin(q)); w.part = "tower"; w.plate(p, Z, Y, (40, 40, 54), W.BLUE if (i + j + q) % 3 == 0 else CITY) if 620 < np.linalg.norm(p) < 1104 else None
    man_(w, at(560, -880, 480) * 0.98, 300, W.unit(at(-0.5, 0.7, -0.5)), CITY, OWL, "man"); w.part = "mug"
    for i in range(10):
        a = i / 10 * math.tau; w.plate(at(-420, -500, 420) + (X * math.cos(a) + Z * math.sin(a)) * 42, X * math.cos(a) + Z * math.sin(a), Y, (23, 24, 60), CITY)


def build(w):
    owl(w)
    flat(w)
    B.first(w, "eye", "beak", "tuft", "head", "talon", "wing", "owl", "frame", "mug", "sill", "ledge", "manface", "man", "tower")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 760, 1160).tolist(), "target": at(0, 600, 120).tolist(), "fov": 80},
    "room": {"pos": at(-520, -260, 1120).tolist(), "target": at(0, -40, 100).tolist(), "fov": 94},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
