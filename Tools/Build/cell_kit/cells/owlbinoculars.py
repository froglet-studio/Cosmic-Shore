"""An owl on a branch over the core with a pair of binoculars, looking at you.

It's got a notebook. It's seen eleven today and two of them were the same one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "owlbinoculars"
SEED = 2171
NAME = "It Has Got You Down as a Common One"
DESCRIPTION = "An owl up on a branch over the core with a pair of binoculars, and it's looking right down them at you. There's a man in a hedge. He's been in that hedge since four. He's got a green hat on and a flask, and he's not moved, he's very good. And he's got the owl. He's got it lovely, right in the middle, and he's holding his breath, and it's got its back to him. And it's turned round. It's put its binoculars up. And they've stopped there like that, the pair of them. And it's got its book out. It's licked the pencil. It's put, one male, brown, sat down. It's put, winter coat. He's fell out of the hedge. It ticks him off every Sunday. It's got a friend coming over from Norfolk that's never seen one. It's told him not to get his hopes up."
SUBJECT = "an owl on a branch looking through binoculars at a birdwatcher in a hedge"
PARTS = {"nucleus": "Iris", "membrane": "Cilia", "cytoplasm": ("Feather", "even"), "sky": "Woodland"}
ORIGIN = {
    "maker": "a living owl that keeps a book",
    "today": "a man that's been in a hedge since four",
    "needs": "a wood with a hedge round it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WOOD, GLASSES, OWL = W.TEAMS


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



def owl(w):
    """it's licked the pencil"""
    for r in range(9):                                                     # its front, in rows, right down behind the core and round it
        y = 470 - 108 * r; hw = 330 * math.sqrt(max(0.05, 1 - ((y - 20) / 640) ** 2)) + 210; n = 11
        for i in range(n):
            t = -1 + 2 * i / (n - 1); p = at(hw * t, y, -500 + 250 * abs(t) ** 1.5); w.part = "breast"
            if 490 < np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Z + X * t * 0.6), Y, (hw * 2 / (n - 1) * 0.90, 24, 98), W.BLUE if (i + r) % 3 == 0 else OWL)
    for m in (-1, 1):                                                      # wings, held in
        for q in range(4):
            K = curve([at((330 + 40 * q) * m, 520 - 20 * q, -40 + 40 * q), at((560 + 40 * q) * m, 260 - 20 * q, 60 + 40 * q), at((610 + 20 * q) * m, -80 - 20 * q, 80 + 36 * q), at((500 - 30 * q) * m, -430 + 10 * q, 60 + 40 * q)], 510, 1080, 62)
            for k, p in enumerate(K[:-1]):
                d = W.unit(K[k + 1] - p); w.part = "wing"; w.plate(p, W.unit(X * m * 0.8 + Z * 0.6), d, (74, 27, 60), W.BLUE if k % 3 == 2 or q == 3 and k % 2 else OWL)
        for g in range(3):                                                 # hold of the branch
            w.part = "toe"; rd(w, [at((250 + 50 * (g - 1)) * m, -506 - 16 * k, 150 + 34 * k - 4 * k * k) for k in range(5)], 34, 42, 34, lambda k, *_: W.BLUE if k == 4 else GLASSES)
    c = at(0, 650, 170); f = W.unit(at(0.0, -0.40, 0.92)); s, u = hd(w, c, f, (196, 170, 156), 260, (38, 28, 38), lambda i, d: OWL)
    for m in (-1, 1):
        for r in range(2):                                                 # a face like a plate
            R = 92 + 34 * r; n = 16 + 6 * r
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "disc"; w.plate(c + s * m * 84 + f * (134 - 26 * r) + o * R, W.unit(f + o * 0.35), o, (math.tau * R / n * 0.86, 27, 32), W.BLUE if r == 0 else OWL)
        for k in range(8):                                                 # and a pair as well
            R = 62 + 4.5 * k; n = 14
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "barrel"; w.plate(c + s * m * 84 + f * (176 + 27 * k) + o * R, o, f, (math.tau * R / n * 0.88, 38, 26), W.BLUE if k in (0, 7) else GLASSES)
        b = c + s * m * 84 + f * 372
        for i in range(12):
            a = i * W.GOLDEN; r0 = 60 * math.sqrt((i + 0.5) / 12); w.part = "lens"; w.plate(b + (s * math.cos(a) + u * math.sin(a)) * r0, f, u, (30, 28, 30), WOOD if r0 < 34 else W.BLUE)
        for k in range(4):                                                 # ears that aren't ears
            w.part = "tuft"; w.plate(c + s * m * (120 + 18 * k) + u * (150 + 34 * k), W.unit(f + s * m * 0.3), W.unit(u + s * m * 0.5), (56 - 12 * k, 30, 36), W.BLUE if k == 3 else OWL)
    for k in range(-1, 2):
        w.part = "barrel"; w.plate(c + s * 27 * k + f * 262 + u * 26, u, s, (56, 30, 26), W.BLUE if k == 0 else GLASSES)
    w.part = "beak"; rd(w, [c + f * (170 + 14 * k) - u * (82 + 26 * k) for k in range(3)], 44, 36, 27, WOOD, taper=lambda t: 1.2 - 0.8 * t)


def wood(w):
    V = curve([at(-1000, -560, 120), at(-560, -580, 170), at(0, -590, 190), at(560, -560, 170), at(960, -440, 90)], 560, 1090, 22); tube_(w, V, [(0, 56), (0.5, 68), (1, 94)], "branch", 40, 24, lambda t, a, i, q: W.BLUE if i % 8 == 0 else WOOD, Y)
    T = [at(960 - 6 * k, -700 + 72 * k, 40) for k in range(20)]; T = [p for p in T if np.linalg.norm(p) < 1060]; tube_(w, W.resample(np.array(T), 24), [(0, 120), (1, 96)], "trunk", 50, 14, lambda t, a, i, q: W.BLUE if (i + 2 * q) % 9 == 0 else WOOD, Z)
    for q in range(34):                                                    # leaves
        t = (q * 0.618) % 1; p = V[int(t * (len(V) - 1))] + at(30 * math.sin(4 * q), -100 - 50 * ((q * 0.7549) % 1), 80 * math.sin(3 * q)); w.part = "leaf"
        if np.linalg.norm(p) < 1105:
            w.plate(p, W.unit(at(math.sin(q), 0.7, 0.7)), W.unit(at(math.cos(2 * q), -0.6, 0)), (42, 26, 78), W.BLUE if q % 4 == 0 else WOOD)
    b = at(-690, -390, 420)                                                # the book
    for m in (-1, 1):
        for i in range(3):
            for j in range(4):
                w.part = "book"; w.plate(b + X * m * (28 + 50 * i) + Y * (50 * j) + Z * 12 * (2 - i), W.unit(Z - X * m * 0.3), Y, (46, 74, 46), W.BLUE if j == 1 else GLASSES)
    w.part = "pencil"; rd(w, [b + at(-60 + 30 * k, 210 + 20 * k, 70) for k in range(6)], 44, 46, 34, lambda k, *_: WOOD if k == 0 else GLASSES)
    man_(w, at(560, -900, 520), 310, W.unit(at(-0.3, 0.9, -0.3)), GLASSES, W.BLUE, "him")
    for i in range(56):                                                    # and the hedge
        a = math.radians(10 + 160 * ((i * 0.618) % 1)); R = 560 + 240 * ((i * 0.7549) % 1); p = at(R * math.cos(a), -800 - 40 * ((i * 0.5698) % 1), R * math.sin(a)); w.part = "hedge"
        if np.linalg.norm(p) < 1105:
            w.plate(p, W.unit(at(math.sin(3 * i), 1.4, math.cos(5 * i))), W.unit(at(math.cos(3 * i), 0, 1)), (64, 34, 74), W.BLUE if i % 6 == 0 else WOOD)


def build(w):
    owl(w)
    big_(w, at(0, 650, 170), 1.12, "head", "disc", "barrel", "lens", "tuft", "beak")
    wood(w)
    B.first(w, "lens", "barrel", "beak", "disc", "tuft", "head", "toe", "branch", "book", "pencil", "wing", "breast", "himface", "him", "leaf", "trunk", "hedge")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 200, 1480).tolist(), "target": at(0, 80, 0).tolist(), "fov": 84},
    "side": {"pos": at(-960, 320, 1000).tolist(), "target": at(0, 60, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Beetle", "Charge"), ("Squirrel", "Space"))]
HIVES = []
