"""Three chimpanzees round a teapot with the core in it, and they've all got a cup.

The one on the end's got a cake. You'll want to stand back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "chimptea"
SEED = 1831
NAME = "They Had to Be Taught to Throw It"
DESCRIPTION = "They used to do a tea party at the zoo, with the chimps. There was a table and a cloth and they'd got a cup each. And people came to see them make a mess. And they'd showed them how to pour, and how to pass it. And they were very good. They were too good. They sat there. They waited their turn, they put the milk in, they had a drink and they put the cup down. And nobody laughed. There was two hundred people stood there watching somebody have a nice cup of tea. So they had to take them round the back and teach them to do it wrong. They'd a man come in, and he showed them how to stand on the table and tip it on somebody's head. And they've done it. And they've looked at each other. And when everybody had gone home they put the chairs straight, and they had one properly."
SUBJECT = "chimpanzees' tea party at the zoo, chimps with a teapot, cups and a tablecloth taught to misbehave"
PARTS = {"nucleus": "Onehumportwo", "membrane": "Isthisoneanybodys", "cytoplasm": ("Leaf", "even"), "sky": "Atouchoffthetop"}
ORIGIN = {
    "maker": "three living chimpanzees with lovely manners",
    "today": "a man who came in to teach them to do it wrong",
    "needs": "a zoo, at half past two, with a cloth on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POT, CHINA, CHIMPS = W.TEAMS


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



def chimp(w, c, f, k, hand, far):
    """one of them: c the head, f where it looks, hand where its cup is, far where it sits"""
    s, u = hd(w, c, f, (140 * k, 132 * k, 126 * k), int(190 * k * k), (32, 18, 32), lambda i, d: CHIMPS)
    for m in (-1, 1):
        lump(w, c + s * m * 158 * k + u * 10 * k, s, u, f, (54 * k, 60 * k, 24), 20, 30, lambda i, d: W.BLUE if abs(d[0]) < 0.55 and abs(d[1]) < 0.6 else CHIMPS, "ear", 26); eye_(w, c + s * m * 48 * k + u * 36 * k + f * 118 * k, f, u, 44 * k, POT)
        w.part = "brow"; rd(w, [c + s * m * (18 + 26 * j) * k + u * (74 - 4 * j) * k + f * 118 * k for j in range(4)], 28, 34, 26, CHIMPS, normal=f)
    lump(w, c - u * 46 * k + f * 116 * k, s, u, f, (88 * k, 60 * k, 58 * k), int(50 * k), 30, lambda i, d: W.BLUE, "muzzle", 26)
    for i in range(-3, 4):
        w.part = "mouth"; w.plate(c - u * (60 - 3.4 * i * i) * k + f * 180 * k + s * 22 * i * k, f, u, (21 * k, 40, 17), POT)
    B0 = curve([c - Y * 150 * k, (c - Y * 150 * k + far) / 2, far], 500, 1090, 20); tube_(w, B0, [(0, 92 * k), (0.4, 140 * k), (1, 150 * k)], "body", 37, 10, lambda t, a, i, q: W.BLUE if (5 * i + 3 * q) % 19 == 0 else CHIMPS, Z)
    b = c - Y * 190 * k + f * 90 * k; el = (b + hand) / 2 - Y * 100 + f * 40; A = curve([b, el, hand], 500, 1090, 20); tube_(w, A, [(0, 64 * k), (1, 42 * k)], "arm", 29, 11, lambda t, a, i, q: CHIMPS, Y)
    cup = hand + f * 30 + Y * 62
    for j in range(3):
        r = 52 + 11 * j
        for i in range(12):
            a = i / 12 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "cup"; w.plate(cup + o * r + Y * 32 * j, W.unit(o - Y * 0.3), Y, (math.tau * r / 12 * 0.88, 74, 29), W.BLUE if j == 1 else CHINA)


def party(w):
    chimp(w, at(640, 620, 150), W.unit(at(-0.10, -0.24, 0.96)), 1.12, at(400, 60, 610), at(860, 40, -60))
    chimp(w, at(-640, 620, 150), W.unit(at(0.10, -0.24, 0.96)), 1.12, at(-400, 60, 610), at(-880, 40, -60))
    chimp(w, at(0, 900, 60), W.unit(at(0.04, -0.34, 0.94)), 0.98, at(250, 500, 350), at(0, 540, -300))


def pot(w):
    S = curve([at(420, -330, 160), at(640, -330, 220), at(800, -180, 270), at(900, -10, 300)], 480, 1090, 20); tube_(w, S, [(0, 120), (0.5, 72), (0.9, 52), (1, 72)], "spout", 32, 10, lambda t, a, i, q: W.BLUE if i % 6 == 0 else POT, Z)
    H = curve([at(-450, 90, 120), at(-720, 60, 160), at(-800, -160, 180), at(-690, -350, 180), at(-430, -330, 140)], 460, 1000, 20); tube_(w, H, [(0, 50), (1, 50)], "handle", 29, 10, lambda t, a, i, q: W.BLUE if i % 6 == 0 else POT, Z)
    for y, r, n in ((-470, 250, 26), (-520, 300, 30), (-566, 340, 34), (470, 200, 20), (506, 140, 15)):
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "foot" if y < 0 else "lid"; w.plate(o * r + Y * y, W.unit(o + Y * (0 if y < 0 else 1.2)), Y, (math.tau * r / n * 0.88, 26, 44), W.BLUE if i % 4 == 0 else POT)


def table(w):                                                              # with a cloth on
    for j in range(6):
        r = 430 + 98 * j; n = int(math.tau * r / 92)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); dr = 0 if j < 5 else 1; p = o * (r - 60 * dr) + Y * (-640 - 74 * dr); w.part = "cloth"
            if 560 < np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(Y * (1 - dr) + o * dr), o if not dr else Y, (math.tau * r / n * 0.88, 10, 88), W.BLUE if (i // 2 + j) % 2 and j in (1, 3, 5) else POT)
    for q, (x, z) in enumerate(((560, 520), (-560, 520), (0, 760))):       # and somebody's got a cake
        for g in range(3):
            r = 44 + 42 * g; n = int(math.tau * r / 42)
            for i in range(n):
                a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "plate"; w.plate(at(x, -596, z) + o * r, Y, o, (math.tau * r / n * 0.88, 74, 38), W.BLUE if g == 1 else CHINA)
        for j in range(3):
            for i in range(9 - 2 * j):
                a = i / (9 - 2 * j) * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "cake"; w.plate(at(x, -544 + 40 * j, z) + o * (56 - 16 * j), W.unit(o + Y * 0.4 * j), Y, (36, 56, 37), CHINA)


def build(w):
    party(w)
    pot(w)
    table(w)
    B.first(w, "mouth", "eye", "brow", "muzzle", "ear", "head", "cup", "cake", "plate", "arm", "body", "spout", "handle", "lid", "foot", "cloth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "faces": {"pos": at(160, 800, 1260).tolist(), "target": at(20, 560, 120).tolist(), "fov": 84},
    "pot": {"pos": at(420, -360, 1120).tolist(), "target": at(200, -240, 60).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Bee", "Time"), ("Mouse", "Charge"), ("Butterfly", "Space"))]
HIVES = []
