"""Two frogs getting married, one each side of the core, and the whole village has come.

They've put her a veil on. It's to make it rain.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "frogwedding"
SEED = 1857
NAME = "It Came On to Rain at the Reception"
DESCRIPTION = "There's villages in India and if it doesn't rain, they get two frogs, and they marry them. You've got to do it right. She's to come from one village and he's to come from another, and there's a band. And they've put her a little red thing on, and he's got a garland. And there's a man reads it all out, and they've to go round the fire. Well somebody carries them. And there's three hundred people come and they've all had their dinner. And he's looking at her. And she's looking at a fly. And they've put them back in the pond, the both of them together. And that night it rained. And it rained and it rained. And they had it six weeks, it was up to the windows. So they've had to go down to the pond with a torch, and they've found the two of them, and they've got them divorced. It's true, that. It was in the paper. He kept the garland."
SUBJECT = "two frogs married to each other in an Indian village to bring rain, garlands, turban, veil and canopy"
PARTS = {"nucleus": "Itsaysitonthemenu", "membrane": "Agoodlikeness", "cytoplasm": ("Rain", "even"), "sky": "Donotletgo"}
ORIGIN = {
    "maker": "two living frogs, one of them looking at a fly",
    "today": "a man who reads it all out",
    "needs": "a village in India that could do with some rain",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
VILLAGE, WEDDING, FROGS = W.TEAMS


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



def frog(w, m):
    """m which side it's sat: 1 is him, -1 is her"""
    P = curve([at(800 * m, -330, 20), at(760 * m, -130, 50), at(690 * m, 90, 110), at(640 * m, 190, 170)], 560, 960, 17); tube_(w, P, [(0, 150), (0.4, 182), (0.8, 146), (1, 112)], "body", 38, 9, lambda t, a, i, q: W.BLUE if (3 * i + 7 * q) % 19 == 0 else FROGS, Z)
    c = at(620 * m, 300, 230); f = W.unit(at(-0.34 * m, 0.0, 0.94)); s, u = hd(w, c, f, (190, 118, 146), 280, (36, 22, 36), lambda i, d: W.BLUE if d[1] < -0.45 else FROGS)
    for i in range(-6, 7):                                                 # he can't believe his luck
        q = i / 6 * 1.15; w.part = "mouth"; w.plate(c + s * 186 * math.sin(q) + f * (154 * math.cos(q)) - u * (34 - 26 * (i / 6) ** 2), W.unit(f * math.cos(q) + s * math.sin(q)), u, (33, 44, 20), VILLAGE)
    for e in (-1, 1):
        o = c + s * e * 104 + u * 124 + f * 30; lump(w, o, s, u, f, (62, 60, 60), 34, 30, lambda i, d: FROGS, "brow", 24); w.part = "eye"; w.plate(o + f * 72, f, u, (62, 40, 62), W.BLUE); w.plate(o + f * 104 - s * 8 * m, f, u, (34, 36, 40), VILLAGE)
        A = curve([at(650 * m, 120, 190) + s * e * 150, at(620 * m, -80, 300) + s * e * 190, at(620 * m, -330, 320) + s * e * 120], 480, 1000, 20); tube_(w, A, [(0, 54), (1, 38)], "arm", 28, 14, lambda t, a, i, q: W.BLUE if i % 6 == 5 else FROGS, Z)
        for g in (-1, 0, 1):
            v = W.unit(f + s * 0.6 * g); w.part = "toe"; rd(w, [A[-1] - Y * 34 + v * 32 * k for k in range(1, 5)], 28, 38, 31, lambda k, *_: W.BLUE if k == 3 else FROGS, normal=Y)
    for i in range(24):                                                    # he's got a garland
        a = math.pi * (1 + i / 23); w.part = "garland"; o = at(652 * m, 160, 250) + s * 176 * math.cos(a) + u * 210 * math.sin(a) + f * (60 + 30 * math.sin(-a)); lump(w, o, s, u, f, (24, 24, 22), 6, 25, lambda k, d, i=i: W.BLUE if i % 3 == 0 else WEDDING, "garland", 32)
    if m < 0:                                                              # and they've put her a veil on
        for g in range(7):
            q = -1.25 + 2.5 * g / 6; w.part = "veil"; V = [c + u * (212 - 14 * k - 5.0 * k * k) + s * (200 + 16 * k) * math.sin(q) - f * (40 + 24 * k * math.cos(q)) for k in range(7)]; rd(w, [p for p in V if 480 < np.linalg.norm(p) < 1110], 62, 34, 42, lambda k, *_: W.BLUE if k % 3 == 2 else WEDDING, normal=W.unit(u + s * math.sin(q)))
    else:
        for j in range(4):
            R = (120, 128, 118, 70)[j]
            for i in range(18):
                a = i / 18 * math.tau; o = s * math.cos(a) + f * math.sin(a); p = c + u * (190 + 34 * j) - f * 40 + o * R; w.part = "turban"
                if np.linalg.norm(p) < 1115:
                    w.plate(p, o, u, (math.tau * R / 18 * 0.9, 44, 32), W.BLUE if j == 1 else WEDDING)


def canopy(w):
    for m in (-1, 1):
        for z in (-380, 380):
            w.part = "pole"; rd(w, [p for p in (at(345 * m, -600 + 60 * k, z) for k in range(21)) if 500 < np.linalg.norm(p) < 1100], 44, 44, 56, lambda k, *_: W.BLUE if k % 3 == 0 else VILLAGE)
    for i in range(13):
        for j in range(9):
            x = 80 * (i - 6); z = 90 * (j - 4); y = 680 + 200 * (1 - (x / 520) ** 2) * (1 - (z / 420) ** 2); p = at(x, y, z); w.part = "canopy"
            if np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(at(x * 0.0012, 1, z * 0.0016)), X, (76, 26, 86), W.BLUE if i % 3 == 0 else WEDDING)
    for i in range(25):
        x = 40 * (i - 12); w.part = "fringe"; p = at(x, 640, 400); w.plate(p, Z, Y, (30, 40, 60 + 30 * (i % 2)), W.BLUE if i % 2 else WEDDING)


def village(w):
    for j in range(4):
        r = 440 + 122 * j; n = int(math.tau * r / 112)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * (580 + 14 * j); w.part = "ground"; w.plate(p, Y, o, (math.tau * r / n * 0.88, 14, 114), W.BLUE if j == 1 or (i % 6 == 0 and j == 3) else VILLAGE)
    for q in range(5):                                                     # the whole village has come
        a = math.radians(48 + 21 * q); man_(w, at(820 * math.cos(a), -580, 820 * math.sin(a)), 190 + 24 * (q % 2), W.unit(at(-math.cos(a) * 0.7, 0.6, -math.sin(a) * 0.7)), WEDDING, VILLAGE, "guest")


def build(w):
    frog(w, 1)
    frog(w, -1)
    canopy(w)
    village(w)
    B.first(w, "eye", "brow", "mouth", "turban", "veil", "garland", "head", "toe", "arm", "body", "fringe", "canopy", "pole", "guestface", "guest", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "him": {"pos": at(620, 360, 1240).tolist(), "target": at(440, 220, 160).tolist(), "fov": 76},
    "her": {"pos": at(-620, 360, 1240).tolist(), "target": at(-440, 220, 160).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Minnow", "Space"))]
HIVES = []
