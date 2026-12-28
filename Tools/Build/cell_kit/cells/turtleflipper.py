"""A turtle seen from above with the core in the top of its shell, and three flippers that it came with and one that it didn't.

The straps go round the back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "turtleflipper"
SEED = 1777
NAME = "That One Is New and It Has Got the Hang of It"
DESCRIPTION = "There's a turtle come up on a beach in Florida, and she's only got the three. It'll have been a net. And you can swim on three, but you go round to the left. So she's been going round to the left. And they've had her in, and there's a man who makes legs for people, and he's come in on his day off and he's looked at her, and he's got his tape out. He's made her one out of rubber. It didn't stay on. He's made her another. He'd got it strapped on like a rucksack, and she's got it off and sat on it. He's made her about nine. And there was one with a sort of a waistcoat. And they put her in and she's gone to go left. And she's gone straight. She's gone right down to the end of the tank, and there was a wall there. She'd not met it before."
SUBJECT = "a sea turtle amputee swimming with a rubber prosthetic flipper"
PARTS = {"nucleus": "Homedelivery", "membrane": "Veins", "cytoplasm": ("Bubbles", "even"), "sky": "Shallows"}
ORIGIN = {
    "maker": "a living turtle who only went round to the left",
    "today": "a man who makes legs for people, on his day off",
    "needs": "a tank by a beach in Florida",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RUBBER, SHELL, TURTLE = W.TEAMS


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


def shell(w):
    for j in range(8):
        k = 0.62 + 0.065 * j; rx, ry = 700 * k, 790 * k; n = int(math.tau * 745 * k / 58)
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau; x = rx * math.cos(a) * (1 + 0.10 * math.sin(a)); y = ry * math.sin(a) - 20; z = 230 - 30 * j - 1.6 * j * j
            o = W.unit(at(math.cos(a) / rx, math.sin(a) / ry)); q = a / math.tau * 13 + (0.5 if j > 4 else 0)
            seam = j == 4 or abs(q - round(q)) < 0.10; w.part = "rim" if j == 7 else "shell"
            w.plate(at(x, y, z), W.unit(Z + o * (0.25 + 0.07 * j)), o, (54, 20, 48), W.BLUE if seam or j == 0 else SHELL)
    for i in range(5):                                                     # what the net did
        w.part = "scar"; w.plate(at(-470 - 26 * i, 520 - 40 * i, 170 - 12 * i), Z, X, (30, 34, 26), TURTLE)


def turtle(w):
    N = curve([at(0, 720, 60), at(20, 850, 80)], 600, 1000, 20); tube_(w, N, [(0, 104), (1, 92)], "neck", 34, 26, lambda t, f, i, q: TURTLE, Z)
    c = at(36, 925, 110); f = W.unit(at(0.20, 0.62, 0.76)); s, u = hd(w, c, f, (112, 104, 128), 160, (32, 26, 32), lambda i, d: W.BLUE if i % 5 == 0 else TURTLE)
    for m in (-1, 1):
        w.part = "eye"; e = c + s * m * 92 + f * 40 + Z * 40; eye_(w, e, W.unit(s * m + Z * 0.8), f, 46, RUBBER)
    F = curve([at(-560, 470, 80), at(-820, 420, 90), at(-960, 160, 110), at(-985, -180, 130)], 600, 1090, 25)      # the one she came with
    n = len(F)
    for k, p in enumerate(F):
        t = k / (n - 1); d = W.unit(F[min(n - 1, k + 1)] - F[max(0, k - 1)]); e = W.unit(np.cross(Z, d)); wd = 100 * (1.15 - 0.85 * t ** 1.6)
        for g in range(5):
            w.part = "flipper"; w.plate(p + e * wd * (g - 2) * 0.42, Z, d, (wd * 0.40, 38, 24), W.BLUE if (k + 2 * g) % 7 == 0 else TURTLE)
    F = curve([at(560, 470, 80), at(820, 420, 90), at(960, 160, 110), at(985, -180, 130)], 600, 1090, 25)        # and the one she didn't
    n = len(F)
    for k, p in enumerate(F):
        t = k / (n - 1); d = W.unit(F[min(n - 1, k + 1)] - F[max(0, k - 1)]); e = W.unit(np.cross(Z, d)); wd = 108 * (1.15 - 0.80 * t ** 1.6); q = 4 if t > 0.2 else 3
        for g in range(5):
            w.part = "rubber"; w.plate(p + e * wd * (g - 2) * 0.42, Z, d, (wd * 0.41, 46, 24), W.BLUE if k in (3, 4, 8, 9, 13) or g == 2 else RUBBER)
    for y0, y1 in ((560, 330), (430, 120)):                                # a sort of a waistcoat
        S = curve([at(660, y0 - 60, 160), at(440, y0, 300), at(0, y0 + 60 if y0 > 500 else 520, 340), at(-440, y0, 300), at(-660, y0 - 60, 160)], 560, 900, 26) if y0 > 500 else curve([at(700, 250, 130), at(620, 0, 230), at(560, -330, 240), at(300, -620, 170)], 560, 900, 26)
        w.part = "strap"; rd(w, S, 64, 34, 25, lambda k, *_: W.BLUE if k % 6 == 0 else RUBBER, normal=Z)
    for m in (-1, 1):
        F = curve([at(430 * m, -600, 40), at(600 * m, -760, 60), at(640 * m, -880, 90)], 600, 1100, 25)
        for k, p in enumerate(F):
            for g in range(4):
                w.part = "flipper"; w.plate(p + X * 44 * (g - 1.5) * (0.8 + 0.06 * k), Z, Y, (38, 38, 23), W.BLUE if (k + g) % 6 == 0 else TURTLE)
    w.part = "tail"; rd(w, [at(0, -800 - 26 * k, 20) for k in range(6)], 60, 36, 25, TURTLE, taper=lambda t: 1.1 - 0.7 * t)


def tank(w):
    for q in range(15):
        w.part = "water"; rd(w, [at(-900 + 60 * k, -840 + 120 * q + 24 * math.sin(k * 0.7 + q), -590) for k in range(31)], 34, 24, 55, lambda k, *_, q=q: W.BLUE if (k + 3 * q) % 6 == 0 else RUBBER)
    for q in range(11):                                                    # everybody else in the tank
        a = math.tau * q / 11 + 0.3; r = 800 + 90 * (q % 3); p = at(r * math.cos(a), r * math.sin(a), -330 - 40 * (q % 2)); d = W.unit(at(-math.sin(a), math.cos(a), 0.1))
        w.part = "fish"; rd(w, [p + d * 26 * k for k in range(5)], 62, 34, 25, lambda k, *_: W.BLUE if k == 3 else SHELL, taper=lambda t: 0.45 + 1.1 * math.sin(math.pi * (0.15 + 0.8 * t)))


def build(w):
    turtle(w)
    shell(w)
    tank(w)
    B.first(w, "eye", "head", "strap", "rubber", "flipper", "neck", "tail", "scar", "rim", "shell", "fish", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 840, 1100).tolist(), "target": at(20, 760, 100).tolist(), "fov": 80},
    "new": {"pos": at(860, 120, 1080).tolist(), "target": at(560, 60, 100).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Crab", "Time"), ("Squid", "Charge"), ("Krill", "Space"))]
HIVES = []
