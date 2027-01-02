"""A cat with its back right up on the crossbar of a telegraph pole, over the core, and a fireman on a ladder.

It went up on its own.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catpole"
SEED = 1782
NAME = "It Is Coming Down When It Is Ready"
DESCRIPTION = "There's a cat gone up a telegraph pole. Nobody saw it go. And it's got to the top, and there's a bit that goes across, and it's stood on that. And it's been there since dinner time. They've had a tin of tuna out, they've been tapping it with a fork. They've had the lady from number nine, she does a voice. So they've sent for the fire engine. They've not got a big one, it's a small place. And there's a lad gone up in a hat with his arm out, and he's saying come on, come on then. And it's blown itself up. It's gone twice the size. Its tail's like a bottle brush. And he's looked down. And he's held on. And the cat's walked down his back, and down the ladder, one at a time, it's gone past everybody and in at the gate. They've still got to get him."
SUBJECT = "a cat stuck on the crossarm of a telegraph pole and a fireman on a ladder"
PARTS = {"nucleus": "Itfits", "membrane": "Thereismoreofhim", "cytoplasm": ("Leaf", "even"), "sky": "Askingforafriend"}
ORIGIN = {
    "maker": "a living cat who went up on its own",
    "today": "a fireman who looked down",
    "needs": "a small place with one telegraph pole that matters, at teatime",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POLE, FIREMAN, CAT = W.TEAMS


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


def cat(w):
    P = curve([at(-500, 380, 60), at(-420, 600, 70), at(-170, 750, 80), at(170, 750, 90), at(420, 610, 110), at(520, 470, 150)], 575, 1000, 19); tube_(w, P, [(0, 108), (0.3, 128), (0.7, 130), (1, 96)], "body", 36, 19, lambda t, f, i, q: W.BLUE if i % 6 == 5 and math.cos(f) > -0.6 else CAT, Z)
    for k in range(17):                                                    # all of it stood up
        p = P[int((len(P) - 1) * (k + 1) / 18)]; o = W.unit(p); w.part = "hackle"; rd(w, [p + o * (142 + 26 * g) for g in range(3)], 26, 30, 25, lambda g, *_: W.BLUE if g == 2 else CAT)
    c = at(650, 440, 300); f = W.unit(at(0.38, -0.24, 0.89)); s, u = hd(w, c, f, (146, 132, 128), 230, (31, 26, 31), lambda i, d: W.BLUE if d[1] > 0.45 and int((d[0] + 1) * 9) % 3 == 0 else CAT)
    for m in (-1, 1):
        eye_(w, c + s * m * 62 + u * 26 + f * 122, W.unit(f + s * m * 0.3), u, 62, POLE)
        for g in range(4):                                                 # and those flat back
            w.part = "ear"; rd(w, [c + s * (m * (96 + 14 * g) + 26 * (h - 1)) + u * (112 + 20 * g) - f * 14 * g for h in range(3) if g + abs(h - 1) < 4], 25, 38, 25, CAT, normal=f)
        for g in range(3):
            d = W.unit(s * m + u * (0.2 - 0.25 * g)); w.part = "whisker"; rd(w, [c + s * m * 70 - u * 40 + f * 136 + d * (12 + 24 * k) for k in range(6)], 13, 13, 24, W.BLUE)
        for g in range(3):
            w.part = "fang"; w.plate(c + s * m * 26 - u * (84 + 16 * g) + f * (128 - 5 * g), f, u, (17 - 4 * g, 28, 15), W.BLUE)
    w.part = "mouth"; rd(w, [c + s * (g - 2) * 24 - u * 66 + f * 122 for g in range(5)], 26, 24, 23, POLE); w.part = "nose"; w.plate(c - u * 22 + f * 146, f, u, (28, 28, 20), POLE)
    for x, z in ((-560, 150), (-440, -110), (430, -90), (560, 170)):
        L = curve([at(x * 0.98, 300, z), at(x, 0, z), at(x * 0.96, -330, z), at(x * 0.9, -490, z * 0.7)], 480, 900, 22); tube_(w, L, [(0, 92), (0.5, 54), (1, 48)], "leg", 30, 20, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else CAT, Z)
        lump(w, at(x * 0.9 + 14, -525, z * 0.7 + 16), X, Y, Z, (58, 34, 64), 26, 28, lambda i, d: W.BLUE if d[2] > 0.6 else CAT, "paw")
    T = curve([at(-560, 480, 20), at(-760, 560, 10), at(-820, 760, 20), at(-700, 930, 40)], 640, 1100, 20); tube_(w, T, [(0, 60), (0.5, 112), (1, 70)], "tail", 34, 26, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else CAT, Z)


def pole(w):
    slab(w, "bar", at(0, -610, 20), X * 1540, Z * 250, 24, 4, ANY, lambda i, j: W.BLUE if i % 8 == 0 else POLE, 62)
    for j in range(6):
        for i in range(13):
            a = i / 13 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "pole"; w.plate(at(0, -690 - 62 * j, 20) + o * 122, o, Y, (54, 30, 56), W.BLUE if (i + 2 * j) % 11 == 0 else POLE)
    for x in (-720, -280, 280, 720):                                       # the pots, and the wires going off
        for j in range(4):
            r = (44, 58, 40, 50)[j]
            for i in range(9):
                a = i / 9 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "pot"; w.plate(at(x, -556 + 32 * j, 100) + o * r, o, Y, (math.tau * r / 9 * 0.86, 24, 28), W.BLUE if j % 2 else POLE)
        for m in (-1, 1):
            w.part = "wire"; rd(w, [at(x * (1 + 0.0 * k), -470 - 0.55 * (k * 1.4) ** 2, 100 + m * (70 + 44 * k)) for k in range(16)], 20, 20, 43, W.BLUE)
    for q in range(5):                                                     # the lady from number nine's
        x = -900 + 60 * q; w.part = "roof"; rd(w, [at(x + 34 * k, -700 + 40 * q - 0 * k, -430) for k in range(9 - 2 * q)], 38, 40, 32, POLE) if q < 4 else None


def fireman(w):
    a, b = at(900, -640, 330), at(800, 90, 330); d = (b - a) / 15
    for m in (-1, 1):
        w.part = "ladder"; rd(w, [a + d * k + X * 80 * m for k in range(16)], 32, 32, 46, lambda k, *_: W.BLUE if k % 5 == 0 else FIREMAN)
    for k in range(8):
        w.part = "rung"; rd(w, [a + d * (2 * k + 0.7) + X * 30 * (g - 1.5) for g in range(4)], 24, 24, 28, W.BLUE)
    h, s = man_(w, at(905, -400, 440), 300, W.unit(at(-0.2, 0.2, -0.9)), FIREMAN, POLE, "man")
    for q in range(3):                                                     # in a hat
        n = 14 - 4 * q
        for i in range(n):
            a1 = i / n * math.tau; o = X * math.cos(a1) + Z * math.sin(a1); w.part = "hat"; w.plate(h + Y * (24 + 26 * q) + o * (84 - 28 * q), W.unit(Y + o * 0.4), o, (math.tau * (84 - 28 * q) / n * 0.9, 24, 32), W.BLUE if q == 1 else FIREMAN)
    w.part = "arm"; rd(w, [at(860 - 22 * k, -160 + 27 * k, 470 - 6 * k) for k in range(8)], 50, 50, 33, lambda k, *_: W.BLUE if k == 7 else FIREMAN)
    for q in range(14):                                                    # and everybody
        a1 = -2.6 + 2.0 * q / 13; w.part = "crowd"; p = at(720 * math.cos(a1), -960, -340 * math.sin(a1) + 60); lump(w, p, X, Y, Z, (52, 50, 52), 24, 28, lambda i, d: W.BLUE if d[1] > 0.7 else FIREMAN, "crowd", 50)


def build(w):
    cat(w)
    pole(w)
    fireman(w)
    B.first(w, "fang", "nose", "eye", "mouth", "whisker", "ear", "head", "paw", "leg", "hat", "manface", "arm", "man", "rung", "ladder", "body", "hackle", "tail", "pot", "wire", "bar", "pole", "roof", "crowd")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(700, 500, 1240).tolist(), "target": at(380, 380, 240).tolist(), "fov": 80},
    "man": {"pos": at(820, -420, 1120).tolist(), "target": at(640, -260, 260).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Mouse", "Time"), ("Butterfly", "Charge"), ("Moth", "Space"))]
HIVES = []
