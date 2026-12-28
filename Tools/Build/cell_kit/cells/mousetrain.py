"""Two mice standing up on an underground platform with their hands on each other's shoulders, over the core, and it's a crumb.

It's a very good crumb.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mousetrain"
SEED = 1617
NAME = "He Saw It First"
DESCRIPTION = "It's five to one, and the last one's gone. There's a man been lying down on his front on the platform every night for a week with a camera, he's had his lunch trodden on. People think he's not well. And he's waiting for the mice. There's a lot of mice, they're the same colour as everything else, they've lived down here for a hundred and fifty years and they've never seen a field. And somebody's had a pasty. There's one comes out from under the machine and there's one from behind the bin, and they get there both at the same moment. And there's a crumb. And they're both of them very polite and then they aren't. They're up on their back legs, they've got hold of each other, it looks like two men outside a pub. It went on for a fifth of a second. And he got it. And then the one on the left got the crumb, and they both went off, and there wasn't anybody on the platform at all except a man lying down."
SUBJECT = "Two living house mice fighting over a crumb on a London Underground station platform."
PARTS = {"nucleus": "Movealongplease", "membrane": "Cilia", "cytoplasm": ("Splinter", "even"), "sky": "Notafool"}
ORIGIN = {
    "maker": "living mice, and a bit of a pasty",
    "today": "a man lying on his front",
    "needs": "an underground platform, after the last train",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PLATFORM, POSTER, MOUSE = W.TEAMS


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


def mouse(w, m, dy):
    look = lambda t, f, i, q: W.BLUE if i % 8 == 7 else MOUSE
    P = curve([at(640 * m, -540, 40), at(730 * m, -300, 60), at(700 * m, 40, 90), at(560 * m, 370 + dy, 130), at(440 * m, 530 + dy, 160)], 640, 830, 22); tube_(w, P, [(0, 130), (0.25, 215), (0.6, 168), (0.85, 112), (1, 92)], "mouse", 38, 6, look, Z)
    c = at(390 * m, 610 + dy, 200); f = W.unit(at(-0.80 * m, -0.10 + 0.0016 * dy, 0.58)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (116, 112, 146), 220, (34, 8, 34), lambda i, d: W.BLUE if i % 12 == 0 else MOUSE); w.part = "snout"; w.rod([c + f * (130 + 19 * i) - u * (18 + 2 * i) for i in range(4)], 82, 70, 19, lambda i, *_: MOUSE, taper=lambda t: 1.1 - 0.5 * t); w.part = "nose"; w.plate(c + f * 206 - u * 20, f, s, (34, 22, 30), POSTER)
    for g in (-1, 1):
        eye_(w, c + s * g * 98 + u * 38 + f * 52, W.unit(s * g + u * 0.3 + f * 0.4), u, 46, POSTER); w.part = "ear"; e = hold(c + s * g * 108 + u * 128 - f * 50, 500, 1040); n = W.unit(f * 0.8 + s * g * 0.5)
        disc_(w, e, n, 104, W.BLUE, "earin", 12, 16)
        w.part = "ear"; k1 = W.unit(np.cross(n, Y)); k2 = np.cross(k1, n)
        for i in range(16):
            a = i / 16 * math.tau; o = k1 * math.cos(a) + k2 * math.sin(a); p = e + o * 118
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(n + o * 0.3), o, (42, 24, 32), MOUSE)
        for q in range(3):
            w.part = "whisker"; w.rod([c + f * 170 + s * g * (44 + 24 * i) + u * (12 * (q - 1) * (0.5 + 0.4 * i)) for i in range(5)], 10, 10, 23, W.BLUE)
        A = curve([at(600 * m, 330 + dy, 130 + 110 * g), at(400 * m, 440 + dy * 0.6, 260 + 110 * g), at(180 * m, 470 + 40 * g * m, 260 + 90 * g)], 540, 900, 20); w.part = "arm"; w.rod(list(A), 56, 52, 20, lambda i, *_: W.BLUE if i > len(A) - 4 else MOUSE, taper=lambda t: 1.3 - 0.5 * t)
        F = [at((650 - 34 * i) * m, -650 - 2 * i, 40 + 130 * g + 6 * i) for i in range(7)]; w.part = "foot"; rd(w, F, 70, 36, 34, lambda i, *_: W.BLUE if i > 4 else MOUSE)
    T = curve([at(720 * m, -560, -60), at(900 * m, -480, -90), at(1000 * m, -250, -60), at(950 * m, 60, -20), at(1000 * m, 260, 40)], 880, 1070, 24); w.part = "tail"; w.rod(list(T), 40, 38, 24, lambda i, *_: W.BLUE if i % 4 == 3 else MOUSE, taper=lambda t: 1.3 - 0.8 * t)


def platform(w):
    for i in range(-14, 15):
        for j in range(11):
            p = at(72 * i, -700, -330 + 72 * j); w.part = "edge" if j == 9 else "platform"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (68, 14, 68), W.BLUE if j == 9 else POSTER if i % 5 == 0 else PLATFORM)
        for j in range(4):
            p = at(72 * i, -744 - 56 * j, 430); w.part = "front"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Z, X, (68, 13, 50), W.BLUE if (i + j) % 3 == 0 else PLATFORM)
    for k in range(4):                                                     # and the roof goes round
        z = -330 + 170 * k
        for i in range(27):
            a = math.pi * (0.10 + 0.80 * i / 26); p = at(1040 * math.cos(a), 980 * math.sin(a), z); w.part = "arch"
            if np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(at(math.cos(a), math.sin(a), 0)), Z, (104, 14, 74), POSTER if (i + k) % 4 == 0 else PLATFORM)
    for q in (-1, 1):                                                      # somebody's holiday
        for i in range(-3, 4):
            for j in range(-2, 3):
                p = at(300 * q + 62 * i, 150 + 74 * j, -640); w.part = "poster"; w.plate(p, Z, Y, (58, 40, 70), W.BLUE if abs(i) == 3 or abs(j) == 2 else POSTER)
    for i in range(34):                                                    # the sign
        a = i / 34 * math.tau; w.part = "sign"; w.plate(at(170 * math.cos(a), 850 + 170 * math.sin(a), 120), Z, X * math.cos(a) + Y * math.sin(a), (30, 30, 62), POSTER)
    for i in range(-4, 5):
        w.part = "sign"; w.plate(at(62 * i, 850, 160), Z, X, (58, 26, 72), W.BLUE if i % 2 == 0 else POSTER)
    b = at(-140, -640, 560) if False else at(60, -656, 330); w.part = "man"; w.rod([b + at(34 * i, 0, 0) for i in range(-6, 5)], 100, 62, 33, lambda i, *_: W.BLUE if i == 5 else POSTER); ball(w, b + at(210, 30, 0), (X, Y, Z), (46, 48, 46), 34, (26, 16, 26), lambda i, d: MOUSE); w.part = "camera"; w.plate(b + at(300, 24, 0), X, Y, (56, 60, 56), POSTER); w.rod([b + at(340 + 18 * i, 24, 0) for i in range(3)], 40, 40, 17, W.BLUE)


def build(w):
    mouse(w, 1, 0)
    mouse(w, -1, 60)
    platform(w)
    B.first(w, "nose", "eye", "whisker", "snout", "earin", "ear", "head", "arm", "foot", "tail", "mouse", "sign", "camera", "man", "poster", "edge", "platform", "front", "arch")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "faces": {"pos": at(0, 640, 1150).tolist(), "target": at(0, 560, 200).tolist(), "fov": 88},
    "man": {"pos": at(200, -360, 1100).tolist(), "target": at(100, -620, 320).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
