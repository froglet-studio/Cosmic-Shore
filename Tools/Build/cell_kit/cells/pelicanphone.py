"""A pelican stood there with the core for its belly, and it's ringing.

It's got its chin on its chest. It's having a look.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pelicanphone"
SEED = 1817
NAME = "It Is Going Through to His Voicemail"
DESCRIPTION = "There's a feller on the pier and he's took his phone out to do a picture of a pelican. And it's had it. It didn't even chew. It's gone down in one. And he's stood there with his hand still up. So he's borrowed his wife's phone and he's rung it. And everybody's gone quiet. And the pelican's rung. It was the theme off a cowboy film. And it's looked down at itself. And it's looked at him, like it might be for him. And it's gone on ringing. And then it's stopped, and it's gone to the message, and you could just hear him, from inside, saying he can't get to the phone right now. And they rang the vet. He said, it'll come out by itself, give it a day. And the feller said, what do I do till then. And the vet said, well, have you anything important on."
SUBJECT = "a pelican that swallowed a mobile phone which is ringing inside it"
PARTS = {"nucleus": "Otherwayround", "membrane": "Geese", "cytoplasm": ("Fishbone", "even"), "sky": "Shallows"}
ORIGIN = {
    "maker": "a living pelican that thinks it might be for you",
    "today": "a feller with his hand still up",
    "needs": "a pier, on a day with a lot of people on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PIER, RINGING, PELICAN = W.TEAMS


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


def pelican(w):
    for m in (-1, 1):                                                      # and it's gone down in one
        S = curve([at(-90 * m, 640, -40), at(-430 * m, 560, -40), at(-650 * m, 220, -30), at(-640 * m, -170, -20), at(-420 * m, -480, 0), at(-90 * m, -620, 20)], 560, 860, 20); tube_(w, S, [(0, 110), (0.4, 134), (1, 104)], "body", 40, 11, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else PELICAN, Z)
        for g in range(7):
            w.part = "wing"; rd(w, [at((560 + 58 * g + 14 * math.sin(k * 0.3)) * m, 470 - 40 * g - 58 * k, 110 - 22 * g) for k in range(15 - g)], 54, 26, 54, lambda k, *_, g=g: W.BLUE if k > 12 - g or g == 0 and k % 3 == 0 else PELICAN, normal=Z)
        L = curve([at(210 * m, -650, 40), at(230 * m, -790, 50), at(230 * m, -900, 60)], 600, 1010, 20); tube_(w, L, [(0, 52), (1, 36)], "leg", 28, 28, lambda t, a, i, q: W.BLUE if i % 3 == 0 else PELICAN, Z)
        for g in range(3):
            d = W.unit(at(0.55 * (g - 1), 0, 1)); w.part = "foot"; rd(w, [at(230 * m, -930, 70) + d * 34 * k for k in range(6)], 52, 32, 32, lambda k, *_: W.BLUE if k == 5 else PELICAN, normal=Y, taper=lambda t: 0.7 + 0.6 * t)
    N = curve([at(-110, 640, -40), at(-250, 760, -20), at(-190, 910, 40), at(-20, 920, 110)], 640, 1060, 18); tube_(w, N, [(0, 104), (0.5, 72), (1, 72)], "neck", 32, 18, lambda t, a, i, q: W.BLUE if i % 5 == 0 else PELICAN, Z)
    c = at(60, 870, 210); f = W.unit(at(0.70, -0.62, 0.40)); s, u = hd(w, c, f, (106, 106, 124), 180, (30, 25, 30), lambda i, d: PELICAN)
    for m in (-1, 1):
        eye_(w, c + s * m * 80 + u * 26 + f * 44, W.unit(s * m + f * 0.3 + u * 0.2), u, 52, PIER)
    for k in range(19):                                                    # it's having a look
        for i in (-1, 0, 1):
            w.part = "bill"; w.plate(c + f * (118 + 27 * k) + u * (26 - 0 * k) + s * i * 26 * (1 - 0.02 * k), W.unit(u + s * 0.35 * i), f, (27, 26, 25), W.BLUE if i == 0 else PELICAN)
        t = k / 18; D = 118 * math.sin(math.pi * min(1, 0.12 + 0.92 * t)) ** 0.8
        for m in (-1, 1):
            n = max(1, int(D / 34))
            for j in range(n):
                w.part = "pouch"; w.plate(c + f * (118 + 27 * k) - u * (16 + 34 * j) + s * m * (34 + 14 * math.sin(math.pi * (j + 0.5) / n)), W.unit(s * m), f, (30, 34, 25), W.BLUE if (k + j) % 6 == 0 else RINGING)
    for g in range(4):
        w.part = "crest"; d = W.unit(-f * 0.8 + u * (0.7 - 0.25 * g)); rd(w, [c + d * (118 + 25 * k) for k in range(4)], 24, 30, 24, PELICAN, normal=s)


def ringing(w):                                                            # it was the theme off a cowboy film
    for g in range(4):
        r = 760 + 88 * g
        for m in (-1, 1):
            Q = [at(m * r * math.cos(a), r * math.sin(a) - 40, 330 - 60 * g) for a in np.linspace(math.radians(-34 + 3 * g), math.radians(26 - 3 * g), int(1.0 * r / 54))]; w.part = "ring"; rd(w, Q, 56, 60, 48, lambda k, *_, g=g: W.BLUE if (k + g) % 4 == 0 else RINGING, normal=Z) if g > 0 else None


def pier(w):
    for j in range(11):
        z = -640 + 124 * j; n = 17
        for i in range(n):
            p = at(-880 + 110 * i, -970 + (0 if j % 2 else 6), z)
            if np.linalg.norm(p) < 1120:
                w.part = "deck"; w.plate(p, Y, X, (112, 22, 100), W.BLUE if (i + 4 * j) % 9 == 0 else PIER)
    for y in (-640, -780):
        w.part = "rail"; rd(w, [at(-760 + 58 * k, y, -560) for k in range(27)], 38, 30, 54, lambda k, *_: W.BLUE if k % 6 == 0 else PIER, normal=Z)
    for q in range(8):
        w.part = "rail"; rd(w, [at(-740 + 212 * q, -940 + 42 * k, -590) for k in range(9)], 44, 30, 40, PIER, normal=Z)
    h, s = man_(w, at(-690, -900, 360), 270, W.unit(at(0.75, 0.55, 0.15)), PIER, PIER, "feller"); w.part = "arm"; rd(w, [at(-650 + 24 * k, -700 + 34 * k, 400) for k in range(6)], 46, 40, 40, PIER)
    h, s = man_(w, at(740, -880, 340), 250, W.unit(at(-0.75, 0.55, 0.15)), RINGING, PIER, "wife"); w.part = "arm"; w.plate(h + s * -58 + Z * 30, W.unit(s), Y, (40, 34, 74), W.BLUE)


def build(w):
    pelican(w)
    ringing(w)
    pier(w)
    B.first(w, "eye", "bill", "pouch", "crest", "head", "neck", "arm", "fellerface", "wifeface", "feller", "wife", "foot", "leg", "body", "wing", "ring", "rail", "deck")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(220, 820, 1260).tolist(), "target": at(100, 560, 180).tolist(), "fov": 78},
    "pier": {"pos": at(-560, -560, 1100).tolist(), "target": at(-220, -560, 140).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Crab", "Charge"), ("Minnow", "Space"))]
HIVES = []
