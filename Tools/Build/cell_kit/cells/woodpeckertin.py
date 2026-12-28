"""A woodpecker on the side of a chimney giving the metal cowl a good hammering, and the core's the cowl.

It's half past four in the morning.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "woodpeckertin"
SEED = 1815
NAME = "A Tree Does Not Carry Like That"
DESCRIPTION = "There's a woodpecker, and what he does, he knocks on a tree to tell everybody he's there. It isn't for food, it's like ringing a bell. And you want one that's got a nice sound to it. And he's tried all the trees. And he's found this lady's chimney. It's got a tin cowl on the top. And he's gone up at half past four in the morning and he's given it one go. And he's stopped. He couldn't believe it. They heard that in Kettering. And he's gone at it, he does twenty a second, and she's come out of bed, she thought it was the boiler. She thought it was a machine gun. And she's stood on the lawn in her nightie, and he's had a look at her, and done it again. And every lady woodpecker for nine mile's heard it. He's had to turn some of them down."
SUBJECT = "a woodpecker drumming on a metal chimney cowl at dawn"
PARTS = {"nucleus": "Dontwakehim", "membrane": "Geese", "cytoplasm": ("Spark", "even"), "sky": "Dawn"}
ORIGIN = {
    "maker": "a living woodpecker who has tried all the trees",
    "today": "a lady on a lawn in her nightie",
    "needs": "a roof near Kettering, at half past four",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROOF, TIN, WOODPECKER = W.TEAMS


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


def pecker(w):
    P = curve([at(-700, -430, 160), at(-810, -120, 170), at(-820, 220, 180), at(-740, 480, 190)], 690, 960, 20); tube_(w, P, [(0, 74), (0.35, 150), (0.75, 150), (1, 104)], "body", 37, 25, lambda t, f, i, q: W.BLUE if i % 5 == 0 and math.cos(f) > -0.2 else WOODPECKER, X)
    N = curve([at(-740, 480, 190), at(-690, 610, 200), at(-620, 690, 210)], 700, 1000, 18); tube_(w, N, [(0, 104), (1, 92)], "neck", 32, 25, lambda t, f, i, q: WOODPECKER, X)
    c = at(-590, 700, 240); tip = at(-300, 470, 250); f = W.unit(tip - c); s, u = hd(w, c, f, (116, 118, 134), 210, (30, 26, 30), lambda i, d: W.BLUE if abs(d[1] + 0.15) < 0.16 else WOODPECKER)
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 34 + f * 52, W.unit(s * m + f * 0.5), u, 50, ROOF)
    for k in range(10):
        r = 40 * (1 - 0.075 * k)
        for i in range(6):
            a = i / 6 * math.tau; o = s * math.cos(a) + u * math.sin(a); p = c + f * (130 + 25 * k) + o * r; w.part = "bill"
            if np.linalg.norm(p) > 470:
                w.plate(p, o, f, (math.tau * r / 6 * 0.86, 28, 24), W.BLUE)
    for g in range(5):                                                     # a red hat on
        d = W.unit(u - f * (0.05 + 0.42 * g)); w.part = "crest"; rd(w, [c + d * (112 + 25 * k) - f * 6 * k for k in range(4)], 36, 30, 24, lambda k, *_: W.BLUE if k == 3 else WOODPECKER, normal=s)
    for g in range(5):
        w.part = "wing"; rd(w, [at(-900 + 44 * g + 5 * k, 330 - 46 * k, 362 + 3 * g) for k in range(15 - g)], 42, 32, 44, lambda k, *_, g=g: W.BLUE if (k + g) % 3 == 0 else WOODPECKER, normal=W.unit(Z - X * 0.5))
    for q in range(5):                                                     # he sits on this
        d = W.unit(at(0.42 + 0.09 * (q - 2), -0.90, 0.02)); w.part = "tail"; rd(w, [at(-690 + 16 * (q - 2), -470, 160 + 30 * (q - 2)) + d * 36 * k for k in range(9)], 34, 30, 34, lambda k, *_: W.BLUE if k in (3, 6) else WOODPECKER)
    for y in (130, -190):
        for g in range(4):
            w.part = "claw"; rd(w, [at(-660 + 30 * k, y + 32 * (g - 1.5) * (1 + 0.1 * k), 230) for k in range(6)], 25, 34, 28, lambda k, *_: W.BLUE if k > 3 else WOODPECKER)


def cowl(w):                                                               # they heard that in Kettering
    for q in range(16):
        a = q / 16 * math.tau; w.part = "vane"; o = X * math.cos(a) + Z * math.sin(a)
        rd(w, [(o * math.cos(b) + Y * math.sin(b)) * 505 + np.cross(Y, o) * 90 * b for b in np.linspace(-0.92, 0.62 if abs(math.cos(a) + 0.7) < 0.5 and math.sin(a) > -0.2 else 0.95, 15)], 44, 26, 58, lambda k, *_, q=q: W.BLUE if q % 4 == 0 else TIN)
    for y, r, n in ((452, 270, 26), (500, 170, 16), (-450, 320, 28), (-500, 350, 30)):
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "cap"; w.plate(o * r + Y * y, W.unit(o + Y * (0.8 if y > 0 else 0)), Y, (math.tau * r / n * 0.9, 34, 52), W.BLUE if y in (500, -450) else TIN)
    c = at(-300, 440, 260)
    for g in range(6):                                                     # twenty a second
        r = 90 + 84 * g; n = max(6, int(math.radians(120) * r / 52)); w.part = "ring"; rd(w, [c + (X * math.cos(a) + Y * math.sin(a)) * r + Z * (60 + 34 * g) for a in np.linspace(math.radians(-6), math.radians(114), n) if np.linalg.norm(c + (X * math.cos(a) + Y * math.sin(a)) * r + Z * (60 + 34 * g)) < 1110], 24, 34, 48, lambda k, *_, g=g: W.BLUE if (k + g) % 3 == 0 else TIN, normal=Z)


def roof(w):
    for j in range(8):
        for i in range(24):
            a = (i + 0.5 * (j % 2)) / 24 * math.tau; o = X * math.cos(a) + Z * math.sin(a); R = 380; p = o * R * (1.0 + (0.16 if j in (0, 1) else 0)) + Y * (-580 - 54 * j); w.part = "stack"
            if np.linalg.norm(p) < 1080:
                w.plate(p, o, Y, (math.tau * R / 24 * 0.9, 16, 48), W.BLUE if j == 0 or (i + 3 * j) % 9 == 0 else ROOF)
    for m in (-1, 1):                                                      # tiles
        for j in range(9):
            for i in range(13):
                p = at((420 + 74 * j) * m, -640 - 44 * j * 0.62 - 20, -540 + 92 * i + 40 * (j % 2)); w.part = "tile"
                if np.linalg.norm(p) < 1105:
                    w.plate(p, W.unit(Y + X * 0.55 * m), Z, (80, 14, 86), W.BLUE if (i + 2 * j) % 7 == 0 else ROOF)
    h, s = man_(w, at(840, -560, 440), 230, W.unit(at(-0.75, 0.55, -0.1)), ROOF, ROOF, "lady")
    w.part = "aerial"; rd(w, [at(700, -560 + 44 * k, -430) for k in range(24)], 24, 28, 42, ROOF)
    for q in range(6):
        w.part = "aerial"; rd(w, [at(700 + 34 * (k - 3), 200 + 52 * q, -430) for k in range(7 - q % 2)], 18, 24, 33, lambda k, *_: W.BLUE if k in (0, 6) else ROOF)


def build(w):
    pecker(w)
    cowl(w)
    roof(w)
    B.first(w, "eye", "bill", "crest", "head", "claw", "wing", "neck", "tail", "body", "ring", "cap", "vane", "ladyface", "lady", "aerial", "stack", "tile")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-300, 680, 1260).tolist(), "target": at(-420, 480, 220).tolist(), "fov": 78},
    "stack": {"pos": at(520, -260, 1140).tolist(), "target": at(160, -420, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Swallow", "Time"), ("Moth", "Charge"), ("Bee", "Space"))]
HIVES = []
