"""A tortoise with a record for a shell, and the core's the label, and the needle's down.

It's been going round very slowly for thirty years.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tortoiserecord"
SEED = 1728
NAME = "She Had Only Got the One Record"
DESCRIPTION = "It's Brazil, and they've lost the tortoise. She's called Manuela. And they've had the builders in, and somebody's left the door open, so that's that. They've cried. That's 1982. And the dad's a hoarder, he keeps everything, he's got a room upstairs you can't get in. And he's died, and it's thirty years, and they've gone up to clear it. And the son's gone out with a box, it's got an old record player in it, he's put it with the rubbish. And next door's said, are you not taking the tortoise. And he's looked. And she's in there. She's looking at him. She's been up there for thirty years, she'll have had termites, they think, and a drop of water if it came in. And he's gone white. And she's put her head out and she's had a look about, and she's walked off to where her dish was."
SUBJECT = "Manuela, a tortoise lost for thirty years in a storeroom inside a box with a record player, vinyl record shell"
PARTS = {"nucleus": "Homedelivery", "membrane": "Veins", "cytoplasm": ("Ring", "even"), "sky": "Ithoughtitwasfifty"}
ORIGIN = {
    "maker": "a living tortoise called Manuela",
    "today": "a man putting the rubbish out",
    "needs": "a room in Rio de Janeiro that nobody could get in to",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ARM, BOX, TORTOISE = W.TEAMS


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

def tortoise(w):
    for j in range(9):                                                     # it's been going round very slowly
        r = 505 + 38 * j; z = 90 - 0.0011 * (r - 480) ** 2; n = int(math.tau * r / 52)
        for i in range(n):
            a = i / n * math.tau; w.part = "record"; w.plate(ring(a, r, z), W.unit(Z + ring(a, 0.0022 * (r - 480))), ring(a, 1), (math.tau * r / n * 0.94, 16, 34), W.BLUE if j in (0, 4, 8) else BOX if (i * 13 // n) % 13 == 0 and j not in (1, 7) else TORTOISE)
    for j in range(2):
        r = 822; n = 92
        for i in range(n):
            a = i / n * math.tau; w.part = "edge"; w.plate(ring(a, r, -60 - 52 * j), ring(a, 1), Z, (math.tau * r / n * 0.92, 44, 48), W.BLUE if i % 23 == 0 else ARM)
    H = math.radians(112); P = curve([ring(H, 800, -60), ring(H, 880, -20), ring(H, 930, 40)], 700, 1000, 20); tube_(w, P, [(0, 84), (1, 70)], "neck", 34, 26, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else TORTOISE, Z); c = ring(H, 965, 90); f = W.unit(ring(H, 0.45) + Z * 0.85); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (98, 86, 104), 170, (30, 28, 30), lambda i, d: W.BLUE if i % 17 == 0 else TORTOISE); w.part = "mouth"; rd(w, [c + f * 98 + s * (k - 2) * 24 - u * (34 - 3 * (k - 2) ** 2) for k in range(5)], 22, 28, 23, BOX)
    for m in (-1, 1):
        eye_(w, c + s * m * 66 + u * 26 + f * 62, W.unit(s * m + f * 0.9), u, 42, ARM)
    for q, g in enumerate((38, 158, 214, 326)):
        a = math.radians(g); L = curve([ring(a, 800, -70), ring(a + 0.06, 900, -40), ring(a + (0.16 if q in (0, 3) else -0.16) * 0.4, 1010, 10)], 700, 1080, 20); tube_(w, L, [(0, 96), (1, 82)], "leg", 36, 26, lambda t, f1, i, q1: BOX if (i + 2 * q1) % 7 == 0 else TORTOISE, Z); w.part = "claw"
        for k in range(-2, 3):
            rd(w, [ring(a + 0.05 * k, 1040 + 20 * e, 60) for e in range(3)], 32, 40, 20, ARM)
    w.part = "tail"; rd(w, [ring(math.radians(286), 850 + 22 * k, -40) for k in range(6)], 44, 40, 22, TORTOISE, taper=lambda t: 1.2 - 0.8 * t)


def player(w):                                                             # and the needle's down
    b = at(-690, 560, 200); w.part = "pivot"
    for j in range(4):
        for r, n in ((96, 16), (50, 9)):
            for i in range(n):
                a = i / n * math.tau; w.plate(b + ring(a, r) + Z * 40 * (j - 1), Z if j == 3 else ring(a, 1), ring(a, 1) if j == 3 else Z, (math.tau * r / n * 0.88, 40, 42), W.BLUE if j == 2 else ARM) if (r > 60 or j == 3) and np.linalg.norm(b + ring(a, r) + Z * 40 * (j - 1)) < 1106 else None
    T = curve([b + Z * 150, at(-640, 260, 330), at(-560, -20, 320), at(-440, -300, 260)], 500, 1050, 22); w.part = "arm"; w.rod(list(T), 84, 84, 22, lambda k, *_: W.BLUE if k % 8 == 7 else ARM); w.part = "stylus"; e = T[-1]; d = W.unit(at(0.45, -0.89, 0)); rd(w, [e + d * (24 + 26 * k) - Z * 8 * k for k in range(6)], 100, 66, 25, lambda k, *_: BOX if k in (2, 3) else ARM)
    for i in range(-12, 13):                                               # it's got an old record player in it
        for j in range(-12, 13):
            p = at(84 * i, 84 * j, -330); w.part = "box"
            if 560 < np.linalg.norm(p) < 1104:
                w.plate(p, Z, X, (78, 6, 78), W.BLUE if (i + 12) % 8 == 4 else BOX)


def build(w):
    tortoise(w)
    player(w)
    B.first(w, "eye", "mouth", "head", "neck", "stylus", "arm", "pivot", "claw", "leg", "record", "edge", "tail", "box")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-140, 820, 1080).tolist(), "target": at(-300, 760, 60).tolist(), "fov": 76},
    "needle": {"pos": at(-760, -60, 1000).tolist(), "target": at(-400, -120, 160).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Gecko", "Space"))]
HIVES = []
