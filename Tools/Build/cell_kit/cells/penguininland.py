"""A penguin at one side of the core setting off for the mountains, and everybody else going to the sea.

The core's the sun, he's got it in front of him.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "penguininland"
SEED = 1814
NAME = "He Did Not Look Lost"
DESCRIPTION = "There's a film of some penguins and they're all going to the sea. That's what you do, you go and get your fish. And there's one that's stopped. And he's looked at the sea, and he's looked at where they've come from. And he's turned round, and he's gone off by himself towards the mountains. There's nothing there. It's seventy kilometres of nothing, and then it's mountains. And the feller with the camera's said, can't somebody go and get him, and they've said no, you mustn't. If you fetched him back he'd only set off again. And he's got his arms out a bit. He's going along at a fair lick. And everybody's got a view about it, why he's done it. My sister said he was depressed. I said, he might just want to see a mountain. Nobody's asked him. He's still going, on the film. He gets very small."
SUBJECT = "a lone penguin walking away from the sea towards the mountains of Antarctica"
PARTS = {"nucleus": "Itsaysdrycleanonly", "membrane": "Abitoverdressed", "cytoplasm": ("Snowflake", "even"), "sky": "Afterglow"}
ORIGIN = {
    "maker": "a living penguin who might just want to see a mountain",
    "today": "a feller with a camera who had to leave him be",
    "needs": "seventy kilometres of nothing, and then some mountains",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ICE, COLONY, PENGUIN = W.TEAMS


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


def penguin(w):
    P = curve([at(-560, -560, 200), at(-680, -260, 200), at(-690, 120, 190), at(-600, 440, 180), at(-500, 620, 190)], 600, 900, 20); tube_(w, P, [(0, 130), (0.3, 214), (0.65, 186), (1, 112)], "body", 40, 13, lambda t, f, i, q: PENGUIN, X)
    n0 = len(P)
    for k in range(int(n0 * 0.10), int(n0 * 0.86)):                        # he's got a clean front on
        t = k / n0; R = 214 * (0.62 + 0.46 * math.sin(math.pi * min(1, t * 1.15))) ; d = W.unit(P[min(n0 - 1, k + 1)] - P[k - 1]); o0 = W.unit(X - d * (X @ d)); z0 = np.cross(d, o0)
        if k % 2 == 0:
            for i in range(-3, 4):
                a = i * 0.24 + 0.42; o = W.unit(o0 * math.cos(a) + (z0 if z0 @ Z > 0 else -z0) * math.sin(a)); w.part = "bib"; w.plate(P[k] + o * (R + 30), o, d, (R * 0.21, 26, 36), W.BLUE)
    c = at(-430, 760, 230); f = W.unit(at(0.90, -0.06, 0.42)); s, u = hd(w, c, f, (124, 122, 136), 220, (31, 26, 31), lambda i, d: W.BLUE if d[1] < 0.0 and d[2] < 0.25 and d[2] > -0.45 else PENGUIN)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 26 + f * 56, W.unit(s * m + f * 0.6), u, 46, ICE)
    for k in range(7):
        w.part = "bill"; w.plate(c + f * (138 + 25 * k) - u * (8 + 1.6 * k * k), W.unit(u + f * 0.08 * k), f, (54 - 6 * k, 44 - 4 * k, 24), W.BLUE if k in (1, 2, 3) else PENGUIN)
    for z, d, L in ((400, at(-0.30, -0.86, 0.42), 14), (-10, at(0.42, -0.84, -0.34), 13)):      # he's got his arms out a bit
        d = W.unit(d); b = at(-640, 330, z); w.part = "flipper"; rd(w, [b + d * 38 * k for k in range(L)], 118, 46, 36, lambda k, *_, L=L: W.BLUE if k == L - 1 else PENGUIN, taper=lambda t: 1.1 - 0.6 * t, normal=W.unit(np.cross(d, X)))
    for x, z, y in ((-400, 330, -700), (-650, 110, -740)):
        lump(w, at(x, y, z), X, Y, Z, (110, 42, 66), 44, 30, lambda i, d: W.BLUE if d[0] > 0.6 else PENGUIN, "foot"); 
    w.part = "scut"; rd(w, [at(-640 - 26 * k, -620 - 22 * k, 180) for k in range(7)], 90, 60, 32, PENGUIN, taper=lambda t: 1.1 - 0.6 * t)


def little(w, p, k, sx):
    lump(w, p, X, Y, Z, (44 * k, 84 * k, 42 * k), 30, 28, lambda i, d: W.BLUE if d[0] * sx > 0.35 else COLONY, "colony", 52); lump(w, p + at(8 * sx * k, 108 * k, 0), X, Y, Z, (32 * k, 32 * k, 32 * k), 12, 22, lambda i, d: COLONY, "colony", 40); w.part = "colony"; w.plate(p + at(50 * sx * k, 106 * k, 0), Y, X, (18, 20, 36 * k), W.BLUE)


def ice(w):
    for j in range(13):
        for i in range(21):
            x, z = -1000 + 100 * i + 50 * (j % 2), -640 + 104 * j; p = at(x, -830 + 16 * math.sin(x * 0.01 + j), z)
            if np.linalg.norm(p) < 1110:
                w.part = "ice"; w.plate(p, Y, X, (92, 6, 96), W.BLUE if (2 * i + 3 * j) % 11 == 0 else ICE)
    for q in range(11):                                                    # it's a long way back to where he turned round
        a = math.radians(200 + 15 * q); w.part = "print"; w.plate(at(640 * math.cos(a), -796, 330 + 300 * math.sin(a) * -1 + 34 * (-1) ** q), Y, W.unit(at(-math.sin(a), 0, 0.3)), (56, 60, 70), COLONY)
    for q, (x, h, wd, z) in enumerate(((860, 760, 300, -330), (600, 1240, 400, -600), (230, 960, 330, -760), (900, 420, 210, 60))):      # and then it's mountains
        n = int(h / 62)
        for j in range(n):
            t = j / n; r = wd * (1 - t) ** 1.15; m = max(3, int(math.tau * r / 92))
            for i in range(m):
                a = (i + 0.5 * (j % 2)) / m * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = at(x, -780 + 62 * j, z) + o * r * (0.9 + 0.16 * math.sin(3 * a + q))
                if 520 < np.linalg.norm(p) < 1110:
                    w.part = "mountain"; w.plate(p, W.unit(o + Y * 0.55), Y, (math.tau * r / m * 0.88 if m > 3 else 60, 8, 62), W.BLUE if t > 0.62 else ICE)
    for q in range(9):                                                     # everybody else
        little(w, at(-690 + 128 * (q % 6) + 60 * (q // 6), -640 + 6 * (q % 2), -470 - 150 * (q // 6)), 1.05, -1)
    for q in range(4):
        little(w, at(-330 + 170 * q, -690, 640 - 40 * abs(q - 1)), 0.95, -1)


def build(w):
    penguin(w)
    ice(w)
    B.first(w, "eye", "bill", "head", "bib", "flipper", "foot", "body", "scut", "print", "colony", "mountain", "ice")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 700, 1240).tolist(), "target": at(-320, 560, 180).tolist(), "fov": 78},
    "range": {"pos": at(-300, 260, 1120).tolist(), "target": at(420, -260, -200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Gull", "Time"), ("Hare", "Charge"), ("Krill", "Space"))]
HIVES = []
