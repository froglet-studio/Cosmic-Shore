"""A gorilla with its arms round a phone as big as a door, and the core's what's on it.

It's going to the next one. It wants the next one. You've to hold it still.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gorillaphone"
SEED = 1849
NAME = "Go Back One, That Was Her Sister"
DESCRIPTION = "There's a gorilla at the zoo and somebody's got their phone out. And he's put it against the glass, he's showing it a picture of a gorilla. And it's sat down. It's come right up. And he's gone to the next one with his finger. And it's looked at him, and it's done it. It's done it with its finger on the glass. So he's given it the next one. And he's stood there twenty five minutes and his arm's gone. He's shown it lady gorillas, he's shown it babies. And it's nudging him. And there's one it doesn't care for and it's gone, next. And his wife's in the cafe. And he got to the end of the gorillas and he'd got on to his holidays. And it's still looking. It was Tenerife. And it's put its big finger on the glass, on one, and it's left it there. It was him. He'd fell asleep with his mouth open."
SUBJECT = "gorilla looking at pictures on a visitor's mobile phone through the glass at a zoo"
PARTS = {"nucleus": "Fromthetop", "membrane": "Doublewindsor", "cytoplasm": ("Splinter", "even"), "sky": "Saysitagain"}
ORIGIN = {
    "maker": "a living gorilla who wants the next one",
    "today": "a man whose arm has gone",
    "needs": "the inside of the glass at a zoo, on a wet Tuesday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GLASS, PHONE, GORILLA = W.TEAMS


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



def gorilla(w):
    c = at(0, 830, 130); f = W.unit(at(0.10, -0.48, 0.87)); s, u = hd(w, c, f, (168, 172, 160), 290, (35, 22, 35), lambda i, d: GORILLA)
    lump(w, c + u * 130 - f * 40, s, u, f, (110, 80, 110), 50, 34, lambda i, d: GORILLA, "crest", 24)
    lump(w, c - u * 62 + f * 128, s, u, f, (104, 72, 70), 60, 30, lambda i, d: W.BLUE, "muzzle", 26)
    for i in range(-3, 4):
        w.part = "brow"; w.plate(c + u * (74 - 1.6 * i * i) + f * (170 - 5 * i * i) + s * 37 * i, W.unit(f + u * 0.3), u, (36, 44, 40), GORILLA)
        w.part = "mouth"; w.plate(c - u * (98 - 1.4 * i * i) + f * (206 - 4 * i * i) + s * 23 * i, f, u, (22, 40, 17), GLASS)
    for m in (-1, 1):
        eye_(w, c + s * m * 58 + u * 24 + f * 166, f, u, 46, GLASS)
        for i in range(6):
            a = i / 6 * math.tau; w.part = "nose"; w.plate(c + s * (m * 30 + 19 * math.cos(a)) + u * (19 * math.sin(a) - 36) + f * 204, f, u, (17, 40, 17), GLASS)
        w.part = "ear"
        for i in range(6):
            a = i / 6 * math.tau; w.plate(c + s * m * (188 + 20 * math.cos(a)) + u * 24 * math.sin(a), f, u, (22, 34, 26), GORILLA)
        A = curve([at(150 * m, 640, -60), at(560 * m, 600, -40), at(850 * m, 230, 20), at(860 * m, -180, 120), at(660 * m, -330, 300)], 560, 1000, 18); tube_(w, A, [(0, 160), (0.45, 142), (0.8, 108), (1, 76)], "arm", 40, 11, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else GORILLA, Z)
        for g in range(4):                                                 # it's done it with its finger
            w.part = "finger"; p0 = A[-1] + at(-20 * m, 60 - 46 * g, 60); rd(w, [p0 + at(-31 * m * k, 0, 24 * math.sin(k * 0.5)) for k in range(6 if g else 9)], 42, 44, 30, lambda k, *_, L=(6 if g else 9): W.BLUE if k == L - 1 else GORILLA)


def phone(w):
    hw, hh = 500, 560
    E = [at(-hw, -hh, 250), at(hw, -hh, 250), at(hw, hh, 250), at(-hw, hh, 250)]
    for q in range(4):
        a, b = E[q], E[(q + 1) % 4]; n = int(np.linalg.norm(b - a) / 56); t = W.unit(b - a); o = W.unit(np.cross(t, Z))
        for i in range(n):
            p = a + (b - a) * (i + 0.5) / n
            for g in range(2):
                w.part = "case"; w.plate(p + o * (44 * g), Z, t, (42, 70, 53), W.BLUE if g == 0 else PHONE)
    for i in range(12):
        a = i / 12 * math.tau; w.part = "button"; w.plate(at(46 * math.cos(a), -hh + 66 + 46 * math.sin(a), 290), Z, at(math.cos(a), math.sin(a), 0), (22, 40, 34), PHONE)
    for q in range(5):                                                     # it's going to the next one
        for i in range(4):
            for j in range(3):
                x = -384 + 192 * q; p = at(x + 38 * (i - 1.5), -640 + 38 * (j - 1), 520 - 0.0006 * x * x); w.part = "picture"
                if np.linalg.norm(p) < 1100:
                    w.plate(p, W.unit(at(0, 0.5, 0.87)), Y, (36, 40, 36), W.BLUE if i in (0, 3) or j == 2 else PHONE)


def glass(w):
    h, s = man_(w, at(-700, -640, 560), 420, W.unit(at(0.75, 0.5, 0.2)), PHONE, GLASS, "man"); w.part = "arm2"; rd(w, [h - Y * 120 + at(32 * k, 14 * k, -22 * k) for k in range(7)], 48, 46, 40, lambda k, *_: W.BLUE if k == 6 else PHONE)
    for j in range(5):
        r = 560 + 108 * j; n = int(math.tau * r / 104)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 760; w.part = "floor"
            if np.linalg.norm(p) < 1110:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, 14, 100), W.BLUE if (i + 2 * j) % 7 == 0 else GLASS)
    for x in (-940, 940):                                                  # inside the glass
        w.part = "frame"; rd(w, [p for p in (at(x, -520 + 60 * k, -120) for k in range(18)) if np.linalg.norm(p) < 1100], 60, 50, 57, lambda k, *_: W.BLUE if k % 4 == 0 else GLASS, normal=Z)


def build(w):
    gorilla(w)
    phone(w)
    glass(w)
    B.first(w, "eye", "nose", "mouth", "brow", "muzzle", "crest", "ear", "head", "finger", "button", "case", "picture", "arm", "manface", "arm2", "man", "frame", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 840, 1240).tolist(), "target": at(60, 680, 160).tolist(), "fov": 74},
    "man": {"pos": at(-560, -160, 1240).tolist(), "target": at(-380, -260, 260).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Butterfly", "Time"), ("Mouse", "Charge"), ("Bee", "Space"))]
HIVES = []
