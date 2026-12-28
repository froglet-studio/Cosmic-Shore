"""A man's head, and the core's the head, with a monkey sat on the top of it going through his hair.

He's only got the hair he's got.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "monkeyhair"
SEED = 1945
NAME = "She Has Found One and She Is Not Saying What It Was"
DESCRIPTION = "There's a man on his holidays and he's sat on a wall, and there's a monkey come and sat on his head. And his wife's got the camera. And she's said, keep still. And it's started looking through his hair. It's very gentle. It's parting it. And it's gone, hm. And it's had something out and it's looked at it, and it's ate it. And he's said, what was that. And his wife's said, nothing. And it's gone on to the next bit. That's how they say they like you. They'll do it all afternoon, one does one and then they swap. And it's got to the end of him, it wasn't long. And it's got down off his head and it's sat in front of him, and it's put its own head down. And it's waiting."
SUBJECT = "macaque grooming a tourist, monkey sitting on a man's head picking through his hair for lice"
PARTS = {"nucleus": "Bigwednesday", "membrane": "Threemoretogo", "cytoplasm": ("Petal", "even"), "sky": "Nobodyelsesturn"}
ORIGIN = {
    "maker": "a living macaque who is very thorough",
    "today": "a man on his holidays",
    "needs": "a wall with a view",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHIRT, MAN, MONKEY = W.TEAMS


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


def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z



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


def fur(k, m=13):
    return lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % m == 0 else k


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def ro_(w, tag, c, o, u, r, n, wide, th, C):
    """a flat ring of n plates that looks along o"""
    g = W.unit(np.cross(u, o)); h = np.cross(o, g); w.part = tag
    for i in range(n):
        a = i / n * math.tau; v = g * math.cos(a) + h * math.sin(a); w.plate(c + v * r, o, v, (math.tau * r / n * 0.9, th, wide), C(i) if callable(C) else C)


def sea_(w, y, C, tag, th=26, amp=30):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, y + amp * math.sin(i * 0.8 + j * 0.7), 110 * j); w.part = tag
            if 560 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y + X * 0.008 * amp * math.cos(i * 0.8 + j * 0.7)), X, (106, th, 106), W.BLUE if (2 * i + j) % 7 == 0 else C)

def man(w):
    for m in (-1, 1):
        for g, r in enumerate((112, 60)):                                  # his ears
            ro_(w, "ear", at(560 * m, 20, -20 + 24 * g), W.unit(Z + X * m * 0.5), Y, r, (16, 9)[g], 48, 60, W.BLUE if g else MAN)
        ro_(w, "glasses", at(196 * m, 70, 490), W.unit(Z + X * m * 0.3), Y, 160, 20, 54, 60, SHIRT)
        w.part = "glasses"; rd(w, [at((350 + 34 * k) * m, 90 - 4 * k, 440 - 74 * k) for k in range(6)], 34, 34, 78, SHIRT)
        w.part = "eyebrow"; rd(w, [at((90 + 40 * k) * m, 268 + 16 * k - 5 * k * k, 470 - 8 * k * k) for k in range(5)], 74, 60, 39, MAN)
        for q in range(2):
            w.part = "moustache"; rd(w, [at((22 + 40 * k) * m, -226 - 26 * q - 4 * k * k * 0.6, 494 - 7 * k * k) for k in range(5)], 62, 64, 39, MAN)
    w.part = "glasses"; rd(w, [at(28 * k, 96, 540) for k in range(-1, 2)], 30, 30, 27, SHIRT)
    for g, r in enumerate((430, 520, 640, 770)):                           # a shirt with a collar
        ro_(w, "shirt", at(0, -600 - 70 * g, -20), Y, X, r, int(r / 16), 88, 11, lambda i, g=g: W.BLUE if (i + g) % 4 == 0 else SHIRT)
    for m in (-1, 1):
        w.part = "collar"; rd(w, [at((60 + 56 * k) * m, -560 - 30 * (k == 0) + 14 * k, 380 - 36 * k) for k in range(5)], 96, 34, 54, W.BLUE)
    for k in range(0, 4):
        w.part = "button"; w.plate(at(0, -640 - 50 * k, 470 + 55 * k), W.unit(Z + Y * 0.8), Y, (40, 40, 40), MAN)
    for i in range(150):                                                   # he's only got the hair he's got
        a = i * W.GOLDEN; y = 0.60 + 0.38 * ((i * 0.7549) % 1); r = math.sqrt(1 - y * y); d = X * r * math.cos(a) + Y * y + Z * r * math.sin(a); v = W.unit(d + X * (0.7 if d @ X > 0 else -0.7) + Z * 0.2); w.part = "hair"; rd(w, [d * 478 + v * 27 * k - Y * 2.2 * k * k for k in range(4)], 28, 40, 26, lambda k, *_, i=i: W.BLUE if i % 6 == 0 else MAN)


def monkey(w):
    P = curve([at(0, 560, -330), at(0, 700, -390), at(0, 850, -250)], 600, 960, 18); tube_(w, P, [(0, 170), (0.5, 190), (1, 130)], "body", 44, 16, fur(MONKEY, 17), X)
    c = at(0, 885, -20); f = W.unit(at(0.06, -0.52, 0.85)); s, u = hd(w, c, f, (128, 118, 120), 210, (30, 28, 30), lambda i, d: MONKEY)
    for m in (-1, 1):                                                      # she's concentrating
        for k in range(3):
            w.part = "facedisc"; w.plate(c + f * 118 + s * m * (34 + 18 * (k == 1)) + u * (44 - 42 * k), W.unit(f + s * m * 0.3), u, (52, 28, 40), W.BLUE)
        eye_(w, c + f * 140 + s * m * 38 + u * 22, f, u, 34, SHIRT); lump(w, c + s * m * 134 + u * 10, s, u, f, (24, 46, 40), 14, 27, lambda i, d: SHIRT, "earlet", 27)
        A = curve([at(150 * m, 800, -170), at(370 * m, 760, -20), at(380 * m, 640, 200), at((190 if m > 0 else 230) * m, 575, 270)], 590, 1000, 18); tube_(w, A, [(0, 74), (0.6, 52), (1, 42)], "arm", 32, 24, lambda t, a, i, q: W.BLUE if i % 7 == 0 else MONKEY, Z)
        for j in range(4):
            w.part = "finger"; rd(w, [A[-1] + at(-(20 + 23 * k) * m, -9 * k, 18 * (j - 1.5) + 6 * k) for k in range(4)], 17, 26, 23, SHIRT)
        L = curve([at(150 * m, 610, -340), at(440 * m, 580, -200), at(620 * m, 360, 40), at(600 * m, 190, 150)], 590, 1000, 18); tube_(w, L, [(0, 110), (0.6, 64), (1, 52)], "leg", 36, 22, lambda t, a, i, q: W.BLUE if i % 7 == 0 else MONKEY, Z)
        for j in range(4):
            w.part = "toe"; rd(w, [L[-1] + at((30 * (j - 1.5) - 6 * k) * m, -44 - 25 * k, 30) for k in range(4)], 18, 30, 24, SHIRT)
    lump(w, c + f * 122 - u * 50, s, u, f, (52, 38, 44), 26, 28, lambda i, d: SHIRT if i % 3 else W.BLUE, "muzzle", 27)
    T = curve([at(120, 590, -500), at(480, 600, -620), at(800, 420, -520), at(900, 100, -380), at(780, -120, -260), at(640, 0, -200)], 580, 1000, 18); tube_(w, T, [(0, 50), (1, 34)], "tail", 27, 28, lambda t, a, i, q: W.BLUE if i % 5 == 0 else MONKEY, Z)


def view(w):
    for r, y in ((880, -620), (960, -500)):
        for i in range(44):
            a = i / 44 * math.tau; w.part = "wall"; w.plate(X * r * math.cos(a) * 0.98 + Z * r * math.sin(a) * 0.98 + Y * (y - 100), W.unit(X * math.cos(a) + Z * math.sin(a)), Y, (122, 14, 96), W.BLUE if (i + r) % 4 == 0 else SHIRT) if math.sin(a) < 0.25 and r ** 2 + y ** 2 < 1300000 else None


def build(w):
    man(w)
    monkey(w)
    view(w)
    B.first(w, "eye", "muzzle", "facedisc", "earlet", "head", "finger", "arm", "toe", "leg", "glasses", "eyebrow", "moustache", "button", "collar", "ear", "hair", "body", "tail", "shirt", "wall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 860, 1240).tolist(), "target": at(0, 740, 0).tolist(), "fov": 62},
    "mans": {"pos": at(-420, 120, 1330).tolist(), "target": at(0, 40, 200).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Beetle", "Space"))]
HIVES = []
