"""Looking down on a runway that goes right round the core, with an aeroplane on it and five terrapins in the way.

They've got the longer legs on it than you'd think. They're not hurrying though.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "terrapinrunway"
SEED = 1839
NAME = "Kindly Remain Seated, They Are Nearly Across"
DESCRIPTION = "There's a big airport in New York and it's next to the water. And every June there's terrapins come up out of it. They want to lay their eggs, and it's got to be sand, and it's got to be dry. And the nice bit's on the other side of the runway. So they go over it. There's a hundred and fifty of them. And there's an aeroplane from Lisbon, it's come all that way, and it's stopped. And the pilot's got on the thing and said, ladies and gentlemen. And he's had to stop, and start again. And they've all looked out of the window. And there's a man come out with a truck, and he's picked them up one at a time and he's said sorry to each one, and he's put them down on the far side. And there's one gone back. She'd left something. And they were forty minutes late, and nobody rang up about it."
SUBJECT = "diamondback terrapins crossing an airport runway to lay eggs, delaying an aeroplane"
PARTS = {"nucleus": "Onlyaminute", "membrane": "Onelegtogo", "cytoplasm": ("Leaf", "even"), "sky": "Ithoughtitwasfifty"}
ORIGIN = {
    "maker": "five living terrapins with somewhere to be",
    "today": "a pilot who had to start again",
    "needs": "an airport in New York, in June",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RUNWAY, PLANE, TERRAPIN = W.TEAMS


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



def ring_(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def terrapin(w, a, r, k, turn):
    """one of them: a where it's got to on the runway, turn which way it's thinking of going"""
    t = ring_(a + math.pi / 2, 1); o = ring_(a, 1); d = W.unit(t * math.cos(turn) + o * math.sin(turn)); s = np.cross(Z, d); b = ring_(a, r, -60)
    for g in range(7):                                                     # the lid
        e = (g + 0.5) / 7 * math.pi / 2; R = 150 * k * math.cos(e); h = 96 * k * math.sin(e); n = max(5, int(math.tau * R / 40))
        for i in range(n):
            q = i / n * math.tau; v = d * math.cos(q) * 1.18 + s * math.sin(q); w.part = "rim" if g == 0 else "shell"; w.plate(b + v * R + Z * (40 + h), W.unit(v * math.cos(e) + Z * math.sin(e)), W.unit(Z * math.cos(e) - v * math.sin(e) + 1e-6), (math.tau * R / n * 0.90, 30, 37), W.BLUE if g == 0 or g == 3 else TERRAPIN)
    c = b + d * 236 * k + Z * 66; lump(w, c, s, Z, d, (52 * k, 46 * k, 62 * k), int(42 * k), 26, lambda i, e: TERRAPIN, "head", 28)
    for m in (-1, 1):
        w.part = "eye"; w.plate(c + s * m * 34 * k + d * 26 * k + Z * 40 * k, W.unit(Z + s * m * 0.7), d, (24, 40, 24), RUNWAY)
        for f, sw in ((1, 0.5 * m), (-1, -0.4 * m)):
            e = W.unit(s * m + d * (0.55 * f + sw)); w.part = "leg"; rd(w, [b + d * 104 * f * k + e * (156 + 27 * j) * k - Z * (4 + 6 * j) for j in range(5)], 74 * k, 40, 27 * k, lambda j, *_: W.BLUE if j == 4 else TERRAPIN, normal=Z)
    w.part = "tail"; rd(w, [b - d * (180 + 24 * j) * k + Z * 16 for j in range(3)], 26, 36, 23, TERRAPIN, normal=Z)


def terrapins(w):
    for q, (a, r, turn) in enumerate(((162, 740, 0.35), (209, 780, 0.1), (256, 730, -0.25), (303, 780, 0.3), (350, 740, 2.75))):
        terrapin(w, math.radians(a), r, 0.98, turn)


def plane(w):                                                              # it's come all the way from Lisbon
    A = np.linspace(math.radians(48), math.radians(110), 50); P = W.resample(np.array([ring_(a, 750, 60) for a in A]), 22); tube_(w, P, [(0, 26), (0.18, 74), (0.35, 92), (0.86, 92), (0.96, 62), (1, 30)], "hull", 44, 20, lambda t, a, i, q: W.BLUE if t > 0.2 and i % 3 == 0 and q in (3, 4, 9, 10) or 0.9 < t < 0.95 else PLANE, Z)
    a = math.radians(80); o = ring_(a, 1); t = ring_(a + math.pi / 2, 1); b = ring_(a, 750, 50)
    for m, L in ((1, 8), (-1, 6)):
        for j in range(L):
            for i in range(3):
                p = b + o * m * (112 + 40 * j) - t * (22 * j) + t * 44 * (1 - i) * (1 - 0.05 * j); w.part = "wing"
                if 470 < np.linalg.norm(p) < 1120:
                    w.plate(p, Z, o, (42 * (1 - 0.05 * j), 40, 38), W.BLUE if j == L - 1 or i == 2 and j % 3 == 1 else PLANE)
        for g in range(4):
            w.part = "engine"; R = 40; c = b + o * m * 214 + t * (96 + 28 * g) - Z * 70
            for i in range(8):
                q = i / 8 * math.tau; v = o * math.cos(q) + Z * math.sin(q); w.plate(c + v * R, v, t, (math.tau * R / 8 * 0.9, 34, 26), W.BLUE if g == 3 else PLANE)
    a = math.radians(51); o = ring_(a, 1); t = ring_(a + math.pi / 2, 1); b = ring_(a, 750, 60)
    for m in (-1, 1):
        w.part = "wing"; rd(w, [b + o * m * (56 + 32 * j) - t * 15 * j for j in range(5)], 74, 40, 30, lambda j, *_: W.BLUE if j == 4 else PLANE, normal=Z)
    w.part = "fin"; rd(w, [b + Z * (70 + 34 * j) - t * 16 * j for j in range(6)], 92, 44, 32, lambda j, *_: W.BLUE if j == 3 else PLANE, normal=o)


def runway(w):
    for j in range(5):
        r = 520 + 118 * j; n = int(math.tau * r / 112)
        for i in range(n):
            b = i / n * math.tau; w.part = "runway"; w.plate(ring_(b, r, -230), Z, ring_(b, 1), (math.tau * r / n * 0.92, 14, 110), W.BLUE if j in (0, 4) or j == 2 and i % 3 == 0 else RUNWAY)
    for i in range(24):                                                    # and the lights
        b = (i + 0.5) / 24 * math.tau; w.part = "lamp"
        for j in range(2):
            w.plate(ring_(b, 1052, -190 + 44 * j), ring_(b, 1), Z, (44, 40, 40), W.BLUE if j else RUNWAY)
    c = ring_(math.radians(134), 600, -100); a = math.radians(134); h, s = man_(w, c - Z * 100, 210, W.unit(Z * 0.6 - ring_(a, 1)), PLANE, RUNWAY, "truckman")


def build(w):
    terrapins(w)
    plane(w)
    runway(w)
    B.first(w, "eye", "head", "rim", "shell", "leg", "tail", "engine", "fin", "wing", "hull", "truckmanface", "truckman", "lamp", "runway")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "plane": {"pos": at(560, 720, 1080).tolist(), "target": at(260, 560, 40).tolist(), "fov": 80},
    "them": {"pos": at(-420, -560, 1000).tolist(), "target": at(-300, -520, 0).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Crab", "Time"), ("Tern", "Charge"), ("Minnow", "Space"))]
HIVES = []
