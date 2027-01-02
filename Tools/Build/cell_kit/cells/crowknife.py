"""A crow walking off over the core with a knife in its bill, and everybody behind the tape.

It was evidence. It's still evidence. It's up a tree.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crowknife"
SEED = 1844
NAME = "It Has Interfered with the Scene"
DESCRIPTION = "There was a crow in Vancouver, everybody knew him, he'd ride on the train. And there'd been some trouble in a car park and there was a car on fire, and there was police everywhere, and they'd put the tape round. And there's a knife on the floor. And they've put a little number next to it. And the crow's come down. And he's had a look at the number. And he's picked up the knife. And there's a policeman seen him, and he's said, oi. And he's off. And there's a big lad with a gun and boots on running round a car park after a crow. And it's dropped it, about twenty foot off. And it's gone and sat on a lamp post. And they had to write it down. He had to put, a crow. And they've asked him, how did you know it was the same crow. He said, it winked."
SUBJECT = "Canuck the crow, a crow that stole a knife from a crime scene behind police tape in Vancouver"
PARTS = {"nucleus": "Justtheone", "membrane": "Straightfromthesheep", "cytoplasm": ("Feather", "even"), "sky": "Saysitagain"}
ORIGIN = {
    "maker": "a living crow that everybody knew",
    "today": "a big lad with boots on, running",
    "needs": "a car park in Vancouver, behind the tape",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TARMAC, TAPE, CROW = W.TEAMS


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



def crow(w):
    P = curve([at(-640, 330, 0), at(-440, 480, 0), at(-120, 600, 10), at(200, 620, 30), at(430, 660, 70), at(560, 740, 120)], 540, 980, 18); tube_(w, P, [(0, 60), (0.25, 142), (0.55, 172), (0.82, 118), (1, 96)], "body", 38, 12, lambda t, a, i, q: W.BLUE if i % 6 == 0 and q % 2 else CROW, Z)
    c = at(610, 740, 190); f = W.unit(at(0.70, -0.26, 0.66)); s, u = hd(w, c, f, (132, 122, 126), 220, (31, 22, 31), lambda i, d: CROW)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 30 + f * 66, W.unit(s * m + f * 0.8), u, 50, TARMAC)
    for t in (-1, 1):
        for k in range(7):
            for i in (-1, 0, 1):
                w.part = "bill"; w.plate(c + f * (120 + 27 * k) + u * (t * (28 - 2.4 * k) - 14 - 1.2 * k * k * 0.5) + s * i * (34 - 4 * k), W.unit(u * t + s * 0.5 * i), f, (34 - 3.6 * k, 30, 26), TAPE if t < 0 else (W.BLUE if k == 0 else TAPE))
    b = c + f * 236 - u * 60; d = W.unit(at(-0.52, -0.16, 0.42)); e = W.unit(np.cross(d, f)); e = e if e @ Y < 0 else -e
    for k in range(-5, 9):                                                 # there's a knife in it
        p = b + d * 34 * k
        if np.linalg.norm(p) < 1120:
            for j in range(2):
                if k < 0:
                    w.part = "knife"; w.plate(p + e * 26 * (j - 0.5), W.unit(np.cross(d, e)), d, (25, 50, 32), W.BLUE if k in (-4, -2) else TAPE)
                elif k < 8 - 2 * j:
                    w.part = "knife"; w.plate(p + e * 30 * (j - 0.5), W.unit(np.cross(d, e)), d, (29, 40, 32), W.BLUE)
    for g in range(6):
        for z in (1, -1):
            w.part = "wing"; d = W.unit(at(-0.88, 0.42 - 0.15 * g if z > 0 else 0.62 - 0.13 * g, 0.10 * z)); L = 14 - g; Q = [at(150 - 40 * g, 610 - 26 * g, 176 * z) + d * 48 * k for k in range(L)]; rd(w, [p for p in Q if 520 < np.linalg.norm(p) < 1090], 50, 28, 45, lambda k, *_, L=L: W.BLUE if k == L - 2 else CROW, normal=Z)
    for q in range(4):
        w.part = "tail"; d = W.unit(at(-0.93, -0.10 - 0.13 * q, 0)); rd(w, [at(-660, 320, 0) + d * 36 * k for k in range(1, 9)], 40, 34, 34, lambda k, *_: W.BLUE if k == 6 else CROW, normal=Z)
    for x, z in ((190, 110), (-190, -90)):
        F = at(x + (190 if z > 0 else -190), -600, z * 2.6); L = curve([at(x, 500, z), at(x * 2.7, 200, z * 1.6), at(x * 2.5, -200, z * 2.3), F], 500, 940, 20); tube_(w, L, [(0, 70), (0.3, 36), (1, 28)], "leg", 26, 22, lambda t, a, i, q: W.BLUE if i % 4 == 0 and t > 0.3 else CROW, Z)
        for t in (-0.7, 0, 0.7, math.pi):
            v = at(math.cos(t), 0, math.sin(t)); w.part = "claw"; rd(w, [L[-1] - Y * 20 + v * 34 * k for k in range(1, 5)], 26, 34, 33, CROW, normal=Y)


def tape(w):
    for y0, y1, ph in ((-300, -380, 0.0), (-470, -420, 1.3)):              # everybody behind the tape
        n = 58
        for i in range(n):
            a = i / n * math.tau; r = 900 + 20 * math.sin(4 * a + ph); p = at(r * math.cos(a), y0 + (y1 - y0) * (0.5 + 0.5 * math.sin(2 * a + ph)), r * math.sin(a)); w.part = "tape"; o = at(math.cos(a), 0, math.sin(a))
            if np.linalg.norm(p) < 1105:
                w.plate(p, o, Y, (math.tau * r / n * 0.92, 26, 62), W.BLUE if i % 3 == 0 else TAPE)
    for q in range(8):
        a = q / 8 * math.tau + 0.39; w.part = "post"; rd(w, [at(940 * math.cos(a), -600 + 50 * k, 940 * math.sin(a)) for k in range(6)], 36, 40, 47, TARMAC)
    h, s = man_(w, at(-560, -620, 560), 440, W.unit(at(0.6, 0.5, 0.6)), TAPE, TARMAC, "police"); w.part = "cap"
    for i in range(11):
        a = i / 11 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.plate(h + Y * 84 + o * 66, W.unit(o + Y * 0.3), Y, (34, 40, 36), W.BLUE if i % 3 == 0 else TAPE)
    w.part = "arm"; rd(w, [h - Y * 130 + s * 60 + at(26 * k, 34 * k, 10 * k) for k in range(6)], 48, 46, 40, TAPE)


FONT = {"7": "111001010010010"}


def tarmac(w):
    for j in range(6):
        for i in range(17):
            p = at(-960 + 120 * i, -690, -620 + 250 * j)
            for z in (0, 120):
                q = p + Z * z; w.part = "tarmac"
                if 540 < np.linalg.norm(q) < 1108:
                    w.plate(q, Y, X, (112, 13, 112), W.BLUE if i % 4 == 0 else TARMAC)
    for i in range(4):                                                     # they've put a little number next to it
        for j in range(5):
            w.part = "card"; w.plate(at(420 + 44 * (i - 1.5), -610 + 42 * j, 640), W.unit(at(0, 0.2, 1)), Y, (42, 30, 40), TARMAC)
    for k, on in enumerate(FONT["7"]):
        if on == "1":
            w.part = "number"; w.plate(at(420 - (k % 3 - 1) * 40, -600 + (4 - k // 3) * 36, 684), Z, Y, (38, 40, 34), CROW)


def build(w):
    crow(w)
    tape(w)
    tarmac(w)
    B.first(w, "eye", "knife", "bill", "head", "claw", "leg", "wing", "tail", "body", "number", "card", "cap", "policeface", "arm", "police", "tape", "post", "tarmac")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 820, 1200).tolist(), "target": at(480, 580, 170).tolist(), "fov": 78},
    "oi": {"pos": at(-420, -300, 1220).tolist(), "target": at(-300, -360, 200).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Gull", "Charge"), ("Fox", "Space"))]
HIVES = []
