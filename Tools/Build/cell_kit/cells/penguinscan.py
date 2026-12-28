"""A penguin stood in the scanner at the airport with its flippers out, being gone over.

It's the core that's going ping.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "penguinscan"
SEED = 1721
NAME = "She Has Asked It to Take Its Belt Off"
DESCRIPTION = "They're going on their holidays, or it's work, I don't know. There's two penguins, and they've come through the airport, and they've got to go through the thing like everybody else. And there's a queue. There's a man with his shoes in his hand. And the first one's gone through, it's just walked, it's gone tip tap tip tap, and nothing. It's got its dinner jacket on. And the other one's gone through and it's gone ping. And they've all looked at it. And she's said, could you put your arms out for me, sir. And it has. It's stood there with its arms out, looking straight ahead. It's what they're like anyway. And she's gone all round it with the wand. And it was the little band on its flipper, it's got its name on. And she's said, have a nice flight. Well. You could've heard a pin drop."
SUBJECT = "Two penguins going through airport security, a walk-through metal detector scanner, flippers out for the wand"
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Abitoverdressed", "cytoplasm": ("Snowflake", "even"), "sky": "Beacon"}
ORIGIN = {
    "maker": "two living penguins with somewhere to go",
    "today": "a lady with a wand",
    "needs": "an airport, on the first day of the holidays",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GATE, STAFF, PENGUIN = W.TEAMS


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

def pen(w, b, f, k, tag, arms):
    """one of them, with its dinner jacket on"""
    f = W.unit(f); s = W.unit(np.cross(Y, f)); L = [b + Y * 21 * i for i in range(int(17 * k))]; n = len(L)
    for i, p in enumerate(L):
        t = i / (n - 1); r = 116 * k * (0.62 + 0.75 * math.sin(0.35 + 2.3 * t)); m = max(8, int(math.tau * r / 36)); w.part = tag
        for q in range(m):
            a = q / m * math.tau; o = s * math.cos(a) + f * math.sin(a); w.plate(p + o * r, o, Y, (math.tau * r / m * 0.88, 40, 19), W.BLUE if math.sin(a) > 0.45 and t < 0.86 else PENGUIN) if 500 < np.linalg.norm(p + o * r) < 1106 else None
    h = L[-1] + Y * 66 * k; w.part = tag + "head"; ball(w, h, (s, Y, f), (78 * k, 74 * k, 80 * k), int(110 * k * k), (26, 34, 26), lambda i, d: W.BLUE if i % 15 == 0 else PENGUIN); w.part = "beak"; rd(w, [h + f * (78 * k + 20 * i) - Y * 3 * i for i in range(4)], 40 * k, 38, 20, GATE, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        eye_(w, h + s * m * 52 * k + Y * 16 * k + f * 54 * k, W.unit(f + s * m * 0.7), Y, 34 * k, STAFF); S = L[int(n * 0.78)] + s * m * 112 * k; d = W.unit(s * m + Y * (0.05 if arms else -1.6)); w.part = "flipper"; rd(w, [S + d * (20 + 26 * i) for i in range(int((13 if arms else 7) * k))], 70 * k, 32, 25, lambda i, *_: STAFF if arms and m > 0 and i == 7 else W.BLUE if i % 6 == 5 else PENGUIN, normal=f, taper=lambda t: 1.15 - 0.5 * t); w.part = "foot"
        for g in (-1, 0, 1):
            rd(w, [b - Y * 26 + s * (m * 52 * k + g * 9 * i) + f * (50 * k + 21 * i) for i in range(4)], 30, 28, 21, GATE)


def gate(w):                                                               # they've got to go through the thing like everybody else
    H = lambda a: (abs(math.cos(a)) ** 6 / 720 ** 4 + abs(math.sin(a)) ** 4 / 1040 ** 4) ** (-1 / 4)
    for j, z in enumerate((-60, 10, 80, 150)):
        for i in range(84):
            a = i / 84 * math.tau; p = ring(a, min(H(a), 1080), z); w.part = "gate"
            if np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(ring(a, 1)), Z, (min(H(a), 1080) * math.tau / 84 * 0.94, 16, 65), W.BLUE if j == 3 and i % 3 or i % 21 == 0 else GATE)
    for q in range(9):
        a = q / 9 * math.tau; w.part = "ping"; rd(w, [ring(a + 0.17, 500 + 24 * k, 130) for k in range(3 + q % 2 * 2)], 34, 34, 23, lambda k, *_: W.BLUE if k == 0 else STAFF)
    slab(w, "floor", at(0, -845, 60), X * 1300, Z * 1300, 13, 13, ANY, lambda i, j: W.BLUE if (i + j) % 5 == 0 else GATE, 6)
    slab(w, "belt", at(-880, -390, 250), X * 210, Z * 900, 4, 15, ANY, lambda i, j: W.BLUE if j % 5 == 0 else STAFF, 26)
    for q, (z, h) in enumerate(((-60, 3), (180, 2), (430, 3))):
        for y in range(h):
            for i in range(3):
                for k in range(3):
                    p = at(-880 + 48 * (i - 1), -345 + 46 * y, z + 48 * (k - 1)); w.part = "bag"
                    if (abs(i - 1) or abs(k - 1)) and np.linalg.norm(p) < 1104:
                        w.plate(p, Y, X, (44, 40, 44), W.BLUE if y == h - 1 else GATE if q % 2 else STAFF)


def build(w):
    pen(w, at(0, 490, -90), Z, 0.98, "big", True)
    pen(w, at(330, -610, 560), at(-0.25, 0.0, 1), 1.0, "next", False)
    pen(w, at(-310, -640, 590), at(0.25, 0.0, 1), 0.9, "last", False)
    gate(w)
    man_(w, at(560, -800, 250), 520, W.unit(at(-0.6, 0, 0.8)), STAFF, PENGUIN, "man"); w.part = "wand"; rd(w, list(curve([at(500, -480, 400), at(430, -330, 470), at(400, -120, 420)], 500, 900, 22)), 40, 40, 22, lambda k, *_: W.BLUE if k > 9 else STAFF)
    B.first(w, "eye", "beak", "foot", "flipper", "bighead", "nexthead", "lasthead", "big", "next", "last", "wand", "manface", "man", "gate", "ping", "belt", "bag", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(220, 860, 1140).tolist(), "target": at(0, 720, 40).tolist(), "fov": 78},
    "queue": {"pos": at(-260, -420, 1220).tolist(), "target": at(0, -620, 460).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Minnow", "Time"), ("Moth", "Charge"), ("Krill", "Space"))]
HIVES = []
