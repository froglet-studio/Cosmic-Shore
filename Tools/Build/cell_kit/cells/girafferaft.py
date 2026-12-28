"""Three giraffes on a raft with a fence round it, going across a lake, and the core in the middle of the raft.

They'd been on an island. It was getting smaller.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "girafferaft"
SEED = 1893
NAME = "The Tall Ones Are Not to Lean"
DESCRIPTION = "There's a lake in Kenya and it's come up. It's been coming up for years. And there's eight giraffes on a bit of land in the middle and it's got to be an island, and then it's got to be a small one. So they've built a raft. It's oil drums with a floor on, and a fence, because they don't like to see over. They can see over. They're giraffes. And they've had it tied up for a month with mangoes on it, so they'd get to like it. And they've got the first one on, and they've put a hood on her, and they've pushed it out with a little boat. And it's a mile. And there's crocodiles. And there's a man on the corner, he's told them, nobody lean. And she's looked round. She's leaned. And they've all gone to the other side. And they got there. And she's got off, and she's had a leaf, as if she'd come on the bus."
SUBJECT = "giraffes moved off a flooding island on a raft with a fence, lake Baringo Kenya"
PARTS = {"nucleus": "Pleasedonotgetup", "membrane": "Sitattheback", "cytoplasm": ("Leaf", "even"), "sky": "Alongwaydown"}
ORIGIN = {
    "maker": "a living giraffe who has looked round",
    "today": "a man on the corner who has told them not to",
    "needs": "a lake in Kenya that has come up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LAKE, RAFT, GIRAFFE = W.TEAMS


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



def snout_(w, c, s, u, f, R0, dR, n, a0, step, drop, look, tag="muzzle", k=12):
    for g in range(n):
        R = R0 - dR * g
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(c + f * (a0 + step * g) - u * (drop + 3 * g) + o * R, o, f, (math.tau * R / k * 0.88, 27, step * 0.92), look(g, i))


def floor_(w, y, C, tag="floor", rmax=1000, th=14, stripe=5):
    r = 330
    while r < rmax:
        n = int(math.tau * r / 116)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * y; w.part = tag
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, th, 110), W.BLUE if (i * 3 + int(r / 118)) % (2 * stripe + 1) == 0 else C)
        r += 118

def hoop_(w, c, a, b, R, tag, wide, th, look, lo=484, hi=1090, face=None):
    """a hoop round c, in the plane of a and b"""
    n = max(8, int(math.tau * R / 62)); x = np.cross(a, b)
    for i in range(n):
        t = i / n * math.tau; o = a * math.cos(t) + b * math.sin(t); p = c + o * R; w.part = tag
        if lo < np.linalg.norm(p) < hi:
            w.plate(p, o if face is None else face, x if face is None else o, (math.tau * R / n * 0.9, th, wide), look(i))


def beast_(w, y, x0, x1, V, C, tag="body", z=0, every=17, pane=46, th=13):
    """a body standing over the core, along X"""
    P = [at(x, y + 26 * math.cos(x * 0.006), z) for x in range(x0, x1 + 1, 20)]; tube_(w, W.resample(np.array(P), 18), V, tag, pane, th, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % every == 0 else C, Z)


def post_(w, x, z, y0, y1, r0, r1, C, foot, tag="leg"):
    n = int((y0 - y1) / 30); tube_(w, W.resample(np.array([at(x, y0 - 30 * k, z) for k in range(n)]), 18), [(0, r0), (0.4, r1), (1, r1 * 1.1)], tag, 32, 15, lambda t, a, i, q: foot if t > 0.88 else W.BLUE if i % 9 == 8 else C, Z)

def patch_(w, c, a, b, n, na, nb, ph, tag, look, th=24, lo=500, hi=1088):
    """a flat of plates: c its middle, a and b along it, n out of it"""
    for i in range(na):
        for j in range(nb):
            p = c + a * (i - (na - 1) / 2) * ph + b * (j - (nb - 1) / 2) * ph; w.part = tag
            if lo < np.linalg.norm(p) < hi:
                w.plate(p, n, b, (ph * 0.92, th, ph * 0.92), look(i, j))

def giraffe(w, K, f, k=1.0):
    P = curve([at(*q) for q in K], 520, 1010, 18); tube_(w, P, [(0, 170 * k), (0.25, 120 * k), (0.6, 82 * k), (1, 66 * k)], "neck", 42, 13, lambda t, a, i, q: W.BLUE if i % 4 == 0 or (q + (i // 4)) % 3 == 0 else GIRAFFE, Z)
    c = P[-1] + Y * 26 + Z * 30; s, u = hd(w, c, f, (92 * k, 96 * k, 116 * k), int(150 * k), (31, 28, 31), lambda i, d: GIRAFFE)
    snout_(w, c, s, u, f, 64 * k, 4, 6, 92 * k, 26 * k, 14, lambda g, i: W.BLUE if g > 3 else GIRAFFE, k=10); lump(w, c + f * 252 * k - u * 34, s, u, f, (52 * k, 40 * k, 26), 13, 27, lambda i, d: W.BLUE, "lip", 28)
    for m in (-1, 1):
        eye_(w, c + s * m * 78 * k + u * 18 + f * 44, W.unit(s * m + f * 0.7), u, 46, LAKE); w.part = "ear"; rd(w, [c + s * m * (92 + 32 * j) * k + u * (40 + 6 * j) - f * 20 for j in range(4)], 44, 34, 31, lambda j, *_: W.BLUE if j == 1 else GIRAFFE, normal=f)
        w.part = "knob"; rd(w, [c + s * m * 34 * k + u * (92 + 27 * j) * k for j in range(3)], 32, 40, 26, lambda j, *_: LAKE if j == 2 else GIRAFFE)


def giraffes(w):
    giraffe(w, [[620, -330, -240], [610, 0, -180], [580, 330, -60], [590, 620, 60], [570, 760, 120]], W.unit(at(-0.30, -0.24, 0.92)))
    giraffe(w, [[-640, -330, -140], [-640, 0, -100], [-600, 330, 20], [-540, 600, 160], [-500, 700, 240]], W.unit(at(-0.55, -0.22, 0.80)))   # and she's looked round
    giraffe(w, [[60, -300, -760], [40, 100, -720], [20, 460, -580], [10, 740, -330], [0, 850, -160]], W.unit(at(0.24, -0.40, 0.88)))
    for x, z in ((620, -240), (-640, -140), (60, -760)):
        for dx in (-70, 70):
            w.part = "leg"; rd(w, [p for p in (at(x + dx, -380 - 36 * k, z + 60) for k in range(6)) if np.linalg.norm(p) < 1085], 54, 48, 35, lambda k, *_: W.BLUE if k % 3 == 1 else GIRAFFE)


def raft(w):
    for i in range(-8, 9):
        w.part = "deck"; rd(w, [p for p in (at(108 * i, -590, 84 * k) for k in range(-10, 11)) if np.linalg.norm(p) < 1070], 98, 26, 82, lambda k, *_, i=i: W.BLUE if (k + 3 * i) % 8 == 0 else RAFT, normal=Y)
    for q in range(26):                                                    # and a fence
        a = q / 26 * math.tau; o = X * 850 * math.cos(a) + Z * 850 * math.sin(a); w.part = "post"; rd(w, [o + Y * (-540 + 52 * k) for k in range(6 if o @ Z > 400 else 8)], 40, 34, 48, RAFT)
    for g, y in enumerate((-430, -300, -180)):
        for i in range(60):
            a = i / 60 * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * 890 + Y * y; w.part = "rail"
            if np.linalg.norm(p) < 1085 and not (g == 2 and o @ Z > 0.45):
                w.plate(p, o, Y, (math.tau * 890 / 60 * 0.92, 22, 48), W.BLUE if g == 1 else RAFT)
    for m in (-1, 0, 1):                                                   # it's oil drums
        for e in range(4):
            c = at(330 * m, -730, 640) + Z * 60 * (1.5 - e); hoop_(w, c, X, Y, 104, "drum", 52, 32, lambda i, e=e: W.BLUE if e in (0, 3) else RAFT, 600, 1090)


def lake(w):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, -880 + 26 * math.sin(i * 0.9 + j * 0.6), 110 * j); w.part = "water"
            if np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y + X * 0.22 * math.cos(i * 0.9 + j * 0.6)), X, (106, 44, 106), W.BLUE if (i * 2 + j) % 7 == 0 else LAKE)
    h, s = man_(w, at(330, -560, 740), 260, W.unit(at(-0.3, 0.8, 0.5)), LAKE, GIRAFFE, "man")
    for q in range(3):                                                     # and there's crocodiles
        a = math.radians((28, 152, 208)[q]); b = X * 960 * math.cos(a) + Z * 960 * math.sin(a) - Y * 420; v = W.unit(np.cross(Y, b)); w.part = "croc"
        rd(w, [b + v * 44 * k for k in range(-4, 5)], 74, 42, 42, lambda k, *_: W.BLUE if k % 3 == 1 else LAKE, normal=Y, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * t))


def build(w):
    giraffes(w)
    raft(w)
    lake(w)
    B.first(w, "eye", "knob", "lip", "ear", "muzzle", "head", "neck", "leg", "manface", "man", "post", "rail", "drum", "deck", "croc", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(80, 820, 1330).tolist(), "target": at(0, 640, 60).tolist(), "fov": 92},
    "raft": {"pos": at(-520, -120, 1240).tolist(), "target": at(-180, -360, 200).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Protea", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Bee", "Time"), ("Dragonfly", "Charge"), ("Swallow", "Space"))]
HIVES = []
