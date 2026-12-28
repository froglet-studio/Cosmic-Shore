"""A sheep on a lead going over the core with a stick in its mouth.

Nobody's ever told it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sheeplead"
SEED = 1825
NAME = "Nobody Has Had the Heart to Say"
DESCRIPTION = "There was a lamb and it hadn't got a mother, and they brought it up in the kitchen with the dogs. There were three dogs. And it slept in the basket with them, and it ate out of a bowl. And it's grown up, and it's a sheep, it's a great big sheep. And it thinks it's a dog. It sits. It'll sit for a biscuit. It goes to the door when the post comes. And they take it out on a lead, and it does the lamp posts, and it fetches a stick. And they went past a field once and there were forty sheep in it. And they've all come up to the wall to have a look. And it's looked at them. And it's looked up at him, as if to say, what are those? And he said, never you mind. And it barked. Well, it did its best. And one of the dogs looked at the floor."
SUBJECT = "a hand reared pet sheep that thinks it is a dog, walking on a lead with a stick"
PARTS = {"nucleus": "Onemorerow", "membrane": "Veins", "cytoplasm": ("Paw", "heart"), "sky": "Hundredandfour"}
ORIGIN = {
    "maker": "a living sheep who sleeps in the basket",
    "today": "a man who said never you mind",
    "needs": "a lane, going past a field",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LANE, LEAD, SHEEP = W.TEAMS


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

def wool(w, c, r, tag, C, n=60, seed=0):
    """one lump of it"""
    w.part = tag; ball(w, c, (X, Y, Z), (r, r, r), n, (r * 0.42, 18, r * 0.42), lambda i, d: W.BLUE if (i + seed) % 13 == 0 else C)


def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)


def sheep(w):
    P = curve([at(-660, 470, 10), at(-500, 620, 10), at(-100, 700, 10), at(300, 670, 20), at(500, 620, 40), at(590, 660, 60)], 560, 980, 18)
    tube_(w, P, [(0, 112)] + [(0.10 + 0.075 * k, 206 - 26 * (k % 2)) for k in range(10)] + [(0.88, 150), (1, 120)], "wool", 40, 18, lambda t, a, i, q: W.BLUE if (i % 6 in (0, 1)) and (q + 3 * (i // 6 % 2)) % 6 < 2 else SHEEP, Z)      # it's a great big sheep
    wool(w, at(-720, 560, 30), 78, "wool", SHEEP, 30, 2)
    c = at(660, 730, 230); f = W.unit(at(0.58, -0.30, 0.76)); s, u = hd(w, c, f, (108, 122, 126), 210, (30, 22, 30), lambda i, d: W.BLUE if i % 17 == 0 else SHEEP)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * 28 + f * 56, W.unit(s * m + f * 0.8), u, 54, LANE); w.part = "ear"; rd(w, [c + s * m * (122 + 27 * k) + u * (36 - 9 * k) for k in range(5)], 56, 32, 27, lambda k, *_: W.BLUE if k == 4 else SHEEP, taper=lambda t: 1.1 - 0.5 * t, normal=f)
    for g in range(4):
        R = 74 - 6 * g
        for i in range(11):
            a = i / 11 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "nose"; w.plate(c + f * (118 + 27 * g) - u * 30 + o * R, o, f, (math.tau * R / 11 * 0.86, 22, 25), W.BLUE if g == 3 else SHEEP)
    lump(w, c + u * 120 - f * 20, s, u, f, (92, 50, 82), 30, 32, lambda i, d: SHEEP, "fringe", 28)
    w.part = "stick"; rd(w, [c + f * 176 - u * 92 + s * 33 * k + u * 5 * math.sin(k) for k in range(-8, 9)], 40, 48, 32, lambda k, *_: W.BLUE if k in (3, 11) else LEAD, normal=f)
    for q, (x, z, b) in enumerate(((440, 130, 90), (360, -130, -60), (-440, 130, -90), (-540, -130, 50))):
        L = curve([at(x, 440, z), at(x + b * 0.5, 120, z), at(x + b, -220, z), at(x + b, -560, z)], 480, 980, 20); tube_(w, L, [(0, 66), (1, 42)], "leg", 30, 23, lambda t, a, i, q: W.BLUE if t > 0.9 else SHEEP, Z)


def lead(w):
    c = at(560, 660, 120)                                                  # it's got its own collar
    d = W.unit(at(0.6, 0.35, 0.7)); e = W.unit(np.cross(d, Y)); g = np.cross(e, d)
    for i in range(18):
        a = i / 18 * math.tau; o = e * math.cos(a) + g * math.sin(a); w.part = "collar"; w.plate(c + d * 60 + o * 146, o, d, (48, 50, 50), W.BLUE if i % 6 == 0 else LEAD)
    P = curve([at(540, 500, 260), at(330, 330, 520), at(-120, 230, 640), at(-560, 90, 560), at(-740, -40, 420)], 560, 1000, 32); w.part = "lead"; rd(w, P, 34, 48, 29, lambda k, *_: W.BLUE if k % 5 == 0 else LEAD)
    h, s = man_(w, at(-840, -520, 330), 420, W.unit(at(0.75, 0.1, 0.6)), LEAD, LANE, "man"); w.part = "arm"; rd(w, [at(-800 + 14 * k, -200 + 34 * k, 400) for k in range(6)], 60, 50, 36, LEAD)


def lane(w):
    for j in range(7):
        z = -540 + 180 * j
        for i in range(20):
            p = at(-1000 + 105 * i, -690 + 26 * math.sin(i * 0.5 + j), z)
            if np.linalg.norm(p) < 1115:
                w.part = "lane"; w.plate(p, Y, X, (164, 7, 98), W.BLUE if (3 * i + 5 * j) % 11 == 0 else LANE)
    for j in range(5):                                                     # they've all come up to the wall
        for i in range(17):
            p = at(-900 + 110 * i + 55 * (j % 2), -640 + 62 * j, -590); w.part = "wall"
            if 560 < np.linalg.norm(p) < 1100:
                w.plate(p, Z, Y, (103, 28, 57), W.BLUE if (i * 3 + j) % 8 == 0 else LANE)
    for q in range(6):
        x = -730 + 292 * q; p = at(x, -270, -640); lump(w, p, X, Y, Z, (92, 74, 60), 34, 34, lambda i, d: LEAD, "flock", 30); lump(w, p + at(0, 26, 72), X, Y, Z, (38, 48, 36), 14, 26, lambda i, d: W.BLUE, "flock", 24)


def build(w):
    sheep(w)
    lead(w)
    lane(w)
    B.first(w, "stick", "eye", "nose", "ear", "fringe", "head", "collar", "lead", "leg", "wool", "arm", "manface", "man", "flock", "wall", "lane")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 720, 1240).tolist(), "target": at(400, 540, 140).tolist(), "fov": 78},
    "lane": {"pos": at(-540, -360, 1100).tolist(), "target": at(-140, -340, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Hare", "Time"), ("Swallow", "Charge"), ("Fox", "Space"))]
HIVES = []
