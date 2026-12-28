"""A goldfish in a tank on wheels, going round the core, and it's driving.

It's after the pink one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "fishcar"
SEED = 1676
NAME = "It Has Got as Far as the Skirting Board"
DESCRIPTION = "There's some people at a university, and they've had a think, and they've built a car for a fish. It's a tank, it's on four wheels, there's a camera on a stick looking down, and if he swims to the front it goes forwards. If he goes to the side, it goes that way. And they've put him in it. And he's gone along, and he's gone, hello. And the wall's moved. They'd put a pink card on the far wall, and if he bumped it he got a pellet. It took him about ten goes. And there was one of them, he was called Mr Darcy, he was very good. He could do it from anywhere. They'd put him in the corner, they'd put other coloured ones up to be mean. He's there. He'd had to back up. He's a fish, he's never seen a wall from this side. And he's doing about as fast as you'd push a trolley. And the cleaner's come in, and it's half past six, and it's gone past her down the corridor with its indicator on."
SUBJECT = "goldfish driving a wheeled fish tank, fish operated vehicle experiment, spatial navigation"
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Foam", "cytoplasm": ("Bubbles", "even"), "sky": "Notrealatall"}
ORIGIN = {
    "maker": "a living goldfish, and a grant",
    "today": "the cleaner",
    "needs": "a corridor in a university, at half past six",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLOOR, CAR, GOLDFISH = W.TEAMS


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


def fish(w):
    P = curve([at(500, 420, 190), at(300, 600, 200), at(0, 680, 210), at(-300, 600, 230), at(-520, 400, 250), at(-610, 210, 260)], 600, 900, 21); tube_(w, P, [(0, 58), (0.25, 142), (0.6, 196), (0.88, 160), (1, 116)], "fish", 42, 18, lambda t, f, i, q: W.BLUE if (i + 2 * (q % 2)) % 6 == 0 else GOLDFISH, Z)
    d = W.unit(P[-1] - P[-4]); c = P[-1] + d * 34; s, u = hd(w, c, W.unit(d + Z * 0.3), (112, 118, 92), 160, (32, 18, 32), lambda i, q: GOLDFISH); f = W.unit(d + Z * 0.3); w.part = "lip"
    for i in range(12):
        a = i / 12 * math.tau; w.plate(c + f * 104 + s * 46 * math.cos(a) + u * 40 * math.sin(a), f, s * math.cos(a) + u * math.sin(a), (24, 36, 26), W.BLUE)
    for m in (-1, 1):
        eye_(w, c + s * m * 104 + u * 30 - f * 20, W.unit(s * m + f * 0.35), u, 58, CAR); w.part = "fin"
        for j in range(4):
            for i in range(5):
                p = at(-330 + 34 * i + 26 * j, 470 - 40 * j - 14 * i, 230 + m * (190 + 42 * j)); w.plate(p, W.unit(Y + Z * m * 0.6), W.unit(Z * m - Y * 0.6), (32, 24, 40), W.BLUE if j == 3 else GOLDFISH) if 500 < np.linalg.norm(p) < 1100 else None
    for q in range(-4, 5):                                                 # and if he swims to the front it goes forwards
        a = 0.22 * q; w.part = "tail"; F = [at(520 + 40 * k, 400 - 44 * k * math.cos(a) * (0.7 + 0.02 * k), 190) + at(30 * k * math.sin(a) * 0.9, 0, 30 * k * math.sin(a)) for k in range(1, 13)]; rd(w, F, 50, 24, 50, lambda k, *_: W.BLUE if (k + q) % 4 == 0 else GOLDFISH, taper=lambda t: 0.7 + 0.5 * t)
    for i in range(14):
        k = int((0.30 + 0.42 * i / 13) * (len(P) - 1)); w.part = "sail"; g = W.unit(P[k] * np.array([1, 1, 1]) - Z * 0) ; g = W.unit(g - Z * (g @ Z))
        rd(w, [P[k] + g * (212 + 27 * j) + X * 12 * j for j in range(1 + int(4.4 * math.sin(math.pi * (0.15 + 0.7 * i / 13))))], 34, 24, 27, lambda j, *_: W.BLUE if i % 3 == 0 else GOLDFISH, normal=Z)


def car(w):
    A, y0, y1, z0, z1 = 830, -480, 330, -380, 480                          # it's a tank, it's on four wheels
    for x in (-A, A):
        for z in (z0, z1):
            w.part = "frame"; rd(w, [at(x, y0 + 50 * k, z) for k in range(17)], 40, 40, 48, lambda k, *_: W.BLUE if k % 4 == 0 else CAR)
        for y in (y0, y1):
            rd(w, [at(x, y, z0 + 50 * k) for k in range(18)], 40, 40, 48, CAR)
    for y in (y0, y1):
        for z in (z0, z1):
            rd(w, [at(-A + 52 * k, y, z) for k in range(33)], 40, 40, 50, lambda k, *_: W.BLUE if k % 6 == 0 else CAR)
    for i in range(-10, 11):
        for j in range(-4, 6):
            p = at(78 * i, -520, 86 * j + 10); w.part = "tray"; w.plate(p, Y, X, (73, 24, 81), W.BLUE if (i + j) % 5 == 0 else CAR) if np.linalg.norm(p) < 1100 else None
    for x in (-540, 540):
        for z in (-300, 560):
            c = at(x, -680, z); w.part = "wheel"
            for r, n, C in ((150, 20, CAR), (98, 13, W.BLUE), (46, 7, CAR)):
                for i in range(n):
                    a = i / n * math.tau; p = c + ring(a, r); w.plate(p, Z, ring(a, 1), (math.tau * r / n * 0.86, 66, 46), C) if np.linalg.norm(p) < 1110 else None
    w.part = "mast"; rd(w, [at(860 - 0 * k, 360 + 44 * k, -100) for k in range(8)], 34, 34, 43, W.BLUE); rd(w, [at(820 - 40 * k, 700 + 24 * k, -90) for k in range(7)], 34, 34, 43, W.BLUE); w.part = "camera"; w.rod([at(540 - 27 * k, 850 - 10 * k, -80) for k in range(5)], 84, 72, 27, lambda k, *_: W.BLUE if k == 4 else CAR)
    for i in range(-13, 14):                                               # it's gone past her down the corridor
        for j in range(-12, 13):
            p = at(82 * i, -850, 82 * j)
            if np.linalg.norm(p) < 1104:
                w.part = "floor"; w.plate(p, Y, X, (77, 24, 77), W.BLUE if (i // 2 + j // 2) % 4 == 0 else FLOOR)
    w.part = "card"
    for i in range(3):
        for j in range(4):
            p = at(-1010, -240 + 66 * j, 60 + 66 * i); w.plate(p, X, Y, (62, 26, 62), GOLDFISH) if np.linalg.norm(p) < 1110 else None
    for j in range(5):
        for i in range(-6, 7):
            p = at(-1040 + 0 * j, -620 + 66 * j, 76 * i); w.part = "wall"; w.plate(p, X, Y, (72, 26, 62), W.BLUE if j == 0 else FLOOR) if np.linalg.norm(p) < 1112 else None
    man_(w, at(880, -800, 400) * 0.93, 300, W.unit(at(-0.6, 0.35, 0.7)), FLOOR, CAR, "man")


def build(w):
    fish(w)
    car(w)
    B.first(w, "lip", "eye", "head", "fin", "sail", "fish", "tail", "camera", "mast", "frame", "wheel", "tray", "manface", "man", "card", "wall", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-720, 420, 1180).tolist(), "target": at(-340, 420, 240).tolist(), "fov": 82},
    "wheels": {"pos": at(560, -420, 1080).tolist(), "target": at(80, -420, 200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Crayfish", "Space"))]
HIVES = []
