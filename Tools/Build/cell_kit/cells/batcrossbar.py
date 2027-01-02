"""A big fruit bat hanging off the crossbar with its wings half open, and the core's the football.

It's nil nil. Nobody's allowed to take the corner.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "batcrossbar"
SEED = 1690
NAME = "They Have Had to Stop the Match"
DESCRIPTION = "It's the second half. It's quite a good match. And something's come over the stand, and the goalie's gone, what's that, and it's hung itself up on the crossbar. It's a bat. It's as big as a cat. It's got a little fox's face and it's upside down, and it's looking at him. And he's looking at the referee. There's nothing in the book. If it was a dog you'd run after it. So they've all come over, both lots, they've all got their hands on their hips. And one of them says, get a stick, and one of them says, you get a stick. And the bat's opened one wing and had a bit of a wash. There's eleven thousand people there and you could hear it washing. And after nine minutes it's let go, and it's dropped, like they do, and gone right down the middle of the pitch and out over the car park. And everybody clapped. It was the best run of the night. It didn't finish nil nil either, but nobody remembers."
SUBJECT = "A flying fox, Pteropus fruit bat, hanging upside down from the crossbar of a goal and holding up a football match while the referee and players wait."
PARTS = {"nucleus": "Hemeanttodothat", "membrane": "Goodevening", "cytoplasm": ("Grain", "even"), "sky": "Thelastoneup"}
ORIGIN = {
    "maker": "a living fruit bat, and a goal",
    "today": "a referee with nothing in the book",
    "needs": "a football ground, in the second half",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PITCH, GOAL, BAT = W.TEAMS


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


def bat(w):
    P = curve([at(0, 860, 190), at(0, 740, 230), at(0, 620, 270)], 560, 1000, 20); tube_(w, P, [(0, 84), (0.5, 132), (1, 112)], "bat", 34, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else BAT, X)
    c = at(0, 560, 350); f = W.unit(at(0.16, -0.40, 0.90)); s, u = hd(w, c, f, (92, 84, 96), 150, (31, 28, 31), lambda i, d: W.BLUE if i % 15 == 0 else BAT); w.part = "snout"; rd(w, [c + f * (92 + 19 * k) for k in range(5)], 62, 56, 19, lambda k, *_: GOAL if k == 4 else W.BLUE if k == 1 else BAT, taper=lambda t: 1.15 - 0.55 * t)
    for m in (-1, 1):                                                      # it's upside down, and it's looking at him
        eye_(w, c + s * m * 58 - u * 24 + f * 66, W.unit(f + s * m * 0.7), u, 38, PITCH); w.part = "ear"; rd(w, [c + s * m * (62 + 9 * k) - u * (70 + 21 * k) for k in range(5)], 58, 30, 21, lambda k, *_: W.BLUE if k == 4 else BAT, normal=f, taper=lambda t: 1.1 - 0.7 * t)
        w.part = "foot"; rd(w, [at(44 * m, 870 + 21 * k, 180) for k in range(5)], 38, 38, 21, GOAL)
        e = at(150 * m, 760, 210); k0 = at(470 * m, 850, 210); tip = at(880 * m, 610, 190); w.part = "arm"; rd(w, list(curve([e, k0], 500, 1110, 22)) + list(curve([k0, tip], 500, 1110, 22)), 46, 44, 22, lambda k, *_: W.BLUE if k % 8 == 0 else BAT)
        for q in range(5):                                                 # it's opened one wing and had a bit of a wash
            b = [at(170 * m, 700, 230), at(300 * m, 400, 270), at(520 * m, 220, 290), at(730 * m, 180, 270), at(870 * m, 330, 230)][q]; w.part = "finger"; rd(w, list(curve([k0 - Y * 40, b], 500, 1100, 23)), 28, 30, 23, W.BLUE)
        for i in range(22):
            for j in range(16):
                x = 165 + 33 * i; top = 740 + 90 * min(1, (x - 150) / 320) - 0.0024 * max(0, x - 470) ** 2 * 0.62; low = 660 - 1.02 * (x - 165) + 0.00092 * (x - 165) ** 2 + 34 * abs(math.sin((x - 165) / 62)); y = top - 34 * j - 20; p = at(m * x, y, 235 + 26 * math.sin(x / 90)); w.part = "wing"
                if y > low and np.linalg.norm(p) < 1100 and np.linalg.norm(p) > 500:
                    w.plate(p, W.unit(Z + X * 0.2 * m), Y, (29, 22, 30), W.BLUE if j == 0 else BAT)


def goal(w):
    w.part = "bar"; rd(w, [at(-820 + 41 * k, 985 - 0.00052 * (-820 + 41 * k) ** 2, 160) for k in range(41)], 50, 50, 41, lambda k, *_: W.BLUE if k % 6 == 0 else GOAL)
    for m in (-1, 1):
        w.part = "post"; rd(w, [at(850 * m, 600 - 40 * k, 160) for k in range(31)], 50, 50, 40, lambda k, *_: W.BLUE if k % 6 == 0 else GOAL)
        for j in range(12):
            w.part = "net"; rd(w, [at(850 * m, 560 - 95 * j, 110 - 48 * k) for k in range(12)], 24, 24, 47, GOAL)
        for k in range(5):
            rd(w, [at(850 * m, 580 - 48 * j, 80 - 110 * k) for j in range(25)], 24, 24, 47, W.BLUE if k == 2 else GOAL)
    for i in range(-8, 9):
        rd(w, [at(100 * i, 620 - 50 * j, -580) for j in range(27)], 24, 24, 49, GOAL if i % 4 else W.BLUE)
    for j in range(13):
        rd(w, [at(-800 + 50 * i, 600 - 100 * j, -606) for i in range(33)], 24, 24, 49, GOAL if j % 4 else W.BLUE)


def pitch(w):
    for i in range(-14, 15):
        for j in range(-8, 15):
            p = at(76 * i, -640 + 0.00006 * (76 * i) ** 2, 76 * j); w.part = "pitch"
            if 500 < np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (72, 13, 72), W.BLUE if j in (2, 9) or (abs(i) == 9 and 2 < j < 9) else PITCH)
    for q, (x, z, C) in enumerate(((-600, 620, PITCH), (-380, 800, GOAL), (420, 790, PITCH), (640, 580, GOAL))):   # they've all got their hands on their hips
        b = at(x, -610, z); man_(w, b, 260 + 20 * (q % 2), W.unit(at(-x, 900, -z)), C, BAT, "man")


def build(w):
    bat(w)
    goal(w)
    pitch(w)
    B.first(w, "eye", "snout", "ear", "foot", "head", "arm", "finger", "bat", "wing", "bar", "post", "manface", "man", "net", "pitch")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 520, 1260).tolist(), "target": at(20, 560, 240).tolist(), "fov": 76},
    "wing": {"pos": at(-760, 640, 1080).tolist(), "target": at(-380, 520, 220).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Moth", "Time"), ("Gull", "Charge"), ("Beetle", "Space"))]
HIVES = []
