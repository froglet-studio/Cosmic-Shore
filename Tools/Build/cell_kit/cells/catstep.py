"""A cat on the front step of a very well known front door, and the core's its tummy.

He's the only one in there who's never been voted for.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "catstep"
SEED = 1651
NAME = "He Has Seen Six of Them Off"
DESCRIPTION = "There's a door. Everybody knows the door. There's always about forty people stood opposite in the rain with cameras, and something's happened, somebody's resigned. They've got the lectern out. And it opens. And they all go click click click click, and it's the cat. He'd like to go out. He's had a look at it, and it's raining, and he's sat down on the step. So nobody can shut the door. He was from a dogs' home. He was got in for the rats, there'd been one went past behind somebody on the news. He's on the books, he's got a title. He's had, I think it's three. And there's six of them come up that step, waving, with their husbands and their wives, and there's six of them gone back down it with a box. He doesn't get up. There's a policeman who does the knocker for him. And there was a president's car, it was as long as a bus, it had all the flags on. And he'd gone to sleep underneath it."
SUBJECT = "A living tabby cat, Larry, chief mouser, sitting on the front step of 10 Downing Street."
PARTS = {"nucleus": "Weathervane", "membrane": "Thereismoreofhim", "cytoplasm": ("Rain", "even"), "sky": "Inorderoftail"}
ORIGIN = {
    "maker": "a living tabby cat, and a job going",
    "today": "a policeman who does the knocker",
    "needs": "the step, at about nine in the morning, in the rain",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DOOR, BRASS, CAT = W.TEAMS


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


def cat(w):
    c = at(0, 740, 250); f = W.unit(at(0, -0.14, 0.99)); s, u = hd(w, c, f, (206, 172, 160), 360, (38, 20, 38), lambda i, d: W.BLUE if abs(d[0]) < 0.16 and d[1] < 0.6 or d[1] < -0.45 else CAT); w.part = "cheek"
    for m in (-1, 1):
        ball(w, c + f * 150 + s * m * 46 - u * 50, (s, u, f), (56, 44, 42), 46, (26, 14, 26), lambda i, d: W.BLUE); eye_(w, c + s * m * 84 + u * 34 + f * 144, W.unit(f + s * m * 0.35), u, 62, BRASS); w.part = "whisker"
        for q in range(3):
            rd(w, [c + f * (168 - 12 * i) + s * m * (92 + 27 * i) + u * (-40 + (q - 1) * (6 + 9 * i)) for i in range(7)], 9, 9, 27, W.BLUE)
        w.part = "ear"
        for i in range(6):
            for j in range(-2, 3):
                if abs(j) <= 2.4 * (1 - i / 6):
                    w.plate(hold(c + s * m * (128 + 8 * i) + u * (134 + 28 * i) + s * 30 * j, 500, 1125), f, u, (28, 22, 27), BRASS if j == 0 and i < 4 else CAT)
        w.part = "stripe"; rd(w, [c + s * m * (30 + 0 * i) + u * (110 + 20 * i) + f * (134 - 26 * i) for i in range(4)], 18, 18, 22, BRASS)
        A = curve([at(m * 200, 600, 120), at(m * 480, 420, 100), at(m * 640, 60, 110), at(m * 660, -320, 150), at(m * 520, -590, 220)], 560, 860, 22); tube_(w, A, [(0, 130), (0.3, 140), (0.7, 175), (1, 150)], "cat", 40, 16, lambda t, f1, i, q: BRASS if i % 6 == 5 and q % 7 > 1 else W.BLUE if i % 6 == 4 and q % 7 > 3 else CAT, Z)
        w.part = "paw"; ball(w, at(m * 180, -620, 470), (X, Y, Z), (112, 74, 120), 120, (36, 18, 36), lambda i, d: W.BLUE)
        w.part = "leg"; w.rod(list(curve([at(m * 300, -300, 420), at(m * 240, -440, 450), at(m * 190, -560, 440)], 500, 800, 22)), 110, 90, 22, lambda i, *_: BRASS if i % 4 == 3 else CAT)
    T = curve([at(620, -600, 180), at(760, -640, 330), at(560, -690, 560), at(180, -720, 680), at(-240, -700, 690)], 760, 1020, 23); tube_(w, T, [(0, 58), (0.8, 66), (1, 44)], "tail", 34, 16, lambda t, f1, i, q: W.BLUE if t > 0.88 else BRASS if i % 5 == 4 else CAT, Y)


def door(w):
    for i in range(-6, 7):                                                 # everybody knows the door
        for j in range(17):
            x, y = 74 * i, -640 + 74 * j; p = at(x, y, -560)
            if 600 < np.linalg.norm(p) < 1106:
                e = abs(i) in (1, 5) and 1 <= j <= 11 and j != 6 or (abs(i) in (2, 3, 4) and j in (1, 5, 7, 11)); w.part = "door"; w.plate(p, Z, Y, (69, 30 if e else 14, 69), W.BLUE if e or abs(i) == 6 else DOOR)
    for i in range(15):                                                    # with the fan over it
        a = math.radians(12 * i + 6)
        for k in range(5):
            p = at(0, 560, -500) + ring(a, 130 + 62 * k); w.part = "fan"
            if 500 < np.linalg.norm(p) < 1110:
                w.plate(p, Z, ring(a, 1), (24 if k < 4 else 70, 24, 54), BRASS if k == 4 else W.BLUE)
    for m in (-1, 1):
        for q in range(4):                                                 # and the railings
            x = m * (640 + 92 * q); w.part = "rail"; rd(w, [at(x, -690 + 52 * k, 420 - 60 * q) for k in range(11)], 30, 30, 48, BRASS); w.plate(hold(at(x, -100, 420 - 60 * q), 500, 1090), Z, W.unit(X + Y), (44, 30, 44), BRASS)
        rd(w, [at(m * (600 + 46 * k), -230, 440 - 30 * k) for k in range(9)], 30, 30, 50, BRASS)
        for j in range(20):
            p = at(m * 560, -640 + 74 * j, -470); w.part = "post"
            if 600 < np.linalg.norm(p) < 1106:
                w.plate(p, Z, Y, (80, 40, 68), W.BLUE if j % 5 == 4 else BRASS)
    for y in range(3):                                                     # that's the step
        for i in range(-10, 11):
            for j in range(5):
                p = at(80 * i, -720 - 66 * y, -180 + 80 * j + 150 * y); w.part = "step"
                if np.linalg.norm(p) < 1104:
                    w.plate(p, Y, X, (75, 13, 75), W.BLUE if j == 4 else DOOR)
    b = at(-800, -480, 160); h, s = man_(w, b, 330, W.unit(at(0.4, 0, 0.9)), DOOR, CAT, "man"); w.part = "helmet"
    for j in range(4):
        r = 66 - 13 * j
        for i in range(11):
            a = i / 11 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(h + Y * (52 + 32 * j) + o * r, W.unit(o + Y * 0.3), Y, (math.tau * r / 11 * 0.84, 18, 29), BRASS if j == 0 else DOOR)
    c = at(330, 830, -300); w.part = "lamp"; ball(w, c, (X, Y, Z), (74, 92, 74), 70, (32, 20, 32), lambda i, d: W.BLUE if d[1] < 0.5 else BRASS) if False else ball(w, at(760, 560, -300), (X, Y, Z), (80, 100, 80), 80, (32, 20, 32), lambda i, d: W.BLUE if i % 3 else BRASS)


def build(w):
    cat(w)
    door(w)
    B.first(w, "eye", "whisker", "stripe", "cheek", "ear", "head", "paw", "tail", "leg", "cat", "helmet", "manface", "man", "lamp", "rail", "fan", "post", "step", "door")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 780, 1240).tolist(), "target": at(0, 680, 200).tolist(), "fov": 80},
    "police": {"pos": at(-700, 60, 1160).tolist(), "target": at(-740, -160, 160).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Butterfly", "Space"))]
HIVES = []
