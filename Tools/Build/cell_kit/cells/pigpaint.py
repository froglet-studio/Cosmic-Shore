"""A pig with a brush in its mouth and a canvas as tall as the sky, and the core for the first thing it put on it.

It won't say what it is.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigpaint"
SEED = 1750
NAME = "She Says It Is Finished When It Is Finished"
DESCRIPTION = "There's a pig in South Africa, and she was going to be sausages, and a lady's got her out of it and taken her home. And she's put all sorts in the shed with her for something to do. There's a ball, there's a bucket. And there's a paintbrush got left in there, and she's eaten the ball. And she's kept the brush. So they've put a bit of paper up. And she's gone at it, up and down, a bit of a flick at the end. Then she's stood back from it. She's got her head on one side. And she's gone back and put one more bit on. And they sell them. There's people have got one in the hall. She signs it with her nose, they put a bit of beetroot on it. And somebody's asked her what it means. Well, she's a pig. She's looked at him, and she's got some on his shoes."
SUBJECT = "a painting pig, Pigcasso, a rescued sow in South Africa who paints with a brush in her mouth"
PARTS = {"nucleus": "Mindyourback", "membrane": "Secondcoat", "cytoplasm": ("Petal", "even"), "sky": "Notoverinthestalls"}
ORIGIN = {
    "maker": "a living pig who paints",
    "today": "a lady who holds the paper",
    "needs": "a shed in the Cape, with the light on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CANVAS, PAINT, PIG = W.TEAMS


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

def pig(w):
    P = curve([at(-560, -900, 120), at(-800, -640, 90), at(-850, -300, 90), at(-800, 20, 150), at(-740, 220, 270)], 560, 1000, 21)
    tube_(w, P, [(0, 150), (0.25, 235), (0.6, 215), (1, 150)], "body", 44, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else PIG, Z)
    c = at(-690, 400, 380); f = W.unit(at(0.95, 0.10, 0.28)); s, u = hd(w, c, f, (172, 178, 172), 280, (36, 26, 36), lambda i, d: W.BLUE if i % 23 == 0 else PIG)
    for k in range(5):                                                     # the long part of her face
        r = 116 - 7 * k; n = 15
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "snout"; w.plate(c - u * 28 + f * (140 + 31 * k) + o * r, o, f, (math.tau * r / n * 0.86, 24, 28), W.BLUE if k == 3 else PIG)
    n0 = c - u * 28 + f * 306; w.part = "nose"
    for r, n, k in ((62, 13, 30), (24, 6, 26)):
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.plate(n0 + o * r, f, o, (math.tau * r / n * 0.86, 24, k), PAINT if r == 24 else PIG)
    for m in (-1, 1):
        e = c + s * m * 140 + u * 44 + f * 122; o = W.unit(e - c); eye_(w, e + o * 22, o, u, 62, CANVAS)
        for j in range(5):                                                 # ears that fall over
            for i in range(5 - j):
                p = c + s * m * (92 + 22 * j) + u * (150 + 34 * j - 5 * j * j) + f * (10 + 26 * j) + f * (i - (4 - j) / 2) * 34; w.part = "ear"; w.plate(p, W.unit(s * m + f * 0.3), u, (31, 24, 33), W.BLUE if j == 0 else PIG) if np.linalg.norm(p) < 1112 else None
    B0 = n0 - u * 66 - f * 60 + Z * 90; T = at(60, 800, 330); w.part = "brush"; V = [B0 + (T - B0) * k / 15 for k in range(16)]
    rd(w, V, 58, 58, np.linalg.norm(T - B0) / 15, lambda k, *_: CANVAS if k in (10, 11) else PAINT if k > 11 else W.BLUE, taper=lambda t: 0.9 if t < 0.72 else 1.5)
    for q, (a, b) in enumerate(((at(-560, -60, 330), at(-480, -330, 480)), (at(-900, -120, 330), at(-820, -420, 440)))):
        w.part = "trotter"; rd(w, [a + (b - a) * k / 9 for k in range(10)], 74 - 8 * q, 66, 30, lambda k, *_: W.BLUE if k > 7 else PIG)
    w.part = "tail"; rd(w, [at(-1000 - 14 * math.sin(k * 0.9), -560 + 22 * k, 60 + 40 * math.cos(k * 0.9)) for k in range(9)], 24, 24, 26, PIG)


def picture(w):                                                            # up and down, with a flick at the end
    slab(w, "paper", at(170, 60, -260), X * 1360, Y * 1500, 17, 19, lambda p: True, lambda i, j: W.BLUE if i in (0, 16) or j in (0, 18) else CANVAS, 14)
    for q, (r, a0, a1, wd) in enumerate(((520, 50, 300, 74), (626, -75, 110, 70), (735, -40, 62, 72), (740, 185, 225, 66))):
        n = int(math.radians(a1 - a0) * r / 40); w.part = "stroke"
        rd(w, [at(20 + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), -40 - 50 * q) for i in range(n + 1)], wd, 24, 36, lambda k, *_, q=q: W.BLUE if q == 1 and k % 3 == 2 else PAINT, normal=Z, taper=lambda t: 0.5 + 0.9 * math.sin(math.pi * min(1, t + 0.1)))
    for m in (-1, 1):
        w.part = "easel"; rd(w, [at(170 + 420 * m + 5 * m * k, 830 - 45 * k, -340) for k in range(38)], 44, 40, 42, lambda k, *_: W.BLUE if k % 9 == 8 else CANVAS)


def shed(w):
    for q, (x, z) in enumerate(((640, 420), (380, 560), (120, 640))):      # three pots of it
        for j in range(4):
            for i in range(16):
                a = i / 16 * math.tau; p = at(x + 92 * math.cos(a), -850 + 44 * j, z + 92 * math.sin(a)); w.part = "pot"; w.plate(p, W.unit(at(math.cos(a), 0, math.sin(a))), Y, (31, 24, 38), W.BLUE if j == 3 else PAINT if (q + j) % 2 else CANVAS) if np.linalg.norm(p) < 1112 else None
    man_(w, at(830, -420, 210), 420, W.unit(at(-0.8, 0.1, 0.6)), PAINT, PIG, "lady")


def build(w):
    pig(w)
    picture(w)
    shed(w)
    B.first(w, "eye", "nose", "snout", "ear", "head", "brush", "trotter", "tail", "stroke", "body", "ladyface", "lady", "pot", "easel", "paper")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "pig": {"pos": at(-120, 300, 1180).tolist(), "target": at(-560, 280, 240).tolist(), "fov": 84},
    "pots": {"pos": at(560, -420, 1180).tolist(), "target": at(330, -600, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
