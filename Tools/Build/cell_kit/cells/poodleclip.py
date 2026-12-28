"""A poodle being done, standing over the core, and the core's the last one to do.

She's from a long line of dogs that jump in ponds.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "poodleclip"
SEED = 1664
NAME = "It Is So Her Elbows Keep Warm"
DESCRIPTION = "You think, what a daft way to do a dog. She's got a ball on each foot and she's got a ball on her tail and she's got one on her head with a bow in it, and there's bits in between with nothing on at all. And she's for ducks. She's a gun dog. They'd have her in the water in November, up to here, and all that hair, it fills up, she'd go down like a sofa. So they've cut it off so she can swim. But she'll catch her death, she'll seize up. So they've left it on the joints. That's her ankles, and that's her hips, and that's a big one on the chest for her heart and that. And the bow's so you can see which one's yours when she's out in the middle. So it all makes sense. And then a queen's seen it. Well. And now it's a lady called Maureen, she's got the scissors, she's got a spirit level. She's been doing that leg since dinner time. And the dog's looking out of the window at a duck."
SUBJECT = "standard poodle continental clip, pompons that keep a water dog's joints warm, dog grooming parlour"
PARTS = {"nucleus": "Goodboy", "membrane": "Alittleoffthetop", "cytoplasm": ("Bubbles", "even"), "sky": "Afterglow"}
ORIGIN = {
    "maker": "a living poodle, and a lady called Maureen",
    "today": "a queen of France",
    "needs": "a dog parlour, on a Friday, with the window open",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TABLE, SKIN, POODLE = W.TEAMS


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


def pom(w, c, r, n, tag="pom"):
    """a round one, with curls in it"""
    w.part = tag
    for i, d in enumerate(W.fibonacci(n)):
        p = c + d * r * (1 + 0.05 * (i % 3))
        if 492 < np.linalg.norm(p) < 1118:
            w.plate(p, d, W.unit(np.cross(d, Z) + X * 0.01), (math.sqrt(12.57 * r * r / n) * 0.84,) * 1 + (24, math.sqrt(12.57 * r * r / n) * 0.84), W.BLUE if i % 7 == 0 else POODLE)


def poodle(w):
    P = curve([at(600, 560, 60), at(420, 660, 70), at(160, 690, 80), at(-120, 680, 90)], 650, 840, 21); tube_(w, P, [(0, 112), (0.3, 116), (1, 130)], "skin", 34, 16, lambda t, f, i, q: W.BLUE if i % 5 == 4 else SKIN, Z)
    pom(w, at(-320, 650, 120), 214, 360, "mane"); N = curve([at(-430, 760, 200), at(-540, 800, 310)], 700, 1040, 20); tube_(w, N, [(0, 96), (1, 84)], "neck", 30, 16, lambda t, f, i, q: SKIN, Z)
    c = at(-590, 770, 390); f = W.unit(at(-0.82, -0.12, 0.55)); s, u = hd(w, c, f, (98, 100, 116), 170, (30, 17, 30), lambda i, d: W.BLUE if i % 9 == 0 else SKIN); w.part = "snout"; w.rod([hold(c + f * (104 + 21 * i) - u * 20, 500, 1125) for i in range(6)], 74, 60, 21, lambda i, *_: POODLE if i == 5 else W.BLUE if i == 2 else SKIN, normal=u, taper=lambda t: 1.2 - 0.5 * t)
    pom(w, c + at(70, 128, -40), 128, 130, "topknot")
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 28 + f * 48, W.unit(s * m + f * 0.4), u, 48, POODLE); w.part = "ear"; E = c + s * m * 122 - f * 40 - u * 74
        for i, d in enumerate(W.fibonacci(46)):
            p = E + at((d @ X) * 48, (d @ Y) * 116, (d @ Z) * 48); w.plate(p, d, Y, (34, 22, 48), W.BLUE if i % 6 == 0 else POODLE) if 492 < np.linalg.norm(p) < 1118 else None
        for x0, x1, z0 in ((-330, -560, 150), (560, 680, 90)):             # that's her ankles, and that's her hips
            L = curve([at(x0, 540, z0 + 84 * m), at((x0 + 2 * x1) / 3, 260, z0 + 110 * m), at(x1 + (50 if x0 > 0 else 0), 0, z0 + 120 * m), at(x1, -300, z0 + 120 * m), at(x1, -480, z0 + 120 * m)], 560, 900, 22); w.part = "leg"; w.rod(list(L), 66, 62, 22, lambda i, *_: W.BLUE if i % 6 == 5 else SKIN, taper=lambda t: 1.4 - 0.5 * t); pom(w, at(x1, -330, z0 + 120 * m), 122, 130); w.part = "foot"; rd(w, [at(x1 - 26 * k + 20, -498, z0 + 120 * m) for k in range(4)], 60, 40, 26, lambda k, *_: W.BLUE if k == 3 else SKIN)
        if m > 0:
            pom(w, at(540, 510, 60 + 100 * m), 140, 160)
    T = curve([at(610, 600, 50), at(680, 660, 50), at(700, 690, 50)], 700, 1090, 21); w.part = "tail"; w.rod(list(T), 52, 48, 21, lambda i, *_: W.BLUE if i % 4 == 3 else SKIN); pom(w, at(735, 770, 50), 92, 90)
    for m in (-1, 1):                                                      # and the bow's so you can see
        w.part = "bow"; rd(w, [hold(c + at(70, 262, -30) + s * m * (14 + 24 * k) + u * 8 * k, 500, 1118) for k in range(1, 4)], 70, 24, 24, lambda k, *_: W.BLUE if k == 1 else TABLE, normal=f, taper=lambda t: 0.6 + 0.8 * t)


def parlour(w):
    for i in range(-12, 13):
        for j in range(-4, 9):
            p = at(76 * i, -560, 76 * j - 60); w.part = "table"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (71, 22, 71), W.BLUE if abs(i) == 12 or (i + j) % 7 == 0 else TABLE)
        for j in range(5):
            p = at(76 * i, -620 - 72 * j, 560 - 10 * j); w.part = "front"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Z, Y, (71, 16, 66), W.BLUE if (i % 6 == 0) else TABLE)
    b = at(900, -330, 330); h, s = man_(w, b, 330, W.unit(at(-0.8, 0.1, 0.55)), TABLE, SKIN, "man")
    q = at(760, 60, 440)                                                   # she's got the scissors
    for m in (-1, 1):
        w.part = "scissors"; rd(w, [q + at(-26 * k, 9 * m * k, 0) for k in range(9)], 26, 20, 27, W.BLUE)
        for i in range(9):
            a = i / 9 * math.tau; w.plate(q + at(60 + 40 * math.cos(a), -m * 48 + 40 * math.sin(a), 0), Z, at(math.cos(a), math.sin(a), 0), (26, 22, 22), TABLE)
    for i in range(60):                                                    # and there's a lot of it on the floor
        a = i * W.GOLDEN; r = 280 + 600 * ((i * 0.7549) % 1); p = at(r * math.cos(a), -520, r * math.sin(a) * 0.7 + 120); w.part = "curl"
        if 520 < np.linalg.norm(p) < 1090:
            w.plate(p, W.unit(Y + ring(i, 0.5)), W.unit(X + Z * math.sin(i)), (30, 22, 40), POODLE)


def build(w):
    poodle(w)
    parlour(w)
    B.first(w, "eye", "bow", "snout", "head", "topknot", "ear", "neck", "mane", "pom", "skin", "leg", "foot", "tail", "scissors", "manface", "man", "curl", "table", "front")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 860, 1200).tolist(), "target": at(-440, 740, 240).tolist(), "fov": 80},
    "back": {"pos": at(800, 420, 1160).tolist(), "target": at(560, 420, 80).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Butterfly", "Charge"), ("Swallow", "Space"))]
HIVES = []
