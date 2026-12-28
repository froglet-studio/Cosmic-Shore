"""The front of the big clock, and the core's the middle of it, and the starlings have all sat down on the hands.

It was a quarter to three. It went on being a quarter to three.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "clockstarlings"
SEED = 1640
NAME = "It Went On Being a Quarter to Three"
DESCRIPTION = "It's August, it's getting dark, and they come in off the river, thousands of them, and they want somewhere to sit. And there's a hand. It's fourteen feet long, it's nearly flat, you couldn't ask for better. So one sits on it, and it shouts, and then there's one next to it, and they shove up. And the hand's going up, or it was. It's got to lift them now. There's a man on the bridge, he looks at his watch and he looks up. He gives his watch a shake. He's missed his train, or he hasn't. They were four and a half minutes out by the time anybody went up there. The whole country sets itself by that clock. There's ships. And there's a man leaning out of a little door in the four with a broom, and he can't reach, and he says, go on, hoppit. And they look at him. They all move along by one. It said on the wireless, it said the time will be a little late tonight."
SUBJECT = "Living starlings roosting on the hands of the clock of Big Ben and stopping it in 1949."
PARTS = {"nucleus": "Holdstillsir", "membrane": "Lastonehome", "cytoplasm": ("Feather", "even"), "sky": "Twilight"}
ORIGIN = {
    "maker": "living starlings, and somewhere flat",
    "today": "a man with a broom",
    "needs": "the south side of the clock tower at Westminster, in August 1949",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DIAL, HAND, STARLING = W.TEAMS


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


def starling(w, x, y, k, m, shout):
    """one sitting on the hand; m is the way it looks"""
    P = curve([at(x - m * k * 0.72, y - k * 0.02, 210), at(x - m * k * 0.32, y + k * 0.36, 230), at(x + m * k * 0.02, y + k * 0.66, 250), at(x + m * k * 0.16, y + k * 1.02, 260)], 500, 1100, k * 0.13); tube_(w, P, [(0, k * 0.07), (0.25, k * 0.22), (0.55, k * 0.42), (0.8, k * 0.38), (1, k * 0.26)], "starling", k * 0.22, 11, lambda t, f, i, q: W.BLUE if (i + 2 * q) % 6 == 0 else STARLING, Z)
    c = at(x + m * k * 0.30, y + k * 1.40, 310); f = W.unit(at(0.80 * m, 0.42 if shout else 0.05, 0.50)); s, u = hd(w, c, f, (k * 0.32, k * 0.31, k * 0.35), 44, (k * 0.17, 16, k * 0.17), lambda i, d: W.BLUE if i % 9 == 0 else STARLING)
    for g in ((-1, 1) if shout else (0,)):
        w.part = "bill"; w.rod([c + f * (k * 0.38 + k * 0.13 * i) + u * g * k * 0.045 * i for i in range(4)], k * 0.15, k * 0.13, k * 0.13, HAND, taper=lambda t: 1.2 - 0.7 * t)
    for g in (-1, 1):
        eye_(w, c + s * g * k * 0.30 + f * k * 0.12 + u * k * 0.05, W.unit(s * g + f * 0.3), u, k * 0.18, HAND); w.part = "foot"; rd(w, [at(x + g * k * 0.14, y - k * 0.06 - 20 * i, 250) for i in range(3)], 20, 20, 20, HAND)
    for j in range(3):                                                     # its wing's folded
        for i in range(4 - j):
            p = at(x - m * k * (0.05 + 0.19 * i + 0.10 * j), y + k * (0.46 - 0.17 * i - 0.12 * j), 250 + k * 0.36 - 8 * i); w.part = "wing"; w.plate(p, Z, W.unit(at(-m, -0.75, 0)), (k * 0.13, 15, k * 0.17), W.BLUE if j == 1 else STARLING)


def clock(w):
    for m, L in ((-1, 1040), (1, 1010)):                                   # a quarter to three, near enough
        w.part = "hand"
        n = int((L - 500) / 46)
        for i in range(n + 1):
            x = 500 + (L - 500) * i / n; k = 1 - 0.45 * i / n
            for g in (-1, 1):
                p = at(m * x, 30 * g * k - 6, 200)
                if np.linalg.norm(p) < 1112:
                    w.plate(p, Z, X, (56 * k, 34, 43), W.BLUE if g < 0 else HAND)
    for r, k, th in ((560, 40, 46), (700, 22, 30), (930, 46, 52), (1010, 26, 40)):
        n = int(math.tau * r / 62)
        for i in range(n):
            a = i / n * math.tau; w.part = "ring"; w.plate(ring(a, r, -60), Z, ring(a, 1), (math.tau * r / n * 0.86, 20, k * 1.15), W.BLUE if r in (700, 1010) else DIAL if i % 5 else HAND)
    for h in range(12):                                                    # one to twelve
        a = math.radians(90 - 30 * h); t = ring(a + math.pi / 2, 1); n = (3, 1, 2, 3, 2, 1, 2, 3, 4, 2, 1, 2)[h]
        for g in range(n):
            for j in range(4):
                p = ring(a, 748 + 42 * j, -40) + t * 38 * (g - (n - 1) / 2) * (1.5 if n < 3 else 1); w.part = "numeral"; w.plate(p, Z, ring(a, 1), (24, 26, 38), HAND)
    for i in range(24):                                                    # and all the twiddles
        a = (i + 0.5) / 24 * math.tau
        for j in range(3):
            w.part = "tracery"; w.plate(ring(a + 0.035 * (j % 2) * (1 if i % 2 else -1), 595 + 36 * j, -70), Z, ring(a, 1), (26, 14, 32), DIAL)
    for mx in (-1, 1):
        for my in (-1, 1):
            for j in range(4):
                for i in range(4 - j):
                    p = at(mx * (800 - 74 * i), my * (800 - 74 * j), -170)
                    if 1000 < math.hypot(p @ X, p @ Y) and np.linalg.norm(p) < 1112:
                        w.part = "corner"; w.plate(p, Z, Y, (68, 24, 68), W.BLUE if (i + j) % 2 else DIAL)


def build(w):
    starling(w, -590, 70, 225, -1, True)
    starling(w, -890, 60, 200, 1, False)
    starling(w, 590, 70, 215, 1, False)
    starling(w, 890, 60, 205, -1, True)
    starling(w, -120, 520, 180, -1, False) if False else None
    for a, k, m, sh in ((58, 200, -1, False), (91, 215, 1, True), (124, 200, 1, False)):
        p = ring(math.radians(a), 640); starling(w, p @ X, p @ Y - 20, k, m, sh)
    clock(w)
    c = at(330, -850, 330); h, s = man_(w, c, 170, W.unit(at(0.4, 0.7, 0.6)), HAND, STARLING, "man"); w.part = "broom"; rd(w, [h + at(60 + 22 * i, -60 + 40 * i, 20) for i in range(8)], 18, 18, 44, W.BLUE); rd(w, [h + at(240 + 5 * i, 262 + 9 * i, 20) for i in range(-3, 4)], 60, 44, 12, HAND)
    B.first(w, "eye", "bill", "head", "foot", "wing", "starling", "broom", "manface", "man", "hand", "numeral", "tracery", "corner", "ring")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "birds": {"pos": at(-760, 320, 1080).tolist(), "target": at(-740, 180, 240).tolist(), "fov": 80},
    "man": {"pos": at(420, -520, 1120).tolist(), "target": at(360, -720, 340).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Swallow", "Time"), ("Flittermouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
