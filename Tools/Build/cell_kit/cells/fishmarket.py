"""A sea lion with its chin up over the core, at the counter of a fish market, and a pelican behind it in the queue.

It comes every day. It hasn't got any money.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "fishmarket"
SEED = 1610
NAME = "It Was Here Before You"
DESCRIPTION = "It's only a slab with a roof on. The boats come up at the back, and there's two ladies in wellingtons with a knife each, and they're ever so quick. And there's you, you'd like some tuna, please. And there's something leaning on your leg. It's a sea lion. It's got its chin on the counter. It's got a face like a wet Labrador and it's looking at the fish, and it's looking at the lady, and it's looking at the fish. She doesn't even look down, she just moves it over with her hip. There's a pelican behind it. There's another pelican behind that, he's got his mouth open already. There's a big lizard on the floor doing the bits. And every time she cuts one up there's a tail or a skin that's no good to anybody, and she holds it out behind her, like that, and it's gone. She calls it the same name as her brother-in-law. They tried to put a fence up once. It learned the gate."
SUBJECT = "A living wild sea lion at a fish market counter in the Galapagos, sitting up begging for fish beside a fishmonger, with a pelican."
PARTS = {"nucleus": "Itisnotintherules", "membrane": "Bazaar", "cytoplasm": ("Goodcatch", "even"), "sky": "Thatisabigone"}
ORIGIN = {
    "maker": "a living sea lion, and a slab of tuna",
    "today": "a lady in wellingtons",
    "needs": "the fish market at Puerto Ayora, in the Galapagos",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SLAB, FISH, LION = W.TEAMS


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


def lion(w):
    P = curve([at(-330, -640, 60), at(-620, -540, 60), at(-760, -240, 80), at(-700, 150, 100), at(-520, 470, 130), at(-240, 660, 170), at(40, 700, 230)], 630, 830, 22); tube_(w, P, [(0, 70), (0.18, 150), (0.42, 205), (0.68, 170), (0.86, 118), (1, 104)], "lion", 38, 9, lambda t, f, i, q: W.BLUE if i % 8 == 7 else LION, Z)
    c = at(140, 700, 270); f = W.unit(at(0.93, 0.10, 0.35)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (122, 118, 142), 230, (34, 12, 34), lambda i, d: W.BLUE if i % 12 == 0 else LION); w.part = "muzzle"; w.rod([c + f * (124 + 22 * i) - u * 18 for i in range(4)], 106, 84, 22, lambda i, *_: LION, taper=lambda t: 1.1 - 0.3 * t); w.part = "nose"; w.plate(c + f * 220 - u * 2, f, s, (54, 22, 40), FISH)
    for m in (-1, 1):
        eye_(w, c + s * m * 112 + u * 28 + f * 56, W.unit(s * m + f * 0.4), u, 46, FISH); w.part = "ear"; rd(w, [c + s * m * (118 + 8 * i) + u * (20 - 17 * i) - f * (44 + 9 * i) for i in range(3)], 26, 20, 20, W.BLUE)
        for q in range(4):
            w.part = "whisker"; w.rod([c + f * 176 + s * m * (62 + 24 * i) - u * (24 + 12 * q + (3 + 2 * q) * i) - f * 6 * i for i in range(5)], 11, 11, 23, W.BLUE)
    for x, z in ((-560, 330), (-820, -190)):                               # flippers, and one of them on the counter
        F = [at(x + 38 * i, -30 - 52 * i, z + 14 * i) for i in range(9)]; w.part = "flipper"; rd(w, F, 150, 26, 60, lambda i, *_: W.BLUE if i > 6 else LION, normal=W.unit(at(-0.7, -0.3, 0.6)), taper=lambda t: 1.0 - 0.45 * t)
    for m in (-1, 1):
        w.part = "tail"; rd(w, [at(-310 + 36 * i, -650 - 7 * i, 60 + m * (36 + 20 * i)) for i in range(6)], 74, 24, 36, lambda i, *_: W.BLUE if i == 5 else LION, normal=Y)


def fish_(w, c, d, n, k):
    s = np.cross(n, d); w.part = "fish"; w.rod([c + d * k * (0.13 * i - 0.45) for i in range(8)], k * 0.40, k * 0.16, k * 0.125, lambda i, *_: W.BLUE if i in (2, 4) else FISH, normal=n, taper=lambda t: 0.45 + 0.85 * math.sin(math.pi * min(1, t * 0.92 + 0.08)))
    for m in (-1, 1):
        w.plate(c - d * k * 0.60 + s * m * k * 0.11, n, W.unit(d - s * m * 0.7), (k * 0.10, 17, k * 0.26), FISH)


def market(w):
    for i in range(-3, 13):                                                # only a slab
        for j in range(6):
            p = at(64 * i + 120, -430 - 3 * j, 40 + 82 * j); w.part = "slab"
            if 494 < np.linalg.norm(p) < 1110:
                w.plate(p, Y, X, (60, 20, 78), W.BLUE if j in (0, 5) or i == 12 else SLAB)
        for j in range(5):
            p = at(64 * i + 120, -486 - 66 * j, 470); w.part = "front"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Z, X, (60, 16, 62), W.BLUE if (i + j) % 2 else SLAB)
    for q in range(6):
        fish_(w, at(150 + 118 * q, -392, 330 + 60 * (q % 2)), W.unit(at(0.25, 0, 1)), Y, 190)
    b = at(700, -330, 120); h, s = man_(w, b, 470, W.unit(at(-0.6, 0.10, 0.8)), FISH, LION, "lady"); w.part = "scarf"
    for i in range(16):
        a = i / 16 * math.tau; w.plate(hold(h + Y * 74 + X * 84 * math.cos(a) + Z * 84 * math.sin(a), 500, 1115), W.unit(Y + X * math.cos(a) + Z * math.sin(a)), Y, (30, 22, 52), W.BLUE if i % 2 else SLAB)
    A = curve([b + at(-90, 380, 90), b + at(-230, 500, 170), b + at(-300, 760, 210)], 560, 1000, 22); w.part = "arm"; w.rod(list(A), 76, 70, 22, lambda i, *_: LION if i > len(A) - 4 else FISH); fish_(w, A[-1] + at(-20, 150, 20), W.unit(at(-0.1, 1, 0)), Z, 270)      # that's for behind her
    p0 = at(-820, -540, 330); w.part = "pelican"; ball(w, p0, (X, Y, Z), (92, 118, 92), 110, (36, 15, 36), lambda i, d: W.BLUE if i % 5 == 0 else FISH); N = [p0 + at(-10 + 34 * math.sin(0.7 * i), 118 + 27 * i, 6 * i) for i in range(7)]; rd(w, N, 48, 44, 28, lambda i, *_: W.BLUE); w.part = "bill"; rd(w, [N[-1] + at(40 + 27 * i, 34 - 9 * i, 12) for i in range(8)], 62, 46, 27, SLAB, taper=lambda t: 1.2 - 0.8 * t)
    for i in range(330):
        a = i * W.GOLDEN; r = 760 * math.sqrt((i + 0.5) / 330); p = at(r * math.cos(a), -800, r * math.sin(a)); w.part = "floor"
        if np.linalg.norm(p) < 1096:
            w.plate(p, Y, X, (64, 9, 64), W.BLUE if i % 7 == 0 else SLAB)


def build(w):
    lion(w)
    market(w)
    B.first(w, "nose", "eye", "whisker", "ear", "muzzle", "head", "flipper", "tail", "lion", "fish", "ladyface", "scarf", "arm", "lady", "bill", "pelican", "slab", "front", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(260, 760, 1120).tolist(), "target": at(200, 660, 240).tolist(), "fov": 82},
    "slab": {"pos": at(520, -120, 1100).tolist(), "target": at(420, -380, 240).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.45},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Gull", "Time"), ("Minnow", "Charge"), ("Tern", "Space"))]
HIVES = []
