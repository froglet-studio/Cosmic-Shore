"""A cat walking across the weather map with the core for the sun, and the man still going.

It's very nice in the south.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "newscat"
SEED = 1783
NAME = "There Is a Large Area of Something Coming In From the Left"
DESCRIPTION = "There's a man doing the weather, and he's stood in front of the map, and he's got his hand out, he's doing the rain. And there's a cat come on. It lives in the studio, it's not supposed to. And it's walked on at Ireland, it's come across with its tail up, and it's gone right in front of Wales. And he's seen it. He's not stopped, he's a professional. He's said, and there's something moving in from the west. And it's got to the sun, and it's stood over it, and it's had a stretch. It's looked at everybody. There's four million people having their tea. And he's gone, well, that'll be tomorrow, then. And it's gone off at Norfolk. They had more letters about that than they did about the hurricane. He's asked if it could do Thursdays."
SUBJECT = "a cat walking across a television weather map during a live forecast"
PARTS = {"nucleus": "Onesmallstep", "membrane": "Itwaslikethat", "cytoplasm": ("Drop", "even"), "sky": "Vigil"}
ORIGIN = {
    "maker": "a living cat who is not supposed to be in the studio",
    "today": "a man who is a professional",
    "needs": "a television studio with a map in it, just after the news",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MAP, MAN, CAT = W.TEAMS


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
    P = curve([at(-560, 560, 200), at(-300, 640, 200), at(0, 610, 210), at(280, 620, 220), at(450, 640, 230)], 590, 900, 20); tube_(w, P, [(0, 112), (0.3, 140), (0.7, 134), (1, 104)], "body", 36, 26, lambda t, f, i, q: W.BLUE if i % 5 == 4 and math.cos(f) > -0.5 else CAT, Z)
    c = at(610, 700, 330); f = W.unit(at(0.40, -0.40, 0.83)); s, u = hd(w, c, f, (140, 126, 124), 220, (31, 26, 31), lambda i, d: W.BLUE if d[1] > 0.45 and int((d[0] + 1) * 9) % 3 == 0 else CAT)
    for m in (-1, 1):
        eye_(w, c + s * m * 58 + u * 22 + f * 116, W.unit(f + s * m * 0.3), u, 58, MAP)
        for g in range(4):
            w.part = "ear"; rd(w, [c + s * (m * 74 + 25 * (h - 1)) + u * (138 + 24 * g) for h in range(3) if g + abs(h - 1) < 4], 24, 38, 24, CAT, normal=f)
        for g in range(3):
            d = W.unit(s * m + u * (0.2 - 0.25 * g)); w.part = "whisker"; rd(w, [c + s * m * 66 - u * 40 + f * 130 + d * (12 + 24 * k) for k in range(6)], 13, 13, 24, W.BLUE)
    lump(w, c - u * 42 + f * 116, s, u, f, (54, 36, 32), 24, 25, lambda i, d: W.BLUE, "muzzle"); w.part = "nose"; w.plate(c - u * 18 + f * 158, f, u, (26, 24, 20), MAP)
    for x, z, sw in ((-600, 300, -70), (-470, 110, 60), (430, 120, -40), (520, 330, 80)):
        L = curve([at(x, 440, z), at(x + sw * 0.4, 130, z), at(x + sw, -220, z), at(x + sw * 1.7, -520, z)], 490, 950, 22); tube_(w, L, [(0, 88), (0.4, 56), (1, 44)], "leg", 30, 25, lambda t, f1, i, q: W.BLUE if i % 5 == 4 else CAT, Z)
        lump(w, at(x + sw * 1.7 + 16, -555, z + 6), X, Y, Z, (58, 34, 50), 24, 28, lambda i, d: W.BLUE, "paw")
    T = curve([at(-640, 600, 200), at(-790, 680, 200), at(-800, 860, 200), at(-690, 940, 210)], 700, 1100, 20); tube_(w, T, [(0, 54), (1, 38)], "tail", 28, 25, lambda t, f1, i, q: W.BLUE if i % 4 > 1 else CAT, Z)


def weather(w):                                                            # the map, and what's on it
    coast = lambda x, y: math.hypot((x + 20) / 800, (y + 10) / 900) * (1 + 0.16 * math.sin(3 * math.atan2(y, x) + 0.7) + 0.10 * math.sin(7 * math.atan2(y, x)))
    for j in range(29):
        for i in range(29):
            x, y = -924 + 66 * i, -924 + 66 * j; p = at(x, y, -430); k = coast(x, y)
            if np.linalg.norm(p) < 1108 and (k < 1 or (i + j) % 3 == 0):
                w.part = "land" if k < 1 else "sea"; w.plate(p, Z, Y, (60, 22, 60) if k < 1 else (34, 18, 20), W.BLUE if k > 0.86 else MAP)
    for q, (x, y) in enumerate(((770, 210), (-840, 60), (740, -330))):      # a cloud with some rain
        for g, (dx, dy, r) in enumerate(((-80, 0, 62), (0, 36, 84), (86, 0, 62))):
            lump(w, at(x + dx, y + dy, -210), X, Y, Z, (r, r * 0.8, 44), 30, 34, lambda i, d: W.BLUE if d[1] > 0.5 else MAN, "cloud", 34)
        for g in range(4):
            w.part = "rain"; rd(w, [at(x - 90 + 60 * g - 9 * k, y - 82 - 34 * k, -210) for k in range(4)], 22, 30, 30, lambda k, *_: W.BLUE if k == 3 else MAP)
    for i in range(20):                                                    # that's the sun, that is
        a = i / 20 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "ray"; rd(w, [o * (505 + 36 * k) - Z * 120 for k in range(3 if i % 2 else 5)], 40, 28, 34, MAN, normal=Z, taper=lambda t: 1.2 - 0.8 * t)


def man(w):
    h, s = man_(w, at(-860, -640, 210), 560, W.unit(at(0.5, 0, 0.86)), MAN, MAP, "man")
    w.part = "arm"; rd(w, [at(-790 + 30 * k, -180 + 9 * k, 330 + 6 * k) for k in range(9)], 56, 56, 32, lambda k, *_: W.BLUE if k > 6 else MAN)
    for g in range(6):                                                     # in a tie
        w.part = "tie"; w.plate(at(-810 + 2 * g, -110 - 40 * g, 380 + 9 * g), W.unit(at(0.5, 0, 0.86)), Y, (34 + 5 * g, 24, 37), W.BLUE if g % 2 else MAP)
    slab(w, "floor", at(0, -640, 230), X * 1500, Z * 560, 20, 8, ANY, lambda i, j: W.BLUE if j == 7 else MAN, 24)


def build(w):
    cat(w)
    man(w)
    weather(w)
    B.first(w, "eye", "nose", "muzzle", "whisker", "ear", "head", "paw", "leg", "tail", "body", "tie", "arm", "manface", "man", "floor", "rain", "cloud", "ray", "land", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(680, 640, 1240).tolist(), "target": at(400, 540, 260).tolist(), "fov": 80},
    "man": {"pos": at(-840, -160, 1160).tolist(), "target": at(-560, -240, 160).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Mouse", "Charge"), ("Bee", "Space"))]
HIVES = []
