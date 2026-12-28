"""A rabbit going right over the core with its ears back, at a show jumping, and a very small fence.

It went round the second one. They've let it off.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "rabbitjump"
SEED = 1876
NAME = "A Clear Round, Apart From the One It Ate"
DESCRIPTION = "They have show jumping in Sweden and it's rabbits. It's a proper one. There's fences, and there's a water jump, and there's a man in a tie. And you've got your rabbit on a lead, and it's got a little harness on. And they go round. And there's one gone round lovely, it's gone over the first and it's gone over the red one. And then it's stopped. And it's had a wash. And there's a clock going. And she's stood there with the lead, and you're not allowed to touch it. And everybody's gone quiet. And it's done its one ear. And it's done its other ear. And it's looked at the big one. And it's gone over it from sat down. It's gone three foot in the air. And the man in the tie's stood up. And it's got a rosette. And it's eaten the rosette. And they've given it another, and they've held that one up a bit."
SUBJECT = "rabbit show jumping, kaninhoppning, Swedish rabbit agility with fences and rosettes"
PARTS = {"nucleus": "Windings", "membrane": "Dontclapyet", "cytoplasm": ("Clover", "even"), "sky": "Nobodyelsesturn"}
ORIGIN = {
    "maker": "a living rabbit who has had a wash",
    "today": "a man in a tie who stood up",
    "needs": "the village hall in a small place in Sweden",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HALL, FENCE, RABBIT = W.TEAMS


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



def snout_(w, c, s, u, f, R0, dR, n, a0, step, drop, look, tag="muzzle", k=12):
    for g in range(n):
        R = R0 - dR * g
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(c + f * (a0 + step * g) - u * (drop + 3 * g) + o * R, o, f, (math.tau * R / k * 0.88, 27, step * 0.92), look(g, i))


def floor_(w, y, C, tag="floor", rmax=1000, th=14, stripe=5):
    r = 330
    while r < rmax:
        n = int(math.tau * r / 116)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * y; w.part = tag
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, th, 110), W.BLUE if (i * 3 + int(r / 118)) % (2 * stripe + 1) == 0 else C)
        r += 118

def rabbit(w):
    P = curve([at(-480, 500, 0), at(-280, 640, 0), at(0, 700, 10), at(260, 690, 40), at(400, 660, 80)], 540, 900, 18); tube_(w, P, [(0, 130), (0.3, 190), (0.7, 156), (1, 110)], "body", 40, 12, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else RABBIT, Z)
    c = at(500, 700, 190); f = W.unit(at(0.66, -0.20, 0.72)); s, u = hd(w, c, f, (128, 122, 142), 220, (31, 26, 31), lambda i, d: RABBIT)
    for m in (-1, 1):
        lump(w, c + f * 134 + s * m * 34 - u * 28, s, u, f, (44, 40, 36), 14, 26, lambda i, d: W.BLUE, "cheek", 30); eye_(w, c + s * m * 104 + u * 24 + f * 44, W.unit(s * m + f * 0.6), u, 58, HALL)
        E = [c + u * (96 + 24 * k) - f * (30 + 40 * k) + s * m * (46 + 12 * k) for k in range(9)]; w.part = "ear"; rd(w, [p for p in E if np.linalg.norm(p) < 1110], 72, 40, 46, lambda k, *_: W.BLUE if 1 < k < 7 else RABBIT, normal=W.unit(s * m + u * 0.4 + f * 0.4), taper=lambda t: 0.75 + 0.8 * math.sin(math.pi * t) - 0.2 * t)
        A = curve([at(340, 600, 80 + 70 * m), at(520, 480, 130 + 90 * m), at(700, 440, 160 + 80 * m)], 500, 1000, 20); tube_(w, A, [(0, 66), (1, 42)], "arm", 28, 20, lambda t, a, i, q: W.BLUE if t > 0.8 else RABBIT, Z)
        L = curve([at(-400, 540, 110 * m), at(-560, 380, 150 * m), at(-740, 330, 160 * m)], 520, 1000, 20); tube_(w, L, [(0, 132), (0.6, 78), (1, 50)], "leg", 32, 14, lambda t, a, i, q: RABBIT, Z)
        w.part = "foot"; rd(w, [at(-750 - 32 * k, 310 - 26 * k, 164 * m) for k in range(6)], 64, 46, 38, lambda k, *_: W.BLUE if k > 3 else RABBIT)
        for k in range(2):
            w.part = "whisker"; rd(w, [c + f * 146 + s * m * (74 + 30 * j) - u * (28 + 22 * k) for j in range(4)], 11, 34, 28, W.BLUE)
    w.part = "nose"; w.plate(c + f * 178 - u * 6, f, u, (32, 40, 24), HALL); lump(w, at(-600, 560, 0), X, Y, Z, (78, 78, 70), 34, 31, lambda i, d: W.BLUE, "scut", 34)
    for i in range(18):                                                    # it's got a little harness on
        a = i / 18 * math.tau; v = Y * math.cos(a) + Z * math.sin(a); w.part = "harness"; w.plate(at(180, 694, 30) + v * 178, v, X, (math.tau * 178 / 18 * 0.9, 40, 46), FENCE)


def jumps(w):
    for z in (-430, 470):                                                  # and it's gone over the red one
        for x in (-620, 620):
            for k in range(13):
                p = at(x, -620 + 70 * k, z); w.part = "stand"; w.plate(p, Z, Y, (92, 40, 64), W.BLUE if k % 4 == 3 else FENCE)
            lump(w, at(x, 330, z), X, Y, Z, (62, 62, 62), 26, 33, lambda i, d: W.BLUE if i % 2 else FENCE, "knob", 32)
        for y in (-440, -250):
            for i in range(-7, 8):
                p = at(78 * i, y, z); w.part = "pole"
                if np.linalg.norm(p) > 520:
                    for t in range(5):
                        a = t / 5 * math.tau; v = Y * math.cos(a) + Z * math.sin(a); w.plate(p + v * 30, v, X, (34, 24, 74), W.BLUE if i % 2 else FENCE)
    for x, y, q in ((-880, -300, 0), (880, -330, 1)):                      # it's eaten the rosette
        c = at(x, y, 330)
        for i in range(16):
            a = i / 16 * math.tau; o = X * math.cos(a) + Y * math.sin(a)
            if q and i in (2, 3, 4, 5, 6):
                continue
            w.part = "rosette"; w.plate(c + o * 96, W.unit(Z + o * 0.3), o, (36, 40, 72), W.BLUE if i % 2 else FENCE)
        w.part = "rosette"; w.plate(c + Z * 20, Z, Y, (86, 40, 86), W.BLUE)
        for m in (-1, 1):
            w.part = "ribbon"; rd(w, [c + X * m * (26 + 10 * k) - Y * (136 + 42 * k) for k in range(4)], 44, 34, 40, FENCE, normal=Z)


def hall(w):
    floor_(w, -690, HALL)
    man_(w, at(-560, -640, 700), 260, W.unit(at(0.3, 0.7, 0.6)), HALL, RABBIT, "steward"); man_(w, at(760, -640, -330), 420, W.unit(at(-0.4, 0.5, 0.7)), HALL, RABBIT, "steward")
    L = curve([at(700, -300, -290), at(620, 200, -300), at(330, 520, -230), at(170, 620, -150)], 520, 1000, 38); w.part = "lead"; rd(w, L, 24, 34, 37, W.BLUE)


def build(w):
    rabbit(w)
    jumps(w)
    hall(w)
    B.first(w, "nose", "eye", "whisker", "cheek", "ear", "head", "harness", "scut", "arm", "foot", "leg", "body", "lead", "knob", "rosette", "ribbon", "stand", "pole", "stewardface", "steward", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(720, 800, 1260).tolist(), "target": at(380, 620, 120).tolist(), "fov": 72},
    "rosette": {"pos": at(860, -120, 1240).tolist(), "target": at(620, -300, 220).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Swallow", "Space"))]
HIVES = []
