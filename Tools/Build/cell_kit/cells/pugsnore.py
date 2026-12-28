"""A pug asleep with its chin on the core, and wires all over its head, in a laboratory.

The man's asleep and all. The pen's still going.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pugsnore"
SEED = 1882
NAME = "They Have Had to Move Everybody Else Upstairs"
DESCRIPTION = "There's a place does sleep. You go in with your pyjamas and they put wires on you. And somebody's sent them a pug. It snores, that's all it does wrong. So they've stuck the wires on it, with the little pads, and it's let them, it's quite enjoyed it. And it's turned round four times, and it's gone. And the pen's started. And it's gone right off the paper. And the man's turned it down, and it's gone off the paper again. And there's a lady down the corridor who's come about her own snoring, and she's rung the bell. And she's said, is somebody moving furniture. And it's stopped. And it's gone quiet. And they've all looked at it. The whole corridor's holding its breath. And it's gone, hup. And it's started again. And they've put on the form, nothing wrong with it. They've put, slept well. And nobody else has."
SUBJECT = "pug snoring in a sleep laboratory with electrodes and wires on its head and a pen drawing the trace"
PARTS = {"nucleus": "Roomforonemore", "membrane": "Onemorechapter", "cytoplasm": ("Bubbles", "even"), "sky": "Heknowstheway"}
ORIGIN = {
    "maker": "a living pug who has nothing wrong with it",
    "today": "a lady down the corridor who has rung the bell",
    "needs": "a laboratory with a bed in it, at ten past three",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MACHINE, BED, PUG = W.TEAMS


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

def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)



def snout_(w, c, s, u, f, R0, dR, n, a0, step, drop, look, tag="muzzle", k=12):
    for g in range(n):
        R = R0 - dR * g
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(c + f * (a0 + step * g) - u * (drop + 3 * g) + o * R, o, f, (math.tau * R / k * 0.88, 27, step * 0.92), look(g, i))


def floor_(w, y, C, tag="floor", rmax=1000, th=14, stripe=5):
    r = 330
    while r < rmax:
        n = int(math.tau * r / 116)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * y; w.part = tag
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, th, 110), W.BLUE if (i * 3 + int(r / 118)) % (2 * stripe + 1) == 0 else C)
        r += 118

def hoop_(w, c, a, b, R, tag, wide, th, look, lo=484, hi=1090, face=None):
    """a hoop round c, in the plane of a and b"""
    n = max(8, int(math.tau * R / 62)); x = np.cross(a, b)
    for i in range(n):
        t = i / n * math.tau; o = a * math.cos(t) + b * math.sin(t); p = c + o * R; w.part = tag
        if lo < np.linalg.norm(p) < hi:
            w.plate(p, o if face is None else face, x if face is None else o, (math.tau * R / n * 0.9, th, wide), look(i))


def beast_(w, y, x0, x1, V, C, tag="body", z=0, every=17, pane=46, th=13):
    """a body standing over the core, along X"""
    P = [at(x, y + 26 * math.cos(x * 0.006), z) for x in range(x0, x1 + 1, 20)]; tube_(w, W.resample(np.array(P), 18), V, tag, pane, th, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % every == 0 else C, Z)


def post_(w, x, z, y0, y1, r0, r1, C, foot, tag="leg"):
    n = int((y0 - y1) / 30); tube_(w, W.resample(np.array([at(x, y0 - 30 * k, z) for k in range(n)]), 18), [(0, r0), (0.4, r1), (1, r1 * 1.1)], tag, 32, 15, lambda t, a, i, q: foot if t > 0.88 else W.BLUE if i % 9 == 8 else C, Z)

def pug(w):
    c = at(0, 660, 200); f = W.unit(at(0.10, -0.42, 0.90)); s, u = hd(w, c, f, (246, 214, 190), 460, (34, 25, 34), lambda i, d: MACHINE if d[2] > 0.80 and d[1] < 0.30 else PUG)
    for g in range(3):                                                     # it's all squashed up
        R = 134 - 14 * g; n = 17
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) * 1.18 + u * math.sin(a) * 0.82; w.part = "muzzle"; w.plate(c + f * (186 + 28 * g) - u * 66 + o * R, W.unit(o + f * 0.6), f, (math.tau * R / n * 0.88, 28, 32), MACHINE)
    lump(w, c + f * 252 - u * 18, s, u, f, (48, 30, 28), 15, 27, lambda i, d: W.BLUE, "nose", 34)
    for q in range(3):
        w.part = "wrinkle"; rd(w, [c + s * 30 * k + u * (92 + 36 * q - 0.0011 * (30 * k) ** 2 * (3 - q)) + f * (184 - 26 * q - 0.0016 * (30 * k) ** 2) for k in range(-4 + q, 5 - q)], 17, 44, 27, W.BLUE, normal=f)
    w.part = "tongue"; rd(w, [c + f * (262 - 4 * k) - u * (120 + 26 * k) + s * 12 for k in range(4)], 62, 30, 26, BED, normal=f)
    for m in (-1, 1):
        for k in range(7):                                                 # it's gone
            t = (k - 3) / 3; w.part = "lid"; w.plate(c + s * m * (138 + 48 * t) + u * (30 - 26 * (1 - t * t)) + f * (176 - 28 * t - 10 * t * t), W.unit(f + s * m * 0.5), s, (22, 48, 24), MACHINE)
        for j in range(5):
            for g in range(4 - j // 2):
                w.part = "ear"; w.plate(c + s * m * (186 + 28 * j) + u * (178 - 44 * j - 30 * g) + f * (60 - 12 * j), W.unit(f + s * m * 0.5), u, (40, 38, 30), W.BLUE if j == 4 else MACHINE)
        A = curve([at(330 * m, 520, 120), at(560 * m, 330, 300), at(610 * m, 40, 420), at(540 * m, -230, 500)], 600, 1000, 18); tube_(w, A, [(0, 150), (0.6, 100), (1, 108)], "arm", 38, 9, lambda t, a, i, q: W.BLUE if t > 0.9 or i % 9 == 8 else PUG, Z)
    P = curve([at(0, 560, 0), at(0, 640, -240), at(0, 520, -500), at(0, 260, -680)], 600, 1000, 18); tube_(w, P, [(0, 200), (0.5, 270), (1, 220)], "body", 46, 8, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else PUG, Z)
    for q in range(6):                                                     # they've stuck the wires on
        m = 1 if q % 2 else -1; b = c + s * m * (60 + 54 * (q // 2)) + u * (218 - 30 * (q // 2)) - f * 20; w.part = "pad"; w.plate(b, W.unit(b - c), f, (52, 40, 52), BED)
        Q = curve([b + W.unit(b - c) * 34, at((330 + 90 * (q // 2)) * m, 900 - 60 * (q // 2), 120), at((700 + 30 * (q // 2)) * m, 640 - 80 * (q // 2), 100), at(760 * m, 330, 130)], 520, 1070, 30); w.part = "wire"; rd(w, Q, 17, 26, 28, W.BLUE)


def machine(w):
    for m in (-1, 1):
        c = at(800 * m, 130, 180)
        for i in range(-2, 3):
            for y in range(-3, 4):
                for z in (-1, 1):
                    p = c + X * 62 * i * 0.9 + Y * 66 * y + Z * 110 * z; w.part = "box"
                    if 560 < np.linalg.norm(p) < 1085 and not (z == 1 and abs(i) < 2 and 0 <= y < 3):
                        w.plate(p, Z, Y, (52, 40, 62), W.BLUE if y == -3 else MACHINE)
        for i in range(-1, 2):
            for j in range(2):
                w.part = "dial"; w.plate(c + X * 56 * i + Y * (50 + 62 * j) + Z * 106, Z, Y, (48, 34, 52), BED if (i + j) % 2 else W.BLUE)
    # it's gone right off the paper
    Q = [at(-760 + 24 * k, -330 + (150 if k % 4 == 1 else -110 if k % 4 == 3 else 0) * (0.4 + 0.6 * abs(math.sin(k * 0.21))), 560) for k in range(64)]; w.part = "trace"; rd(w, [p for p in Q if 600 < np.linalg.norm(p) < 1080], 24, 34, 40, MACHINE, normal=Z)


def bed(w):
    for i in range(-8, 9):
        for j in range(-6, 7):
            p = at(110 * i, -560 - 0.00012 * (110 * i) ** 2, 112 * j); w.part = "sheet"
            if 560 < np.linalg.norm(p) < 1080:
                w.plate(p, W.unit(Y + X * 0.00024 * 110 * i), Z, (104, 22, 106), W.BLUE if (i + j) % 5 == 0 else BED)
    for i in range(-7, 8):                                                 # with the little rail
        w.part = "rail"; rd(w, [at(116 * i, -500 + 52 * k, -640) for k in range(9)], 40, 34, 48, BED, normal=Z)
    w.part = "rail"; rd(w, [at(56 * k, -30, -650) for k in range(-14, 15)], 56, 44, 52, W.BLUE, normal=Z)
    man_(w, at(-780, -640, -430), 420, W.unit(at(0.5, 0.0, 0.86)), BED, PUG, "man")


def build(w):
    pug(w)
    machine(w)
    bed(w)
    B.first(w, "nose", "lid", "wrinkle", "tongue", "muzzle", "ear", "pad", "head", "arm", "body", "wire", "trace", "dial", "box", "manface", "man", "rail", "sheet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(220, 760, 1360).tolist(), "target": at(0, 560, 220).tolist(), "fov": 72},
    "trace": {"pos": at(-460, -160, 1280).tolist(), "target": at(-300, -320, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Bee", "Time"), ("Mouse", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
