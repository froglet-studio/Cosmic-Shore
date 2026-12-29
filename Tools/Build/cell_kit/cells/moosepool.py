"""A moose sat in a paddling pool with the core for the beach ball, and two calves waiting for a go.

The pool's got ducks on it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "moosepool"
SEED = 1761
NAME = "It Was Meant to Be for the Grandchildren"
DESCRIPTION = "There's a lady in Alaska, and it's a hot day, it's twenty-six, they're not used to it. And she's got the paddling pool out, she's filled it with a hose, and she's gone in for the towels. And she's come out. And there's a moose sat in it. She's got in with all of her legs, she's folded them up, and she's just lowered it down, you could hear it. And all the water's come over the sides. And she's shut her eyes. And there's two calves come round by the shed, and one's found the sprinkler. It's jumped straight up in the air. Then it's gone back and done it again. So she's put the towels down. They've been there two hours. The grandchildren are all in a row at the window. And it's gone a bit flat, on the one side, and nobody's going out to tell her."
SUBJECT = "a moose cow and two calves cooling off in a garden paddling pool with a sprinkler in Anchorage, Alaska"
PARTS = {"nucleus": "Notthroughthedoor", "membrane": "Cilia", "cytoplasm": ("Drop", "even"), "sky": "Thatsnotoneofus"}
ORIGIN = {
    "maker": "a living moose with two calves, on a hot day",
    "today": "a lady with an armful of towels",
    "needs": "a back garden in Alaska, in July",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LAWN, POOL, MOOSE = W.TEAMS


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


def moose(w):
    P = curve([at(-560, -330, -60), at(-600, 10, -60), at(-530, 330, -20), at(-390, 540, 60), at(-240, 640, 130)], 570, 900, 20); tube_(w, P, [(0, 170), (0.4, 195), (0.75, 170), (1, 110)], "body", 42, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else MOOSE, Z)
    c = at(-160, 690, 190); f = W.unit(at(0.72, -0.40, 0.57)); s, u = hd(w, c, f, (112, 124, 130), 160, (33, 26, 33), lambda i, d: MOOSE)
    M = curve([c + f * 90 - u * 10, c + f * 220 - u * 14, c + f * 330 - u * 50, c + f * 380 - u * 120], 520, 1000, 19); tube_(w, M, [(0, 96), (0.45, 80), (0.75, 108), (1, 62)], "muzzle", 33, 25, lambda t, f1, i, q: MOOSE if t < 0.94 else W.BLUE, s)
    for m in (-1, 1):
        e = c + s * m * 104 + u * 44 + f * 52; o = W.unit(s * m + f * 0.3); w.part = "eye"; rd(w, [e + o * 14 + f * 17 * (k - 1.5) - u * 6 * abs(k - 1.5) for k in range(4)], 22, 24, 17, POOL)
        lump(w, c + f * 350 - u * 62 + s * m * 88, s, u, f, (26, 32, 38), 12, 25, lambda i, d: POOL, "nostril")
        w.part = "ear"; rd(w, [c + s * m * (100 + 26 * k) + u * (60 + 16 * k) - f * 50 for k in range(6)], 54, 24, 28, MOOSE, normal=f, taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * (0.15 + 0.8 * t)))
    for m, tag in ((-1, "l"), (1, "r")):                                   # calves
        K = at(700, -380 + (560 if m > 0 else 0), 260 - 160 * (m > 0)); F = W.unit(at(-0.9, 0.25 * (m > 0), 0.35)); S = W.unit(np.cross(Y, F)); U = np.cross(F, S)
        Q = [K - F * 130 + F * 29 * k for k in range(10)]; tube_(w, [v for v in Q if 520 < np.linalg.norm(v) < 1100], [(0, 74), (0.5, 86), (1, 66)], tag + "calf", 33, 25, lambda t, f1, i, q: W.BLUE if (i + q) % 9 == 0 else MOOSE, Z)
        h = K + F * 210 + U * 130; lump(w, h, S, U, F, (52, 56, 78), 50, 27, lambda i, d: MOOSE, tag + "calfhead"); w.part = tag + "calfhead"; rd(w, [h + F * (80 + 22 * k) - U * (14 + 5 * k) for k in range(4)], 60, 58, 21, lambda k, *_: W.BLUE if k == 3 else MOOSE); rd(w, [K + F * 130 + (h - K - F * 130) * k / 5 for k in range(6)], 70, 66, 24, MOOSE)
        for g in (-1, 1):
            w.part = tag + "calfeye"; w.plate(h + S * g * 54 + U * 16 + F * 26, S * g, U, (28, 24, 28), POOL); w.part = tag + "calfear"; rd(w, [h + S * g * (40 + 20 * k) + U * (48 + 18 * k) - F * 28 for k in range(4)], 36, 22, 25, MOOSE, normal=F)
            for d, a in ((-100, 0.25 * (m > 0)), (100, -0.1)):
                w.part = tag + "calfleg"; rd(w, [K + F * (d - a * 90 * k / 3) + S * g * 46 - U * (90 + 26 * k) for k in range(9)], 32, 32, 25, lambda k, *_: W.BLUE if k == 8 else MOOSE)
    for q, (A, C2) in enumerate(((at(-330, -330, 330), at(60, -545, 480)), (at(-560, -400, 240), at(-300, -640, 480)))):   # all of her legs
        w.part = "knee"; tube_(w, curve([A, (A + C2) / 2 + Y * 120 + Z * 60, C2], 560, 900, 20), [(0, 88), (1, 50)], "knee", 33, 24, lambda t, f1, i, q1: W.BLUE if t > 0.88 else MOOSE, Z)


def pool(w):
    for j in range(3):                                                     # three rings, and one's a bit flat
        for i in range(52):
            a = i / 52 * math.tau; R = 735; y = -560 + (92 - 26 * (math.cos(a) < -0.5)) * j
            for g in range(7):
                e = g / 7 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(0, y) + o * (R + 50 * math.cos(e)) + Y * 46 * math.sin(e); w.part = "rubber"
                if 540 < np.linalg.norm(p) < 1105:
                    w.plate(p, W.unit(o * math.cos(e) + Y * math.sin(e)), Y * math.cos(e) - o * math.sin(e), (math.tau * R / 52 * 0.88, 14, 38), W.BLUE if (i + 3 * j) % 7 == 0 else POOL)
    for r in range(4):
        R = 200 + 150 * r; n = int(math.tau * R / 88); w.part = "water"
        for i in range(n):
            a = (i + 0.5 * (r % 2)) / n * math.tau; p = at(R * math.cos(a), -560 + 14 * math.sin(3 * a + r), R * math.sin(a)); w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (76, 15, 128), W.BLUE if (i + r) % 3 else POOL) if np.linalg.norm(p) > 540 else None


def garden(w):
    slab(w, "lawn", at(0, -725, 0), X * 1600, Z * 1600, 21, 21, ANY, lambda i, j: W.BLUE if (i * 5 + j * 7) % 11 == 0 else LAWN, 24)
    for q in range(13):                                                    # it's found the sprinkler
        a = math.radians(12 + 13 * q); w.part = "sprinkler"; rd(w, [at(860 - 18 * k * math.cos(a) * 0.9, -640 + 36 * k - 1.7 * k * k * (1 - 0.6 * math.sin(a)), -330 + 26 * k * math.sin(a)) for k in range(15)], 15, 15, 30, lambda k, *_: LAWN if k % 3 else W.BLUE)
    for m in range(12):                                                    # and a fence
        x = -880 + 160 * m; w.part = "fence"; rd(w, [at(x, -560 + 44 * k, -560 - 0.12 * (600 - abs(x)) * 0) for k in range(9)], 110, 26, 42, lambda k, *_: W.BLUE if k in (2, 6) else LAWN, normal=Z)


def build(w):
    moose(w)
    pool(w)
    garden(w)
    B.first(w, "eye", "nostril", "muzzle", "ear", "head", "lcalfeye", "rcalfeye", "lcalfhead", "rcalfhead", "lcalfear", "rcalfear", "lcalfleg", "rcalfleg", "lcalf", "rcalf", "knee", "body", "rubber", "sprinkler", "water", "fence", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "moose": {"pos": at(180, 680, 1220).tolist(), "target": at(-140, 520, 150).tolist(), "fov": 82},
    "calves": {"pos": at(820, 260, 1080).tolist(), "target": at(620, -120, 160).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Mass"), ("Hare", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
