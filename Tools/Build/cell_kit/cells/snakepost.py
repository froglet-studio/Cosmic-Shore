"""Somebody's front door with the core in the letterbox, and a snake that's come through it and gone round twice.

There's a bill as well.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "snakepost"
SEED = 1802
NAME = "There Was No Stamp on It"
DESCRIPTION = "There's a postman in Devon, and he's come to this house, and he's lifted the flap. And something's lifted it back. He's put his hand in, as you do, with a gas bill. And it was cool, he said, and it was going somewhere. And he's looked through. And there was a snake in there, it was four foot, it was all in the letterbox like it was a sleeping bag. It'd got out of next door's. It'd been missing since the August. And it'd found the one place in the street that was the right size. And he's knocked. And she's come to the door, and she's said, is it a parcel? And he said, not as such. He's still got the round. He opens them with a stick now. He puts it in, and he waits, and he says, morning. Just to be on the safe side."
SUBJECT = "a pet snake found curled in a letterbox by a postman"
PARTS = {"nucleus": "Androundthechest", "membrane": "Itwasallverynice", "cytoplasm": ("Leaf", "even"), "sky": "Callboxes"}
ORIGIN = {
    "maker": "a living snake that had been missing since August",
    "today": "a postman with a gas bill",
    "needs": "somebody's front door in Devon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DOOR, POST, SNAKE = W.TEAMS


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


def snake(w):                                                              # it was cool, and it was going somewhere
    Q = []
    for t in np.linspace(0, 1, 60):
        a = math.radians(-50 - 640 * t); r = 600 + 170 * t; Q.append(at(r * math.cos(a), r * math.sin(a) * 0.96, -330 + 760 * t))
    P = W.resample(np.array(Q), 21); n = len(P)
    tube_(w, P, [(0, 34), (0.2, 78), (0.7, 98), (0.94, 74), (1, 62)], "body", 34, 16, lambda t, f, i, q: W.BLUE if i % 9 in (0, 1) or abs(math.cos(f)) > 0.96 and i % 3 == 0 else SNAKE, Z)
    c = P[-1] + W.unit(P[-1] - P[-4]) * 70 + Z * 60; f = W.unit(W.unit(P[-1] - P[-4]) * 0.55 + Z * 0.8 - Y * 0.1); s, u = hd(w, c, f, (108, 76, 128), 170, (29, 25, 29), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > 0 else SNAKE)
    for m in (-1, 1):
        eye_(w, c + s * m * 80 + u * 44 + f * 44, W.unit(s * m + f * 0.8 + u * 0.4), u, 44, DOOR)
        w.part = "tongue"; rd(w, [c + f * (132 + 24 * k) + s * m * max(0, k - 3) * 15 - u * 10 for k in range(5)], 17, 22, 24, POST)
    w.part = "mouth"; rd(w, [c + s * 108 * math.sin(a) * 0.96 + f * 132 * math.cos(a) * 0.99 - u * 22 for a in np.linspace(-1.1, 1.1, 11)], 16, 22, 25, W.BLUE)


def door(w):
    for j in range(17):
        for i in range(13):
            x, y = -480 + 80 * i, -840 + 104 * j; p = at(x, y, -520)
            if np.linalg.norm(p) < 1100 and abs(y) < 860:
                e = i in (0, 12, 6) or j % 5 == 1; w.part = "door"; w.plate(p + (Z * 24 if e else Z * 0), Z, Y, (74, 15, 97), W.BLUE if e and (i + j) % 4 == 0 else DOOR)
    for r, C, th in ((470, DOOR, 36), (520, W.BLUE, 44)):                  # and somebody's lifted it back
        n = int(math.tau * r / 62)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "flap"; w.plate(o * r - Z * 180, Z, o, (math.tau * r / n * 0.9, th, 40), C)
    for m in (-1, 1):
        w.part = "frame"; rd(w, [at(620 * m, -800 + 74 * k, -470) for k in range(23)], 80, 36, 70, lambda k, *_: W.BLUE if k % 6 == 0 else DOOR)
    w.part = "frame"; rd(w, [at(-540 + 72 * k, 900, -440) for k in range(16)], 80, 36, 68, DOOR)
    slab(w, "step", at(0, -900, -60), X * 1000, Z * 620, 14, 8, ANY, lambda i, j: W.BLUE if j in (0, 7) else DOOR, 20)
    slab(w, "mat", at(0, -850, 130), X * 560, Z * 260, 10, 4, ANY, lambda i, j: W.BLUE if i in (0, 9) or j in (0, 3) else POST, 44)
    for m in (-1, 1):                                                      # a plant either side
        for j in range(4):
            for i in range(10):
                a = i / 10 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "pot"; w.plate(at(860 * m, -560 + 42 * j, -230) + o * (56 + 9 * j), o, Y, (36, 30, 38), W.BLUE if j == 3 else POST)
        for i in range(9):
            a = i / 9 * math.tau; w.part = "plant"; rd(w, [at(860 * m, -390, -230) + (X * math.cos(a) + Z * math.sin(a)) * (12 * k) + Y * (40 * k - 2.4 * k * k) for k in range(8)], 34, 24, 38, DOOR, taper=lambda t: 1.2 - 0.7 * t)


def letters(w):                                                            # a gas bill
    for q, (x, y, z, t) in enumerate(((470, 700, 360, 0.3), (-400, 800, 260, -0.4), (-880, 160, 330, 0.5), (-740, -560, 360, 0.2), (300, -760, 420, -0.3), (900, 250, 200, -0.2))):
        a = W.unit(X * math.cos(t) + Y * math.sin(t)); b = W.unit(np.cross(Z, a))
        for i in range(5):
            for j in range(3):
                w.part = "letter"; w.plate(at(x, y, z) + a * 42 * (i - 2) + b * 42 * (j - 1), W.unit(Z + a * 0.25), a, (39, 66, 39), W.BLUE if (i, j) == (4, 2) or abs(i - 2) == 2 - j + 0 else POST)
    h, s = man_(w, at(-800, -700, 60), 420, W.unit(at(0.9, 0.3, 0.2)), POST, DOOR, "man"); w.part = "arm"; rd(w, [at(-720 + 24 * k, -350 + 20 * k, 130) for k in range(8)], 44, 44, 31, lambda k, *_: W.BLUE if k > 6 else POST)


def build(w):
    snake(w)
    door(w)
    letters(w)
    B.first(w, "eye", "tongue", "mouth", "head", "body", "letter", "manface", "arm", "man", "flap", "plant", "pot", "mat", "step", "frame", "door")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, -560, 1180).tolist(), "target": at(-200, -420, 300).tolist(), "fov": 84},
    "flap": {"pos": at(620, 420, 1080).tolist(), "target": at(120, 60, -60).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Gecko", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
