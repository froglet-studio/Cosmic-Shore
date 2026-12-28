"""A goldfish in a plastic bag from the fair, going round the core, and a hand on the top of the bag.

It's looking at the bus.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goldfishbag"
SEED = 1793
NAME = "He Will Only Be Little, They Said"
DESCRIPTION = "There's a girl got a goldfish at the fair. She'd hooked a duck, and it'd got a number on the bottom, and the man's unhooked a bag. And she's taken it home on the bus. She's holding it up by the knot, and it's looking at everybody. It's looking at the lights. She's called it Splash. And her mum's said, well, it won't last the week, they don't. So they've put it in the washing up bowl. And then they've got it a bowl. And it's lasted the week. And they've got it a tank. And they've got it a bigger tank. She's gone to big school, she's got a job, she's got a little girl. And it's still there. It was forty four. It'd had more birthdays than the bus had. It'd gone silver. They'd only hooked the one duck."
SUBJECT = "a fairground goldfish carried home in a plastic bag that lived forty four years"
PARTS = {"nucleus": "Nobodybreatheout", "membrane": "Foam", "cytoplasm": ("Bubbles", "even"), "sky": "Inorderoftail"}
ORIGIN = {
    "maker": "a living goldfish with a long way to go",
    "today": "a girl who had hooked a duck",
    "needs": "a fair, and then a bus, and then forty four years",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FAIR, BAG, GOLDFISH = W.TEAMS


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


def fish(w):
    P = curve([at(660 * math.cos(a), 660 * math.sin(a), 170 + 60 * math.cos(2 * a)) for a in np.linspace(math.radians(-128), math.radians(66), 8)], 620, 720, 20); n = len(P)
    tube_(w, P, [(0, 52), (0.18, 92), (0.55, 172), (0.85, 150), (1, 112)], "body", 41, 19, lambda t, f, i, q: W.BLUE if (i % 4 == 3 and q % 2 == 0) else GOLDFISH, Z)
    c = at(205, 650, 215); f = W.unit(at(-0.88, 0.20, 0.42)); s, u = hd(w, c, f, (124, 130, 132), 230, (31, 26, 31), lambda i, d: GOLDFISH)
    for m in (-1, 1):                                                      # it's looking at everybody
        e = c + s * m * 116 + u * 24 + f * 34; o = W.unit(s * m + f * 0.25)
        for r, k, C in ((50, 11, W.BLUE), (18, 4, FAIR)):
            for i in range(k):
                a = i / k * math.tau; v = f * math.cos(a) + u * math.sin(a); w.part = "eye"; w.plate(e + o * 14 + v * r, o, W.unit(v), (math.tau * r / k * 0.88, 30, 40), C)
    for i in range(9):
        a = i / 9 * math.tau; w.part = "mouth"; w.plate(c + f * 146 - u * 20 + (s * math.cos(a) + u * math.sin(a)) * 32, W.unit(f), s * math.cos(a) + u * math.sin(a), (22, 40, 22), W.BLUE)
    for q in range(7):                                                     # and there's a great deal of tail
        t = q / 6 - 0.5; b = P[0]; d0 = W.unit(P[0] - P[4]); o = W.unit(np.cross(d0, Z)); d = W.unit(d0 * 0.9 + o * 1.7 * t + Z * 0.25 * math.cos(3 * t)); w.part = "tail"; rd(w, [b + d * (40 + 33 * k) for k in range(11 if abs(t) > 0.3 else 8)], 40, 28, 32, lambda k, *_: W.BLUE if k % 4 == 3 else GOLDFISH, normal=Z, taper=lambda v: 0.7 + 0.8 * v)
    for k in range(int(n * 0.35), int(n * 0.86), 2):
        o = W.unit(P[k] - Z * (P[k] @ Z)); g = 3 + int(4 * math.sin(math.pi * (k / n - 0.35) / 0.51)); w.part = "fin"; rd(w, [P[k] + o * (184 + 28 * h) - W.unit(P[k + 1] - P[k]) * 10 * h for h in range(g)], 32, 26, 27, lambda h, *_: W.BLUE if h == g - 1 else GOLDFISH)
    for m in (-1, 1):
        b = P[int(n * 0.74)] + Z * 90 * m; d = W.unit(at(0.3, -0.5, 0.55 * m)); w.part = "fin"; rd(w, [b + d * (110 + 26 * h) for h in range(5)], 74, 26, 25, lambda h, *_: W.BLUE if h % 2 else GOLDFISH, normal=W.unit(Z + X * 0.5))


def bag(w):
    for i in range(26):                                                    # you can see right through it
        a = (i + 0.5) / 26 * math.tau; Q = []
        if math.sin(a) > 0.80:
            continue
        for y in np.linspace(-900, 900, 40):
            r = 930 * math.sqrt(max(0.0, 1 - (y / 930) ** 2)) ** 0.75 if y < 560 else 0; r = r if y < 560 else (930 * math.sqrt(1 - (560 / 930) ** 2) ** 0.75) * max(0.10, 1 - (y - 560) / 330) ** 1.1
            Q.append(at(r * math.cos(a), y, r * math.sin(a)))
        Q = W.resample(np.array(Q), 52); w.part = "bag"; rd(w, Q, 24 if i % 2 else 32, 18, 46, lambda k, *_, i=i: W.BLUE if (k + i) % 4 == 0 else BAG)
    for j in range(3):
        for i in range(11):
            a = i / 11 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "knot"; w.plate(at(0, 890 + 34 * j) + o * (62 - 8 * (j == 1) * 2), o, Y, (34, 34, 30), W.BLUE if j == 1 else BAG)
    for i in range(3):                                                     # where the water comes up to
        r = (690, 760, 830)[i]; m = int(math.tau * r / 62)
        for k in range(m):
            a = k / m * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = at(0, 470 + 8 * math.sin(5 * a)) + o * r * 0.98
            w.part = "top"; w.plate(p, Y, o, (math.tau * r / m * 0.84, 28, 48), W.BLUE if k % 3 == 0 else BAG) if abs(o @ X) > 0.55 or o @ Z < 0 else None


def hand(w):                                                               # she's holding it up by the knot
    for g in range(4):
        w.part = "finger"; rd(w, [at(90 - 30 * k, 1010 - 27 * g, 90 + 14 * math.sin(k)) for k in range(6)], 30, 44, 30, lambda k, *_: W.BLUE if k == 5 else FAIR)
    w.part = "finger"; rd(w, [at(60 - 22 * k, 1040 - 4 * k, 150) for k in range(4)], 36, 40, 26, FAIR)
    A = [at(120 + 40 * k, 955 - 1.5 * k * k - 4 * k, 60 - 6 * k) for k in range(13)]; tube_(w, W.resample(np.array(A), 21), [(0, 58), (1, 70)], "sleeve", 31, 46, lambda t, f, i, q: W.BLUE if i % 4 == 0 else FAIR, Z)
    for q in range(9):                                                     # and the duck that she hooked, and its friends
        a = q / 9 * math.tau; p = at(560 * math.cos(a), -940, 430 * math.sin(a) + 30); lump(w, p, X, Y, Z, (72, 42, 50), 22, 32, lambda i, d: W.BLUE if d[1] < -0.3 else FAIR, "duck", 44); lump(w, p + at(52, 58), X, Y, Z, (34, 32, 32), 14, 24, lambda i, d: FAIR, "duck", 26)


def build(w):
    fish(w)
    hand(w)
    bag(w)
    B.first(w, "eye", "mouth", "head", "fin", "tail", "body", "finger", "sleeve", "knot", "bag", "top", "duck")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-120, 640, 1240).tolist(), "target": at(80, 540, 220).tolist(), "fov": 78},
    "tail": {"pos": at(-260, -640, 1100).tolist(), "target": at(-240, -460, 180).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Butterfly", "Charge"), ("Bee", "Space"))]
HIVES = []
