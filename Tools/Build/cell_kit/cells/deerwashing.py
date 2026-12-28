"""A stag looking at you over the core with a whole line of somebody's washing on its antlers.

It went under it. It didn't come out by itself.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "deerwashing"
SEED = 1963
NAME = "It Went Under the Line and the Line Came With It"
DESCRIPTION = "There's a lady and she's pegged it all out, it's a good drying day. And there's a stag, and it's after her roses, so it's gone under the line. And it's come up a bit soon. And it's got the line. And it's got two shirts, and his pants, and all the socks, and a pillow case. And it's gone back to the others. And they've all looked at it. And nobody's said anything, but it's noticed they've got out of its way. So it's thought, well. And it's walked right across the front of the hill with a sleeve blowing out each side. And there's a bigger one, he's been the boss for six years. And he's had a look at the pants, and he's gone home. And she's rung up about it. She said she only wants the one shirt."
SUBJECT = "A red deer stag that went under a washing line and walks about with the laundry tangled on its antlers."
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Topfloorfront", "cytoplasm": ("Leaf", "even"), "sky": "Everyothersunday"}
ORIGIN = {
    "maker": "a living stag with the washing on",
    "today": "a lady with a peg in her mouth",
    "needs": "a garden on a good drying day",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GARDEN, WASHING, STAG = W.TEAMS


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

def stag(w):
    N = curve([at(0, 480, -330), at(0, 560, -160), at(0, 620, 40)], 520, 900, 18); tube_(w, N, [(0, 210), (0.6, 170), (1, 120)], "neck", 44, 22, fur(STAG, 11), X)
    c = at(0, 700, 160); f = W.unit(at(0.34, -0.36, 0.87)); s, u = hd(w, c, f, (106, 108, 116), 180, (31, 27, 31), lambda i, d: STAG)
    snout_(w, c, s, u, f, 74, 6, 6, 104, 27, 22, lambda g, i: W.BLUE if g == 5 else STAG, k=12); lump(w, c + f * 272 - u * 34, s, u, f, (54, 44, 32), 18, 28, lambda i, d: GARDEN, "nose", 29)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * 34 + f * 58, W.unit(s * m * 0.8 + f), u, 44, GARDEN)
        w.part = "ear"; rd(w, [c + s * m * (104 + 30 * k) + u * (52 + 9 * k) for k in range(5)], 60, 34, 30, lambda k, *_: W.BLUE if k in (1, 2) else STAG, normal=f, taper=lambda t: 1.1 - 0.7 * t)
        M = curve([c + s * m * 46 + u * 104, at(230 * m, 850, 130), at(460 * m, 800, 150), at(690 * m, 700, 170), at(800 * m, 640, 180)], 640, 1070, 18); tube_(w, M, [(0, 42), (0.6, 36), (1, 24)], "antler", 27, 30, lambda t, a, i, q: W.BLUE if i % 6 == 0 else STAG, Z)
        for x, y, n in ((250, 880, 5), (450, 835, 6), (640, 755, 6), (770, 680, 5)):      # every point's got something on
            w.part = "tine"; rd(w, [p for p in (at((x + 5 * k) * m, y + 29 * k, 150 + 4 * k) for k in range(1, n + 1)) if np.linalg.norm(p) < 1080], 40, 42, 28, lambda k, *_, n=n: W.BLUE if k == n - 1 else STAG, taper=lambda t: 1.15 - 0.6 * t)
        L = curve([at(300 * m, 480, -120), at(510 * m, 280, -40), at(560 * m, -60, 60), at(540 * m, -420, 90), at(530 * m, -760, 110)], 520, 1000, 18); tube_(w, L, [(0, 120), (0.3, 80), (0.6, 44), (0.92, 44), (1, 62)], "leg", 32, 22, lambda t, a, i, q: GARDEN if t > 0.93 else W.BLUE if i % 9 == 0 else STAG, Z)


def shirt(w, c, k, m):
    for i in range(-2, 3):
        for j in range(6):
            w.part = "shirt"; p = c + X * 48 * k * i - Y * 50 * k * j + Z * 10 * math.sin(i + j)
            w.plate(p, W.unit(Z + X * 0.12 * i), Y, (45 * k, 36, 47 * k), W.BLUE if i == 0 and j % 2 == 0 else WASHING)
    for q in (-1, 1):                                                      # with a sleeve blowing out each side
        w.part = "shirt"; rd(w, [p for p in (c + X * q * (124 + 40 * j) * k - Y * (18 + 34 * j - 5 * j * j) * k for j in range(6)) if 500 < np.linalg.norm(p) < 1085], 74 * k, 34, 40 * k, lambda j, *_: W.BLUE if j == 5 else WASHING, normal=Z)


def washing(w):
    shirt(w, at(700, 560, 240), 0.9, 1)
    c = at(-690, 540, 240)                                                 # his pants
    for j in range(5):
        for i in range(-3, 4):
            if j < 3 or abs(i) > 0 and j < 5 and abs(i) > (0 if j == 3 else 1):
                w.part = "pants"; p = c + X * 44 * i - Y * 46 * j; w.plate(p, Z, Y, (41, 38, 43), W.BLUE if j == 0 or (i + j) % 4 == 0 else WASHING)
    for m, x, y, n in ((1, 300, 800, 0), (-1, 300, 800, 1), (-1, 480, 770, 2), (1, 500, 760, 3)):      # and all the socks
        w.part = "sock"; rd(w, [at(x * m, y - 28 * k, 250) for k in range(5)] , 58, 38, 28, lambda k, *_: W.BLUE if k in (0, 2) else WASHING, normal=Z); rd(w, [at((x - 14 + 29 * k) * m, y - 150, 252) for k in range(4)], 54, 38, 29, lambda k, *_: W.BLUE if k == 3 else WASHING, normal=Z)
    L = [at(x, 890 - 0.0004 * x * x + 24 * math.cos(x / 90), 230) for x in range(-600, 601, 36)]; w.part = "line"; rd(w, [p for p in L if np.linalg.norm(p) < 1080], 24, 28, 35, W.BLUE)


def garden(w):
    floor_(w, -800, GARDEN, "lawn", 1000, 16)
    for x in (-800, 800):                                                  # the pole it was on
        w.part = "pole"; rd(w, [p for p in (at(x, -760 + 56 * k, -330) for k in range(18)) if np.linalg.norm(p) < 1080], 46, 48, 55, lambda k, *_: W.BLUE if k % 5 == 0 else GARDEN)
    h, s = man_(w, at(-650, -770, 430), 420, W.unit(at(0.6, 0, 0.8)), WASHING, STAG, "lady")
    for g in range(3):                                                     # and the basket
        ro_(w, "basket", at(620, -740 + 56 * g, 460), Y, X, 100 + 12 * g, 16, 38, 50, lambda i, g=g: W.BLUE if (i + g) % 2 else WASHING)
    for i in range(14):                                                    # and the roses
        a = math.radians(20 + 26 * i); b = X * 860 * math.cos(a) - Z * 700 * abs(math.sin(a)) - Y * 740; w.part = "rose"; rd(w, [p for p in (b + Y * 40 * k for k in range(5)) if np.linalg.norm(p) < 1080], 30, 32, 39, GARDEN); lump(w, b + Y * 220, X, Y, Z, (48, 40, 48), 18, 30, lambda j, d: W.BLUE if j % 4 == 0 else WASHING, "bloom", 27) if np.linalg.norm(b + Y * 220) < 1030 else None


def build(w):
    stag(w)
    washing(w)
    garden(w)
    big_(w, at(0, 690, 170), 1.18, "head", "muzzle", "nose", "eye", "ear")
    B.first(w, "nose", "eye", "muzzle", "head", "ear", "sock", "tine", "antler", "shirt", "pants", "line", "neck", "leg", "ladyface", "lady", "basket", "bloom", "rose", "pole", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 780, 1340).tolist(), "target": at(0, 680, 180).tolist(), "fov": 68},
    "pants": {"pos": at(-820, 640, 1120).tolist(), "target": at(-420, 560, 150).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Swallow", "Space"))]
HIVES = []
