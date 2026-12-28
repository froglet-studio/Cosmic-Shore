"""A cow going over the Alps with flowers round her neck, hanging under a helicopter in a sort of a swing, and the core between her feet.

She's hurt her ankle. She's having a lovely time.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cowairlift"
SEED = 1588
NAME = "She Has Hurt Her Ankle"
DESCRIPTION = "They go up in the summer, all of them, they walk up with bells on, and in the autumn they walk down again with flowers on their heads, and there's a band. And this one's hurt her ankle. It's four hours down, it's all stones. So somebody rang somebody. And she's standing in the field having her breakfast, and a thing comes out of the sky and it blows everybody's hat off, and they put a sort of a nappy on her. And up she goes. She's never been up. She stops chewing. She's got her legs hanging down and she's going round very slowly, there's her field, there's the hut, there's all the others looking up with their mouths open. There's the lake. It's got a boat on it. She starts chewing again. She'll come down in the car park behind the church, ahead of everybody. They've put the flowers on her. They said, well, she's one of them, she's got to come in with her flowers on."
SUBJECT = "Injured cow airlifted by helicopter in a sling from an alpine meadow in Switzerland, Almabtrieb, flower garland."
PARTS = {"nucleus": "Notanotherstep", "membrane": "Airport", "cytoplasm": ("Nonet", "stairs"), "sky": "Downabitleftabit"}
ORIGIN = {
    "maker": "a living cow, and a helicopter",
    "today": "somebody who'd stopped chewing",
    "needs": "a thousand feet over the Klausen Pass, in August",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ALPS, MACHINE, COW = W.TEAMS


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


def cow(w):
    P = curve([at(-560, 460, 0), at(-380, 570, 0), at(-40, 560, 0), at(280, 580, 0), at(450, 560, 40)], 555, 740, 21); tube_(w, P, [(0, 118), (0.2, 156), (0.55, 168), (0.85, 146), (1, 112)], "cow", 36, 9, lambda t, f, i, q: W.BLUE if math.sin(1.1 * i + 2.0 * math.sin(f) + 0.7) > 0.80 else COW, Y)
    c = at(620, 520, 230); f = W.unit(at(0.50, -0.34, 0.80)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (118, 124, 140), 220, (31, 15, 31), lambda i, d: W.BLUE if abs(d[0]) < 0.24 and d[1] > -0.2 else COW)
    w.part = "muzzle"; w.rod([c + f * (124 + 21 * i) - u * (26 + 4 * i) for i in range(5)], 128, 100, 21, lambda i, *_: MACHINE if i > 2 else W.BLUE if i == 1 else COW, taper=lambda t: 1.05 - 0.12 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.80 + u * 0.28 + f * 0.50); eye_(w, c + o * 136, o, u, 44, MACHINE); w.part = "ear"; rd(w, [c + s * m * (118 + 24 * i) + u * (42 - 9 * i) - f * 30 for i in range(6)], 66, 18, 24, lambda i, *_: W.BLUE if i == 5 else COW, normal=f, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * t)); w.part = "horn"; rd(w, [c + s * m * (72 + 13 * i) + u * (116 + 20 * i) for i in range(5)], 32, 32, 22, lambda i, *_: W.BLUE if i > 2 else MACHINE, taper=lambda t: 1.3 - 0.8 * t)
        for x0, sw in ((350, 60), (-450, -50)):                            # she's got her legs hanging down
            A = curve([at(x0, 480, 90 * m), at(x0 + sw + 90 * np.sign(x0), 250, 130 * m), at(x0 + sw * 2.4 + 60 * np.sign(x0), -20, 140 * m), at(x0 + sw * 1.5 + 60 * np.sign(x0), -270, 150 * m)], 505, 900, 21); tube_(w, A, [(0, 116), (0.35, 74), (0.6, 54), (0.9, 44), (1, 62)], "leg", 28, 9, lambda t, f1, i, q: MACHINE if t > 0.92 else W.BLUE if i % 8 == 7 else COW, X)
            if m > 0 and x0 > 0:                                           # she's hurt her ankle
                w.part = "bandage"; e = A[int(len(A) * 0.78)]
                for i in range(10):
                    b = i / 10 * math.tau; o = X * math.cos(b) + Z * math.sin(b)
                    for j in range(3):
                        w.plate(e + o * 68 + Y * (30 * j - 30), o, Y, (38, 18, 26), W.BLUE)
    w.part = "tail"; rd(w, [at(-630 - 6 * i, 430 - 36 * i, 0) for i in range(12)], 30, 30, 35, lambda i, *_: W.BLUE if i > 8 else COW); w.part = "udder"; ball(w, at(-300, 400, 0) * 1.0 + Y * 60, (X, Y, Z), (70, 50, 70), 40, (28, 15, 28), lambda i, d: W.BLUE)
    n = at(500, 520, 110); d = W.unit(at(0.62, -0.05, 0.6)); g = W.unit(np.cross(Y, d)); h = np.cross(d, g)
    for q in range(12):                                                    # she's got to come in with her flowers on
        a = q / 12 * math.tau; o = g * math.cos(a) + h * math.sin(a); p = n + o * 176; w.part = "flower"
        for i in range(5):
            b = i / 5 * math.tau; e = g * math.cos(b) + h * math.sin(b); p2 = p + e * 24
            if 484 < np.linalg.norm(p2) < 1130:
                w.plate(p2, W.unit(o + d * 0.6), e, (24, 14, 28), MACHINE if q % 2 else W.BLUE)


def machine(w):
    for x in (250, -330):                                                  # a sort of a swing
        for i in range(17):
            a = math.pi * (1.06 + 0.88 * i / 16) if False else i / 16 * math.tau; o = Y * math.cos(a) + Z * math.sin(a); w.part = "sling"
            for j in (-1, 0, 1):
                w.plate(at(x + 34 * j, 566, 0) + o * 194, o, X, (62, 14, 32), W.BLUE if j == 0 else MACHINE)
        for m in (-1, 1):
            w.part = "rope"; a, b = at(x, 770, 60 * m), at(0, 925, 0); rd(w, [a + (b - a) * i / 8 for i in range(9)], 13, 13, 36, W.BLUE)
    b = at(0, 985, 0); w.part = "cabin"; ball(w, b, (X, Y, Z), (124, 62, 74), 90, (32, 18, 32), lambda i, d: W.BLUE if d[0] > 0.35 else MACHINE); w.part = "boom"; rd(w, [b - X * (140 + 36 * i) + Y * 5 * i - Y * 2.2 * i * i for i in range(9)], 36, 36, 35, lambda i, *_: W.BLUE if i == 8 else MACHINE)
    for q in range(4):
        d = at(math.cos(q * math.pi / 2 + 0.35), 0, math.sin(q * math.pi / 2 + 0.35)); w.part = "blade"; rd(w, [b + Y * (92 - 2.2 * i * i * 0.35) + d * (30 + 42 * i) for i in range(11)], 52, 13, 41, lambda i, *_: W.BLUE if i % 4 == 3 else MACHINE, normal=Y)


def alps(w):
    for q, (x, z, h, r) in enumerate(((560, 300, 430, 330), (-520, 330, 470, 340), (0, -560, 420, 380), (30, 640, 260, 280), (-820, -230, 330, 260), (800, -260, 350, 270))):
        for k in range(9):
            t = k / 9; rr = r * (1 - t) + 16; n = max(4, int(math.tau * rr / 74))
            for i in range(n):
                a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(x, -860 + h * t, z) + o * rr * (1 + 0.12 * math.sin(3 * a + q)); w.part = "alps"
                if 500 < np.linalg.norm(p) < 1106:
                    w.plate(p, W.unit(o + Y * 0.8), W.unit(Y - o * 0.8), (math.tau * rr / n * 0.88, 14, 58), W.BLUE if t > 0.6 else ALPS)
    for i in range(170):
        a = i * W.GOLDEN; r = 620 * math.sqrt((i + 0.5) / 170); p = at(r * math.cos(a), -900 + 0.05 * r, r * math.sin(a)); w.part = "valley"; w.plate(p, Y, X, (74, 13, 74), W.BLUE if i % 8 == 0 else ALPS)


def build(w):
    cow(w)
    machine(w)
    alps(w)
    B.first(w, "eye", "horn", "ear", "muzzle", "head", "bandage", "flower", "sling", "leg", "cow", "udder", "tail", "cabin", "blade", "boom", "rope", "alps", "valley")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(740, 420, 1100).tolist(), "target": at(590, 500, 220).tolist(), "fov": 84},
    "machine": {"pos": at(-420, 1020, 600).tolist(), "target": at(0, 860, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Kestrel", "Charge"), ("Swallow", "Space"))]
HIVES = []
