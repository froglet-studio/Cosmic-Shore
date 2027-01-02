"""A pig lying down in the road round the core, with a car stopped at her nose.

She's not getting up till somebody comes.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigroad"
SEED = 1772
NAME = "She Went and Lay Down in Front of a Car"
DESCRIPTION = "There's a lady on her own in a caravan in Pennsylvania and she's come over bad, she's gone down on the floor. And the dog's barked. But there's a pig as well. She's a big girl, she's called Lulu, she was only meant to be staying a week. And she's looked at the lady. And she's gone out through the dog's door, and it's not for pigs, she's cut herself on it. And she's gone down the path and she's undone the gate. She's never undone the gate. And she's got to the road, and she's looked, and there's a car coming, and she's lain down in front of it. And it's gone round. So she's got up, and gone back and had a look at the lady, and come out and done it again. She did that for three quarters of an hour. And then there's a young man stopped. And she's got up, and she's walked, and she's looked round to see if he's coming. They gave her a jam doughnut."
SUBJECT = "LuLu the pot-bellied pig who lay in the road to stop a car and save her owner"
PARTS = {"nucleus": "Onlyaminute", "membrane": "Veins", "cytoplasm": ("Petal", "even"), "sky": "Aboutthirtythousand"}
ORIGIN = {
    "maker": "a living pig who undid a gate",
    "today": "a young man who stopped",
    "needs": "a road by a caravan park in Pennsylvania",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, CAR, PIG = W.TEAMS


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


def pig(w):
    P = curve([at(-660, -150, 80), at(-680, 160, 80), at(-500, 480, 110), at(-140, 660, 130), at(220, 620, 170)], 600, 900, 20); tube_(w, P, [(0, 130), (0.3, 196), (0.75, 200), (1, 150)], "body", 42, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 29 == 0 else PIG, Z)
    c = at(455, 485, 330); f = W.unit(at(0.24, -0.46, 0.86)); s, u = hd(w, c, f, (198, 190, 182), 390, (34, 26, 34), lambda i, d: W.BLUE if i % 37 == 0 else PIG)
    n = c + f * 226 - u * 42; w.part = "snout"
    for r, k, C in ((98, 14, CAR), (62, 9, W.BLUE)):
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a) * 0.8; w.part = "snout"; w.plate(n + o * r, f, W.unit(o), (math.tau * r / k * 0.8, 34, 40), C)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(n + s * m * 26 + f * 32, f, u, (28, 28, 50), CAR)
        eye_(w, c + s * m * 92 + u * 56 + f * 160, W.unit(f + s * m * 0.4), u, 56, CAR)
        w.part = "ear"; rd(w, [c + s * m * (124 + 20 * k) + u * (172 - 10 * k - 3 * k * k) + f * (20 + 22 * k) for k in range(6)], 96, 28, 33, lambda k, *_: W.BLUE if k == 5 else PIG, normal=W.unit(f + u * 0.6), taper=lambda t: 1.15 - 0.75 * t)
    for K in ((at(-560, -200, 230), at(-520, -380, 330), at(-380, -520, 390)), (at(-760, -220, 110), at(-780, -420, 170), at(-690, -600, 220)), (at(650, 250, 230), at(740, 60, 280), at(720, -160, 300)), (at(480, 210, 380), at(560, 20, 430), at(520, -170, 430))):
        A = curve(list(K), 560, 960, 20); tube_(w, A, [(0, 84), (1, 48)], "leg", 33, 25, lambda t, f1, i, q: W.BLUE if t > 0.84 else PIG, Z)
    w.part = "tail"; rd(w, [at(-840 - 32 * math.sin(k * 0.8), -40 + 13 * k, 60 + 32 * math.cos(k * 0.8)) for k in range(13)], 26, 26, 27, PIG)


def car(w):                                                                # he's stopped, he's put his hazards on
    slab(w, "grille", at(40, -640, 420), X * 480, Y * 130, 10, 3, ANY, lambda i, j: W.BLUE if i % 2 else CAR, 34)
    slab(w, "bumper", at(40, -752, 430), X * 960, Y * 60, 18, 1, ANY, lambda i, j: W.BLUE if i in (3, 14) else CAR, 44)
    for m in (-1, 1):
        c = at(40 + 370 * m, -640, 400)
        for r, k, C in ((84, 14, CAR), (52, 9, W.BLUE), (20, 4, W.BLUE)):
            for i in range(k):
                a = i / k * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "lamp"; w.plate(c + o * r + Z * (30 - r * 0.2), Z, o, (math.tau * r / k * 0.86, 28, 32), C)
        for j in range(5):
            w.part = "wing"; rd(w, [at(40 + 480 * m, -640 - 20 * j, 330 - 70 * k) for k in range(3 + j)], 44, 40, 66, CAR)
    slab(w, "bonnet", at(40, -600, 250), X * 760, Z * 270 + Y * 26, 14, 5, lambda p: np.linalg.norm(p) > 600, lambda i, j: W.BLUE if i in (4, 9) else CAR, 30)


def road(w):
    for j in range(31):
        y = -930 + 62 * j
        for i in range(21):
            x = -620 + 62 * i; p = at(x, y, -600); w.part = "road"
            if np.linalg.norm(p) < 1112 and (abs(x) > 60 or j % 5 < 3):
                w.plate(p, Z, Y, (57, 22, 57), W.BLUE if i in (1, 19, 10) else ROAD)
    for m in (-1, 1):                                                      # and the grass each side, and a gate, undone
        for q in range(70):
            x = m * (690 + 300 * ((q * 0.618) % 1)); y = 1700 * ((q * 0.7549) % 1) - 850; p = at(x, y, -470); w.part = "grass"
            if np.linalg.norm(p) < 1090:
                rd(w, [p + Z * 30 * k + X * 5 * m * k * k for k in range(4)], 26, 18, 30, ROAD)
    for g in range(5):
        w.part = "gate"; rd(w, [at(700 + 52 * k, 420 + 72 * g - 12 * k, -170 - 26 * k) for k in range(7)], 32, 26, 48, lambda k, *_: W.BLUE if k in (0, 6) else ROAD)


def build(w):
    pig(w)
    car(w)
    road(w)
    B.first(w, "nostril", "snout", "eye", "ear", "head", "tail", "leg", "body", "lamp", "grille", "bumper", "wing", "bonnet", "gate", "road", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 420, 1240).tolist(), "target": at(260, 360, 260).tolist(), "fov": 78},
    "car": {"pos": at(240, -820, 1040).tolist(), "target": at(80, -420, 260).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Mouse", "Time"), ("Beetle", "Charge"), ("Bee", "Space"))]
HIVES = []
