"""A camel stood in the road in the snow, over the core, with snow on both its humps.

It's not doing anything about it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "camelsnow"
SEED = 1724
NAME = "It Was Going to Be a Circus"
DESCRIPTION = "It's Pennsylvania, and it's snowing, and it's a proper one, it's up to the doors. And there's a lorry stuck. It's a circus one. It's got nine animals in it that ought to be somewhere hot. And they can't leave them in there. So somebody's got to walk them. And there's a lady in her car, she's in the queue, she's got the heater on. And there's a camel gone past the window. It's just gone past. It's got its eyelashes full. It's got a man holding on to it, he's only got his jumper. And she's not said anything. She's turned the radio down. And there's another one behind it. It's a donkey, she thinks, or it's a small horse. And she's got home at midnight, and he's said, was it bad. And she's said, there was a camel. And he's said, have a sit down."
SUBJECT = "A circus camel standing in a snowstorm on a highway in Pennsylvania after its lorry got stuck"
PARTS = {"nucleus": "Onemorerow", "membrane": "Onlyforaminute", "cytoplasm": ("Snowflake", "even"), "sky": "Notthefishone"}
ORIGIN = {
    "maker": "a living camel who was told Florida",
    "today": "a lady with the heater on",
    "needs": "a road in Pennsylvania, in March 2015",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, SNOW, CAMEL = W.TEAMS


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

def camel(w):
    P = curve([at(-430, 560, 40), at(-250, 640, 60), at(90, 640, 80), at(350, 580, 120)], 560, 800, 21); tube_(w, P, [(0, 110), (0.35, 158), (0.75, 158), (1, 112)], "camel", 42, 22, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else CAMEL, Z)
    for x in (-250, 80):
        for j in range(5):
            r = 124 * math.sqrt(max(0.05, 1 - (j / 5.0) ** 2)); n = max(6, int(math.tau * r / 40)); w.part = "cap" if j > 2 else "hump"
            for i in range(n):
                a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.plate(at(x, 790 + 40 * j, 70) + o * r, W.unit(o + Y * 0.18 * j), Y, (math.tau * r / n * 0.9, 32, 40), SNOW if j > 2 else CAMEL)
        w.part = "cap"; w.plate(at(x, 985, 70), Y, X, (90, 34, 90), SNOW)
    N = curve([at(380, 580, 140), at(590, 480, 190), at(720, 610, 200), at(700, 780, 210)], 560, 1080, 21); tube_(w, N, [(0, 108), (0.4, 80), (1, 60)], "neck", 36, 24, lambda t, f, i, q: SNOW if i % 9 == 8 else CAMEL, Z)
    c = at(690, 800, 240) * 0.97; f = W.unit(at(-0.35, -0.08, 0.93)); s, u = hd(w, c, f, (86, 82, 98), 150, (28, 26, 28), lambda i, d: CAMEL); w.part = "snout"; w.rod([hold(c + f * (82 + 21 * k) - u * (6 + 4 * k), 500, 1116) for k in range(6)], 92, 80, 21, lambda k, *_: W.BLUE if k == 3 else CAMEL, taper=lambda t: 1.05 - 0.25 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 70 + u * 28 + f * 44, W.unit(s * m + f * 0.8), u, 42, ROAD); w.part = "lash"; rd(w, [c + s * m * (74 + 8 * k) + u * 62 + f * (44 + 10 * k) for k in range(3)], 26, 24, 20, SNOW); w.part = "ear"; rd(w, [c + s * m * (60 + 14 * k) + u * (74 + 14 * k) - f * 20 for k in range(3)], 36, 30, 20, CAMEL)
        for x0, x1 in ((-400, -470), (340, 440)):
            L = curve([at(x0, 520, 70 + 70 * m), at(x1, 260, 90 + 96 * m), at(x1 + (30 if x0 < 0 else -10), -60, 100 + 100 * m), at(x1, -640, 110 + 100 * m)], 505, 960, 22); w.part = "leg"; w.rod(list(L), 78, 74, 22, lambda k, *_: SNOW if k > len(L) - 7 else W.BLUE if k % 9 == 8 else CAMEL, taper=lambda t: 1.35 - 0.6 * math.sqrt(t))
    w.part = "tail"; rd(w, [at(-545 - 8 * k, 560 - 24 * k, 40) for k in range(8)], 32, 32, 24, lambda k, *_: SNOW if k > 5 else CAMEL)


def road(w):                                                               # it's up to the doors
    for i in range(760):
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 760); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -760 + 34 * math.sin(x / 90) * math.sin(z / 120) + (60 if abs(x) > 420 else 0), z); w.part = "snow"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y + X * 0.2 * math.sin(x / 90)), X, (54, 20, 54), W.BLUE if i % 9 == 0 else SNOW)
    for m, z0 in ((-1, 0), (1, -420)):                                     # she's got the heater on
        c0 = at(720 * m, -560, 300 + z0) if m < 0 else at(700, -480, -420)
        for i in range(5 if m < 0 else 6):
            for j in range(4 if m < 0 else 8):
                for k in (-1, 1):
                    p = c0 + at(56 * (i - 2), 52 * (j - 1), 110 * k); w.part = "car" if m < 0 else "lorry"
                    glass = m < 0 and j == 2 and i in (1, 2, 3)
                    if np.linalg.norm(p) < 1104 and not glass:
                        w.plate(p, Z, X, (48, 40, 52), W.BLUE if j == (1 if m < 0 else 5) else ROAD)
            for k in range(-1, 2):
                p = c0 + at(56 * (i - 2), 52 * (3 if m < 0 else 7) - 24, 62 * k); w.part = "roof"; w.plate(p, Y, X, (56, 40, 52), SNOW) if np.linalg.norm(p) < 1104 else None
    man_(w, at(600, -650, 330), 420, W.unit(at(0.2, 0, 1)), ROAD, CAMEL, "man"); w.part = "rope"; rd(w, list(curve([at(600, -260, 420), at(690, 60, 420), at(700, 520, 380)], 520, 1100, 24)), 24, 26, 24, lambda k, *_: W.BLUE if k % 4 == 3 else ROAD)


def build(w):
    camel(w)
    road(w)
    B.first(w, "eye", "lash", "snout", "ear", "head", "neck", "cap", "hump", "camel", "leg", "tail", "rope", "manface", "man", "car", "roof", "lorry", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 900, 1120).tolist(), "target": at(520, 740, 180).tolist(), "fov": 78},
    "car": {"pos": at(-700, -260, 1080).tolist(), "target": at(-420, -420, 120).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Swallow", "Time"), ("Moth", "Charge"), ("Equus", "Space"))]
HIVES = []
