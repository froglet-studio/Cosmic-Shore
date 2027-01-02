"""A crab on the top of a child's bucket, holding on with both hands, and the core's in there with the water.

It was put in the bucket. It's decided it's its bucket.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crabbucket"
SEED = 2133
NAME = "It Is Not Coming Out of There Now It Has Got a Handle"
DESCRIPTION = "A crab on the top of a child's bucket, holding on with both hands, and the core's in there with a bit of water. It got caught off the harbour wall, with bacon. And she's looked at it all day. She's called it Susan. And it's time to go home, and they've tipped the bucket up, and it hasn't come out. They've shook it. And it's come up on the rim, and it's got hold. It's had a very good day. It's had eleven bits of bacon. It's got a spade. And her dad's gone to get it from behind, like the man on the harbour showed him. And he's sat down in the sea. And the tide's coming in. And there's a very small girl with one shoe on, stood in the car park, with the bucket held out in front. It's allowed in the front."
SUBJECT = "a shore crab holding on to the rim of a child's seaside bucket"
PARTS = {"nucleus": "Pumice", "membrane": "Cilia", "cytoplasm": ("Scallop", "even"), "sky": "Seaside"}
ORIGIN = {
    "maker": "a living shore crab that's had eleven bits of bacon",
    "today": "a girl who's called it Susan",
    "needs": "a harbour with a wall to fish off",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHORE, BUCKET, CRAB = W.TEAMS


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


def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z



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

def hoop_(w, c, a, b, R, tag, wide, th, look, lo=484, hi=1090, face=None):
    """a hoop round c, in the plane of a and b"""
    n = max(8, int(math.tau * R / 62)); x = np.cross(a, b)
    for i in range(n):
        t = i / n * math.tau; o = a * math.cos(t) + b * math.sin(t); p = c + o * R; w.part = tag
        if lo < np.linalg.norm(p) < hi:
            w.plate(p, o if face is None else face, x if face is None else o, (math.tau * R / n * 0.9, th, wide), look(i))


def beast_(w, y, x0, x1, V, C, tag="body", z=0, every=17, pane=46, th=13):
    """a body standing over the core, along X"""
    P = [at(x, y + 26 * math.cos(x * 0.006), z) for x in range(x0, x1 + 1, 20)]; tube_(w, W.resample(np.array(P), 18), V, tag, pane, th, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % every == 0 else C, Z)


def post_(w, x, z, y0, y1, r0, r1, C, foot, tag="leg"):
    n = int((y0 - y1) / 30); tube_(w, W.resample(np.array([at(x, y0 - 30 * k, z) for k in range(n)]), 18), [(0, r0), (0.4, r1), (1, r1 * 1.1)], tag, 32, 15, lambda t, a, i, q: foot if t > 0.88 else W.BLUE if i % 9 == 8 else C, Z)

def patch_(w, c, a, b, n, na, nb, ph, tag, look, th=24, lo=500, hi=1088):
    """a flat of plates: c its middle, a and b along it, n out of it"""
    for i in range(na):
        for j in range(nb):
            p = c + a * (i - (na - 1) / 2) * ph + b * (j - (nb - 1) / 2) * ph; w.part = tag
            if lo < np.linalg.norm(p) < hi:
                w.plate(p, n, b, (ph * 0.92, th, ph * 0.92), look(i, j))


def fur(k, m=13):
    return lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % m == 0 else k


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def ro_(w, tag, c, o, u, r, n, wide, th, C):
    """a flat ring of n plates that looks along o"""
    g = W.unit(np.cross(u, o)); h = np.cross(o, g); w.part = tag
    for i in range(n):
        a = i / n * math.tau; v = g * math.cos(a) + h * math.sin(a); w.plate(c + v * r, o, v, (math.tau * r / n * 0.9, th, wide), C(i) if callable(C) else C)


def sea_(w, y, C, tag, th=26, amp=30):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, y + amp * math.sin(i * 0.8 + j * 0.7), 110 * j); w.part = tag
            if 560 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y + X * 0.008 * amp * math.cos(i * 0.8 + j * 0.7)), X, (106, th, 106), W.BLUE if (2 * i + j) % 7 == 0 else C)

def ear_(w, c, s, u, f, x, y, L, wide, lean, C, tag="ear", n=5, inside=None):
    """two ears that stand up: x and y where on the head, L how long, lean how far out"""
    for m in (-1, 1):
        d = W.unit(u + s * m * lean); w.part = tag; rd(w, [c + s * m * x + u * y + d * L * k / (n - 1) for k in range(n)], wide, 26, L / n * 1.1, lambda k, *_: W.BLUE if k in (1, 2) else C, taper=lambda t: 1.15 - 0.75 * t, normal=f)



def crab(w):
    """it's got hold"""
    c = at(0, 700, 60)
    for r in range(6):                                                     # a shell like a fan
        t = r / 5; n = max(6, int(6 + 26 * math.sin(math.pi * (0.12 + 0.62 * t))))
        for i in range(n):
            a = i / n * math.tau + 0.1 * r; e = math.pi * (0.04 + 0.12 * r); o = at(math.sin(e) * math.cos(a), math.cos(e), math.sin(e) * math.sin(a)); p = c + at(o @ X * 390, o @ Y * 160, o @ Z * 240); nn = W.unit(at(o @ X / 390, o @ Y / 160, o @ Z / 240)); w.part = "shell"
            if np.linalg.norm(p) < 1118:
                w.plate(p, nn, W.unit(np.cross(nn, np.cross(Y + X * 0.01, nn))), (math.tau * 310 * math.sin(e) / n * 0.86 + 12, 28, 94), W.BLUE if r == 0 or (i + r) % 9 == 0 else CRAB)
    for q in range(9):                                                     # and a toothed edge at the front of it
        x = -280 + 70 * q; w.part = "tooth"; w.plate(c + at(x, -36, 262 - 0.0011 * x * x), Z, Y, (42, 28, 62), W.BLUE if q % 2 else CRAB)
    for m in (-1, 1):
        w.part = "stalk"; rd(w, [c + at(96 * m, 40 + 40 * k, 210 + 26 * k) for k in range(4)], 34, 30, 38, CRAB); lump(w, c + at(100 * m, 214, 300), X, Y, Z, (50, 50, 46), 22, 28, lambda i, d: SHORE if d[2] > 0.3 else W.BLUE, "eye", 28)
        L = curve([c + at(300 * m, -20, 120), at(620 * m, 690, 260), at(740 * m, 500, 380), at(650 * m, 300, 470)], 540, 1080, 18); tube_(w, L, [(0, 66), (0.5, 84), (1, 74)], "arm", 36, 28, lambda t, a, i, q: W.BLUE if i % 8 == 0 else CRAB, Z)
        h = at(600 * m, 200, 520); d = W.unit(at(-0.42 * m, -0.86, 0.12)); g = W.unit(np.cross(Z, d)); lump(w, h, g, d, Z, (104, 134, 70), 56, 38, lambda i, d: W.BLUE if i % 9 == 0 else CRAB, "claw", 30)
        for v in (-1, 1):                                                  # with both hands
            w.part = "claw"; rd(w, [h + d * (110 + 38 * k) + g * v * (62 - 9 * k - 2 * k * k) for k in range(5)], 48, 40, 37, lambda k, *_: W.BLUE if k > 3 else CRAB, taper=lambda t: 1.2 - 0.8 * t)
        for k in range(3):                                                 # and all of the others
            z = -10 - 190 * k; L = curve([c + at(330 * m, -30, z * 0.5), at((660 + 20 * k) * m, 720 - 40 * k, z), at((800 - 20 * k) * m, 460, z), at((690 - 10 * k) * m, 150, z)], 560, 1070, 18); tube_(w, L, [(0, 46), (0.5, 40), (1, 16)], "leg", 28, 28, lambda t, a, i, q: W.BLUE if i % 7 == 0 else CRAB, Z)


def bucket(w):
    """it's its bucket"""
    for r in range(9):
        t = r / 8; y = -700 + 860 * t; R = 440 + 170 * t; n = int(math.tau * R / 100)
        for i in range(n):
            a = i / n * math.tau; o = at(math.sin(a), 0, math.cos(a)); p = o * R + Y * y; w.part = "bucket"
            if o @ Z > 0.45 and r > 2 or not 484 < np.linalg.norm(p) < 1110:
                continue
            w.plate(p, W.unit(o - Y * 0.2), Y, (math.tau * R / n * 0.90, 24, 98), W.BLUE if r in (2, 8) or i % 6 == 0 else BUCKET)
    for i in range(46):
        a = i / 46 * math.tau; o = at(math.sin(a), 0, math.cos(a)); w.part = "rim"; w.plate(o * 640 + Y * 232, Y, o, (78, 44, 62), W.BLUE if i % 4 == 0 else BUCKET)
    H = [at(690 * math.cos(t), 200 - 880 * math.sin(t) * 0.92, 420 + 180 * math.sin(t)) for t in np.linspace(0, math.pi, 40)]; w.part = "handle"
    rd(w, [p for p in W.resample(np.array(H), 56) if np.linalg.norm(p) < 1100], 44, 34, 48, lambda k, *_: W.BLUE if k % 5 == 0 else BUCKET)


def shore(w):
    for q in range(3):                                                     # a castle or two, she's been busy
        x, z, h = ((-820, -330, 5), (830, -300, 6), (-560, -760, 7))[q]; b = at(x, -660, z)
        for r in range(h):
            R = 130 - 9 * r; n = 12
            for i in range(n):
                a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "castle"; w.plate(b + o * R + Y * 74 * r, o, Y, (math.tau * R / n * 0.88, 26, 68 if r < h - 1 or i % 2 else 120), W.BLUE if r == h - 1 else SHORE)
    floor_(w, -780, SHORE, "sand", 780, 12)
    w.part = "spade"; rd(w, [at(860, -640 + 74 * k, 330) for k in range(9)], 34, 34, 66, SHORE)
    for g in (-1, 0, 1):
        for k in range(3):
            w.part = "spade"; w.plate(at(860 + 52 * g, 80 + 60 * k, 330), Z, Y, (46, 28, 54), W.BLUE if k == 2 else SHORE)
    man_(w, at(-850, -640, 380), 300, W.unit(at(0.8, 0.3, 0.1)), SHORE, W.BLUE, "girl")


def build(w):
    crab(w)
    bucket(w)
    shore(w)
    B.first(w, "eye", "stalk", "claw", "tooth", "arm", "shell", "leg", "rim", "handle", "bucket", "spade", "castle", "girlface", "girl", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 320, 1470).tolist(), "target": at(0, 130, 0).tolist(), "fov": 82},
    "side": {"pos": at(960, 300, 1030).tolist(), "target": at(0, 100, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Gull", "Time"), ("Minnow", "Charge"), ("Krill", "Space"))]
HIVES = []
