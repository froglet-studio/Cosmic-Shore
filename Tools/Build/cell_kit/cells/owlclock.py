"""A grandfather clock with an owl on the pendulum, and the core's the face.

It goes to and fro and its head stays where it is.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "owlclock"
SEED = 2113
NAME = "It Is Ten to Three and It Is Also an Owl"
DESCRIPTION = "A grandfather clock in a hall, with the core for its face, and an owl sat on the pendulum. The door's been open since the man came. He never came back. And it got in there for the dark. It thought it was a branch, and then it went off to the left. And it held on. And it's come back, and it's gone off to the right, and it's quite got to like it. It keeps its head dead still, and the rest of it goes. And the clock's been slow ever since, it's the weight. They've all been late for everything. And it does the hours itself. It does them as near as it can. It did eleven at four o'clock, and nobody liked to say, because it had gone to the trouble."
SUBJECT = "A tawny owl sitting on the pendulum inside a grandfather clock"
PARTS = {"nucleus": "Tumblers", "membrane": "Roots", "cytoplasm": ("Feather", "even"), "sky": "Nave"}
ORIGIN = {
    "maker": "a living tawny owl who does the hours",
    "today": "a man who came about the clock and never came back",
    "needs": "a hall with a clock that's been slow since",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CLOCK, HALL, OWL = W.TEAMS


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



def clock(w):
    """it's ten to three, about"""
    for r, (R, n, wide, C) in enumerate(((520, 48, 60, W.BLUE), (600, 56, 74, CLOCK))):
        ro_(w, "rim", at(0, 0, 90 + 40 * r), Z, Y, R, n, wide, 40, lambda i, C=C: C)
    for q in range(12):                                                    # the hours
        a = q / 12 * math.tau; o = at(math.sin(a), math.cos(a), 0); w.part = "hour"; rd(w, [o * (430 + 34 * k) + Z * 250 for k in range(3 if q % 3 else 4)], 44 if q % 3 else 74, 34, 32, HALL, normal=Z)
    for ang, L, wd in ((math.radians(-60), 5, 44), (math.radians(85), 4, 62)):
        o = at(-math.sin(ang), math.cos(ang), 0); w.part = "hand"; rd(w, [o * (20 + 68 * k) + Z * 520 for k in range(L)], wd, 30, 66, HALL, normal=Z)
    for m in (-1, 1):                                                      # the hood, and its two curly bits
        w.part = "hood"
        for y in range(-6, 7):
            for z in range(4):
                p = at(690 * m, 100 * y, -260 + 106 * z)
                if np.linalg.norm(p) < 1112:
                    w.plate(p, X, Y, (98, 18, 94), W.BLUE if (y + 2 * z) % 6 == 0 else CLOCK)
        P = [at(m * (690 - 62 * k), 660 + 190 * math.sin(k / 9 * 2.4), 60) for k in range(9)]
        tube_(w, curve(P, 600, 1080, 18), [(0, 70), (1, 40)], "scroll", 44, 24, lambda t, a, i, q: W.BLUE if i % 5 == 0 else CLOCK, Z); lump(w, at(118 * m, 880, 60), X, Y, Z, (74, 74, 50), 30, 34, lambda i, d: HALL, "scroll", 28)
    lump(w, at(0, 990, 60), X, Y, Z, (50, 84, 50), 26, 34, lambda i, d: W.BLUE, "knob", 28)
    for i in range(-6, 7):
        w.part = "hood"; w.plate(at(106 * i, 640, 160), Z, X, (62, 30, 98), CLOCK); w.plate(at(106 * i, -640, 160), Z, X, (48, 30, 98), CLOCK) if abs(i) > 3 else None
    for j in range(6):                                                     # and the long part, with the door left open
        y = -560 - 100 * j
        for z in range(4):
            for m in (-1, 1):
                p = at(380 * m, y, -240 + 116 * z); w.part = "trunk"
                if 500 < np.linalg.norm(p) < 1115:
                    w.plate(p, X, Y, (106, 18, 92), W.BLUE if (j + z) % 5 == 0 else CLOCK)
        for i in range(-3, 4):
            p = at(108 * i, y, -300); w.part = "trunk"
            if 500 < np.linalg.norm(p) < 1115:
                w.plate(p, Z, Y, (98, 20, 92), HALL)
        for i in range(3):
            p = at(420 + 66 * i, y, 200 + 74 * i); w.part = "door"
            if np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(at(0.74, 0, -0.67)), Y, (90, 16, 92), W.BLUE if i == 1 else CLOCK)


def owl(w):
    """the rest of it goes"""
    c = at(-40, -800, 60); lump(w, c, X, Y, Z, (178, 210, 170), 170, 36, lambda i, d: W.BLUE if d[2] > 0.45 and i % 3 == 0 else OWL, "body", 64)
    h = at(0, -600, 190); f = W.unit(at(0.02, 0.05, 1)); s, u = hd(w, h, f, (184, 146, 128), 170, (36, 30, 36), lambda i, d: OWL)
    for m in (-1, 1):
        e = h + s * m * 86 + u * 14 + f * 122
        for r, (R, n) in enumerate(((34, 6), (68, 12))):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "disc"; w.plate(e + o * R - f * 8 * r, W.unit(f + s * m * 0.25), o, (math.tau * R / n * 0.84, 26, 30), W.BLUE if r else HALL)
        for k in range(3):
            w.part = "tuft"; rd(w, [h + s * m * (120 + 12 * j) + u * (110 + 30 * j) + f * (30 - 20 * k) for j in range(3)], 34, 26, 31, OWL)
        for r in range(4):
            for k in range(3):
                w.part = "wing"; w.plate(c + X * m * (186 - 10 * r) + Y * (110 - 78 * r) + Z * (70 - 74 * k), W.unit(X * m + Z * 0.25), Y, (64, 48, 72), W.BLUE if (r + k) % 2 else OWL)
        for g in (-1, 0, 1):
            w.part = "claw"; w.plate(c + at(74 * m + 24 * g, -214, 100), Z, Y, (19, 28, 50), HALL)
    w.part = "bill"; rd(w, [h + f * (138 + 10 * k) - u * (14 + 26 * k) for k in range(3)], 36, 34, 27, HALL)
    w.part = "bob"; rd(w, [c + at(-150 + 60 * k, -236, 30) for k in range(6)], 54, 40, 56, CLOCK)
    for y in range(3):
        w.part = "bob"; w.plate(at(-10, -470 - 34 * y, -90), Z, Y, (26, 26, 32), CLOCK)


def hall(w):
    for i in range(24):                                                    # a stair going round behind it, with a banister
        a = math.radians(196 + 6.6 * i); y = -620 + 46 * i; r = 930 if abs(y) < 480 else math.sqrt(max(0, 1060 ** 2 - y * y)); o = at(math.cos(a), 0, math.sin(a)); w.part = "stair"
        if r > 200:
            w.plate(o * r + Y * y, Y, o, (108, 30, 150), W.BLUE if i % 4 == 0 else HALL); w.part = "banister"; rd(w, [o * (r - 90) + Y * (y + 34 + 42 * k) for k in range(4)], 22, 24, 38, HALL)
    man_(w, at(-740, -650, 330), 380, W.unit(at(0.9, 0.1, 0.35)), HALL, W.BLUE, "him")


def build(w):
    owl(w)
    clock(w)
    hall(w)
    big_(w, at(0, -640, 150), 1.12, "head", "disc", "bill", "tuft")
    B.first(w, "disc", "bill", "tuft", "head", "claw", "wing", "body", "hand", "hour", "bob", "knob", "scroll", "rim", "hood", "door", "trunk", "himface", "him", "banister", "stair")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, -420, 1420).tolist(), "target": at(0, -240, 0).tolist(), "fov": 84},
    "owl": {"pos": at(420, -760, 1060).tolist(), "target": at(0, -560, 60).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Flittermouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
