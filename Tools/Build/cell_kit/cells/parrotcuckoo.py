"""A parrot leaning out of the doors of a cuckoo clock, and the core's the face of the clock.

It says ten past. It isn't ten past. It likes saying it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parrotcuckoo"
SEED = 2147
NAME = "It Is Whatever Time It Says It Is and It Says Ten Past"
DESCRIPTION = "A parrot at the top of a cuckoo clock, hanging out of the little doors, and the core's the face. The cuckoo had been stuck since the war. And the parrot was in the same room, and it had listened to that clock for thirty years, not saying anything. And one night it's undone its cage. And in the morning the doors have opened, and it's a very big bird for them doors. And it's said, ten past. It wasn't. And it's shut them behind it. And there's a cuckoo on the mantelpiece, with its feet up. And they've got used to it. They've missed the bus. He was late for his own retirement. And it does a chime. It does the phone, and it does her mother. And at midnight it's come out twelve times, and it's said, are you still up."
SUBJECT = "a parrot living in a cuckoo clock and calling the wrong time"
PARTS = {"nucleus": "Tumblers", "membrane": "Foam", "cytoplasm": ("Barb", "even"), "sky": "Movement"}
ORIGIN = {
    "maker": "a living parrot that's undone its cage",
    "today": "a cuckoo with its feet up",
    "needs": "a front room with a clock from the forest",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CASE, FOREST, PARROT = W.TEAMS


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



def parrot(w):
    """it's a very big bird for them doors"""
    P = curve([at(0, 640, -160), at(20, 720, 40), at(60, 720, 220), at(130, 640, 370)], 600, 960, 17); tube_(w, P, [(0, 110), (0.5, 146), (1, 104)], "body", 44, 27, lambda t, a, i, q: W.BLUE if (i + q) % 7 == 0 else PARROT, Y)
    c = at(190, 590, 480); f = W.unit(at(0.80, -0.24, 0.55)); s, u = hd(w, c, f, (108, 110, 114), 140, (31, 27, 31), lambda i, d: PARROT)
    for k in range(7):                                                     # a beak like a tin opener
        t = k / 6; p = c + f * (104 + 78 * math.sin(t * 2.2)) + u * (34 - 118 * t); w.part = "beak"; w.plate(p, W.unit(f * math.cos(t * 1.6) + u * (0.5 - t)), W.unit(u * -1 + f * (0.7 - 1.3 * t)), (62 - 40 * t, 48 - 14 * t, 30), CASE)
    for m in (-1, 1):
        for i in range(8):
            a = i / 8 * math.tau; o = f * math.cos(a) + u * math.sin(a); w.part = "cheek"; w.plate(c + s * m * 104 + u * 6 + f * 22 + o * 46, s * m, o, (32, 26, 26), W.BLUE)
        eye_(w, c + s * m * 108 + u * 6 + f * 22, s * m, u, 32, CASE)
        W0 = at(90 * m + 30, 740, 80)                                      # one wing each side of it
        for q in range(7):
            d = W.unit(at(m * (1.0 - 0.10 * q), 0.16 - 0.20 * q, 0.10)); L = 6 - (q > 3) - (q > 5)
            for j in range(L):
                p = W0 + at(20 * m, -32 * q, 12 * q) + d * (70 + 66 * j); w.part = "wing"
                if np.linalg.norm(p) < 1112 and np.linalg.norm(p) > 500:
                    w.plate(p, W.unit(Z - Y * 0.3), d, (44, 27, 62), W.BLUE if j == L - 1 or j == 2 else PARROT)
    for k in range(5):
        w.part = "crest"; w.plate(c + u * (112 + 10 * (k % 2)) + f * (50 - 32 * k), s, u, (28, 26, 54), W.BLUE if k % 2 else PARROT)


def clock(w):
    """it says ten past"""
    for r in range(4):                                                     # the face of it
        R = 440 + 50 * r; n = int(math.tau * R / 72)
        for i in range(n):
            a = i / n * math.tau; o = at(math.sin(a), math.cos(a), 0); w.part = "dial"; w.plate(o * R + Z * (110 - 22 * r), W.unit(Z + o * 0.25), o, (math.tau * R / n * 0.88, 26, 46), W.BLUE if r in (0, 3) else CASE)
    for q in range(12):
        a = q / 12 * math.tau; o = at(math.sin(a), math.cos(a), 0); w.part = "hour"; w.plate(o * 512 + Z * 142, Z, o, (34 if q % 3 else 54, 30, 84), FOREST if q % 3 else W.BLUE)
    for i in range(-6, 7):                                                 # a little house
        for j in range(-6, 7):
            p = at(100 * i, 96 * j - 30, -170); w.part = "case"
            if 484 < np.linalg.norm(p) < 1090 and abs(i) < 7 and math.hypot(p @ X, p @ Y) > 600 and not (abs(i) < 2 and j > 5) and p @ Y < 880 - 0.72 * abs(p @ X):
                w.plate(p, Z, Y, (90, 28, 86), W.BLUE if (i * 2 + j) % 9 == 0 else CASE)
    for m in (-1, 1):
        for k in range(11):                                                # and a roof all over leaves
            for g in range(4):
                p = at(m * (40 + 74 * k), 930 - 54 * k, -210 + 90 * g); w.part = "roof"
                if np.linalg.norm(p) < 1112 and not (k < 3 and g > 1):
                    w.plate(p, W.unit(Y + X * m * 0.73), W.unit(X * m - Y * 0.73), (82, 26, 84), W.BLUE if g == 3 else FOREST)
            if k > 2:
                for v in (-1, 1):
                    p = at(m * (40 + 74 * k), 930 - 54 * k + 50 * v, 160); w.part = "leaf"
                    if np.linalg.norm(p) < 1112:
                        w.plate(p, Z, W.unit(X * m * 0.7 + Y * v), (50, 26, 84), FOREST)
        for j in range(3):                                                 # the little doors
            w.part = "doors"; w.plate(at(m * 250, 610 + 92 * j, 90 - 10 * j), W.unit(X * m + Z * 0.35), Y, (110, 28, 86), W.BLUE if j == 1 else FOREST)
        x = 330 * m; n = 6 if m > 0 else 8                                  # two weights like fir cones
        w.part = "chain"; rd(w, [at(x, -600 - 44 * k, 60) for k in range(n - 2)], 20, 26, 40, W.BLUE); b = at(x, -650 - 44 * (n - 3) - 60, 60); lump(w, b, X, Y, Z, (62, 118, 62), 44, 34, lambda i, d: W.BLUE if i % 5 == 0 else FOREST, "weight", 28)
    w.part = "bob"; rd(w, [at(-0.32 * 48 * k, -600 - 48 * k, 0) for k in range(6)], 24, 26, 46, W.BLUE); lump(w, at(-110, -920, 0), X, Y, Z, (92, 92, 34), 30, 38, lambda i, d: FOREST, "bob", 28)


def forest(w):
    for r in range(5):                                                     # leaves cut out all down the sides
        for m in (-1, 1):
            b = at(780 * m, 330 - 200 * r, -60)
            for q in range(5):
                a = math.radians(-70 + 35 * q); d = X * m * math.cos(a) + Y * math.sin(a)
                for j in range(3):
                    p = b + d * (40 + 56 * j); w.part = "leaf"
                    if 484 < np.linalg.norm(p) < 1112:
                        w.plate(p, W.unit(Z + d * 0.2), d, (60 - 12 * j, 30, 54), W.BLUE if q == 2 else FOREST)
    b = at(-600, -640, 480); lump(w, b, X, Y, Z, (92, 62, 60), 36, 34, lambda i, d: CASE, "cuckoo", 28); lump(w, b + at(-98, 54, 0), X, Y, Z, (46, 44, 44), 16, 28, lambda i, d: CASE, "cuckoo", 28); w.part = "cuckoo"; rd(w, [b + at(-154 - 24 * k, 58 + 4 * k, 0) for k in range(3)], 22, 24, 23, W.BLUE); rd(w, [b + at(96 + 34 * k, 40 + 16 * k, 20) for k in range(3)], 24, 24, 32, W.BLUE)
    for i in range(-7, 8):                                                 # on the mantelpiece
        for g in range(3):
            p = at(112 * i, -760, 360 + 104 * g); w.part = "mantel"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, X, (102, 22, 96), W.BLUE if g == 2 else CASE)


def build(w):
    parrot(w)
    big_(w, at(190, 590, 480), 1.18, "head", "eye", "beak", "cheek", "crest")
    clock(w)
    forest(w)
    B.first(w, "eye", "cheek", "beak", "crest", "head", "wing", "body", "hour", "dial", "doors", "leaf", "roof", "weight", "chain", "bob", "case", "cuckoo", "mantel")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-200, 220, 1460).tolist(), "target": at(30, 110, 0).tolist(), "fov": 84},
    "up": {"pos": at(620, -420, 1180).tolist(), "target": at(0, 140, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
