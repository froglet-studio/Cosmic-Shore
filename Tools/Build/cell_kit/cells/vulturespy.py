"""A vulture with its wings right out over the core and a tag on its leg, and two men holding a cage open.

It's not said anything. That's what they don't like.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "vulturespy"
SEED = 1854
NAME = "It Will Only Give Its Number"
DESCRIPTION = "There was a vulture and somebody at a university had put a tag on it. It'd got a little box on its back and a ring on its leg, and it said the name of the university. And they don't look at the map, vultures. It's gone over a border. And it's come down in a village, it had seen a goat. And they've had a look at it, and it's got an aerial. And that was that, it was in a cell. They took its picture from the front and the side. And it was in the papers, it was, spy. And there's a man asking it questions. And it's got a look, a vulture, it looks as if it knows something. It looked at his shoes. And there were letters, and there was an ambassador got up out of bed. And they've let it go. And he's opened the cage and it's walked out, and it's looked at him over its shoulder. He's moved house."
SUBJECT = "vulture with a tag on its wing arrested as a spy, griffon vulture held by the police"
PARTS = {"nucleus": "Armillary", "membrane": "Straightfromthesheep", "cytoplasm": ("Feather", "even"), "sky": "Onlyresting"}
ORIGIN = {
    "maker": "a living vulture who had only seen a goat",
    "today": "an ambassador who got up out of bed",
    "needs": "the wrong side of a border",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POST, GUARDS, VULTURE = W.TEAMS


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



def vulture(w):
    for m in (-1, 1):
        A = curve([at(150 * m, 640, 0), at(420 * m, 790, 0), at(700 * m, 720, 0), at(960 * m, 480, 0)], 600, 1090, 18); tube_(w, A, [(0, 92), (0.5, 66), (1, 38)], "arm", 33, 13, lambda t, a, i, q: W.BLUE if i % 7 == 0 else VULTURE, Z)
        for g in range(13):                                                # wings right out
            t = 0.10 + 0.075 * g; p0 = A[int(t * (len(A) - 1))]; v = W.unit(at((0.12 + 0.055 * g) * m, -1, 0)); L = int(9 + 3.2 * math.sin(g * 0.3)); Q = [p0 + v * (46 + 44 * k) - Z * (10 + 7 * (g % 2)) for k in range(L)]; Q = [p for p in Q if 470 < np.linalg.norm(p) < 1100]; w.part = "wing"; rd(w, Q, 56, 28, 41, lambda k, *_, n=len(Q): W.BLUE if k == n - 2 or k == 1 else VULTURE, normal=Z, taper=lambda t: 1.0 - 0.25 * t)
    lump(w, at(0, 610, 0), X, Y, Z, (190, 170, 120), 130, 34, lambda i, d: VULTURE, "body", 20)
    N = curve([at(60, 690, 110), at(230, 850, 170), at(430, 830, 240), at(520, 690, 290)], 560, 1000, 20); tube_(w, N, [(0, 74), (1, 48)], "neck", 28, 17, lambda t, a, i, q: W.BLUE if i % 2 else GUARDS, X)
    for i in range(22):
        a = i / 22 * math.tau; w.part = "ruff"; w.plate(at(30, 730, 130) + X * 122 * math.cos(a) + W.unit(at(0, 1, -0.6)) * 92 * math.sin(a), W.unit(at(0.2, 0.5, 0.8)), X * math.cos(a) + Y * math.sin(a), (32, 40, 64), W.BLUE if i % 2 else VULTURE)
    c = at(550, 640, 340); f = W.unit(at(0.66, -0.40, 0.64)); s, u = hd(w, c, f, (96, 90, 106), 140, (28, 24, 28), lambda i, d: GUARDS)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 26 + f * 44, W.unit(s * m + f * 0.6), u, 42, POST)
    for k in range(6):
        for i in (-1, 0, 1):
            for t in (-1, 1):
                w.part = "bill"; w.plate(c + f * (106 + 24 * k) + u * (t * (26 - 1.5 * k) - 10 - (2.6 * k * k if k > 2 else 0)) + s * i * (26 - 3 * k), W.unit(u * t + s * 0.4 * i), f, (26 - 2.6 * k, 28, 23), W.BLUE if k < 2 else VULTURE)
    for m in (-1, 1):
        L = curve([at(130 * m, 500, 60), at(330 * m, 380, 200), at(470 * m, 120, 230), at(470 * m, -200, 230), at(470 * m, -480, 230)], 500, 760, 20); tube_(w, L, [(0, 74), (0.3, 42), (1, 32)], "leg", 27, 18, lambda t, a, i, q: W.BLUE if i % 5 == 0 else VULTURE, Z)
        for t in (-0.8, 0, 0.8, math.pi):
            v = at(math.sin(t), 0, math.cos(t)); w.part = "claw"; rd(w, [L[-1] - Y * 24 + v * 34 * k for k in range(1, 5)], 28, 36, 33, lambda k, *_: W.BLUE if k == 3 else VULTURE)
    for i in range(12):                                                    # and a tag on its leg
        a = i / 12 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "tag"; w.plate(at(470, -130, 230) + o * 74, o, Y, (34, 44, 96), GUARDS if i % 3 else W.BLUE)
    w.part = "tag"; rd(w, [at(-70, 800 + 30 * j, -60) for j in range(6)], 22, 40, 28, GUARDS)   # and it's got an aerial


def post(w):
    for m in (-1, 1):
        h, s = man_(w, at(820 * m, -640, 330), 440, W.unit(at(-0.5 * m, 0.55, 0.55)), GUARDS, POST, "guard"); w.part = "cap"
        for i in range(12):
            a = i / 12 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.plate(h + Y * 84 + o * 78, W.unit(o + Y * 0.4), Y, (38, 42, 36), W.BLUE if i % 3 == 0 else GUARDS)
        for q in range(7):                                                 # holding a cage open
            x = m * (250 + 66 * q); z = 640 - 24 * q; w.part = "bar"; rd(w, [p for p in (at(x, -640 + 50 * k, z) for k in range(8)) if np.linalg.norm(p) > 500], 20, 40, 46, POST)
        for y in (-650, -300):
            w.part = "bar"; rd(w, [at(m * (230 + 54 * k), y, 650 - 20 * k) for k in range(9)], 36, 46, 51, W.BLUE)
    for j in range(6):
        r = 440 + 114 * j; n = int(math.tau * r / 110)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 710; w.part = "ground"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, 13, 106), W.BLUE if (i // 2 + j) % 5 == 0 else POST)
    w.part = "barrier"; rd(w, [p for p in (at(-900 + 74 * k, -420 + 16 * k, -640) for k in range(24)) if np.linalg.norm(p) < 1100], 66, 56, 70, lambda k, *_: W.BLUE if k % 2 else GUARDS)


def build(w):
    vulture(w)
    post(w)
    B.first(w, "eye", "bill", "head", "ruff", "neck", "tag", "claw", "leg", "arm", "body", "wing", "cap", "guardface", "guard", "barrier", "bar", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(440, 760, 1260).tolist(), "target": at(180, 560, 200).tolist(), "fov": 74},
    "tag": {"pos": at(660, -80, 1160).tolist(), "target": at(420, -160, 200).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
