"""A crow with a nest made out of coat hangers, and the core's the egg, and it's got another one in its bill.

His shirts are on the floor.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crowhangers"
SEED = 2099
NAME = "All His Shirts Are on the Floor and It Wants the Wood One"
DESCRIPTION = "A crow on the edge of a nest that's made of coat hangers, and the core's the egg. There's not a tree with a decent twig on it for a mile and a half. It's all flats. But there's a balcony on the fourth floor, with a rail on it, and that's where he dries his shirts. And she's worked it out. You lift it, and the shirt drops off, and you go. And it bends a bit, and it stays where you've bent it. It's better than twigs. And there's seventy-one. And he's stood there in his vest. He's got a wedding. And she's come back for the last one. It's a good one, it's wood, it's off a suit."
SUBJECT = "A crow's nest built out of wire coat hangers"
PARTS = {"nucleus": "Paidinfull", "membrane": "Startagainfromthebottom", "cytoplasm": ("Feather", "even"), "sky": "Coal"}
ORIGIN = {
    "maker": "a living crow who builds in wire",
    "today": "a man in his vest, and seventy-one hangers",
    "needs": "a balcony, four floors up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WIRE, TREE, CROW = W.TEAMS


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



def hanger(w, c, n, up, k, C, tag, lit=0):
    """one coat hanger, off the rail"""
    s = W.unit(np.cross(up, n)); up = np.cross(n, s); w.part = tag
    for j in range(5):
        w.plate(c + s * (j - 2) * 58 * k - up * 46 * k, n, s, (20, 24, 52 * k), W.BLUE if lit == 1 else C)
    for m in (-1, 1):
        for j in range(3):
            w.plate(c + s * m * (118 - 47 * j) * k + up * (-22 + 28 * j) * k, n, W.unit(s * -m * 1.0 + up * 0.6), (20, 24, 48 * k), C)
    for j in range(5):
        a = math.radians(-90 + 62 * j); w.plate(c + up * (92 + 26) * k + (s * math.cos(a) + up * math.sin(a)) * 26 * k, n, s * -math.sin(a) + up * math.cos(a), (18, 24, 25 * k), W.BLUE)


def nest(w):
    q = 0
    for r in range(5):                                                     # seventy-one
        e = math.radians(6 - 17 * r); n = (19, 18, 15, 11, 8)[r]
        for i in range(n):
            a = (i + 0.5 * (r % 2)) / n * math.tau; R = 560 + 60 * ((i * 0.7549 + r * 0.31) % 1); o = W.unit(at(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))); t_ = at(-math.sin(a), 0, math.cos(a)); v = np.cross(t_, o); g = 0.7 * math.sin(5 * i + 2 * r); hanger(w, o * R, W.unit(o + t_ * 0.15), W.unit(v * math.cos(g) + t_ * math.sin(g)) * (1 if v @ Y > 0 else -1), 1.0, WIRE, "nest", q % 3 == 0); q += 1


def crow(w):
    B_ = curve([at(520, 300, -330), at(400, 480, -300), at(220, 620, -220), at(80, 760, -120)], 540, 980, 18); tube_(w, B_, [(0, 100), (0.35, 178), (0.75, 170), (1, 110)], "body", 46, 15, lambda t, a, i, q: W.BLUE if (i * 2 + q * 3) % 13 == 0 else CROW, Z)
    c = at(10, 850, 0); f = W.unit(at(-0.72, -0.30, 0.62)); s, u = hd(w, c, f, (108, 104, 118), 130, (33, 28, 33), lambda i, d: CROW)
    w.part = "bill"; rd(w, [p for p in [c + f * (120 + 30 * k) - u * (4 + 3 * k * k) for k in range(6)] if np.linalg.norm(p) < 1125], 62, 60, 31, lambda k, *_: W.BLUE if k % 2 else CROW, taper=lambda t: 1.15 - 0.75 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 88 + u * 26 + f * 48, W.unit(s * m + f * 0.5), u, 44, WIRE)
        for r in range(6):
            for k in range(4):
                p = at(150 + 84 * r - 20 * k, 730 - 74 * r - 44 * k, (0 if m > 0 else -440) - 16 * r); w.part = "wing"
                if 520 < np.linalg.norm(p) < 1115:
                    w.plate(p, W.unit(at(0.1, 0.2, m)), W.unit(at(0.76, -0.65, 0)), (44, 26, 80), W.BLUE if (r + k) % 4 == 0 else CROW)
        L = curve([at(240 + 70 * m, 520, -200), at(200 + 90 * m, 430, -160), at(170 + 100 * m, 380, -140)], 480, 960, 14); tube_(w, L, [(0, 60), (1, 32)], "shank", 26, 22, lambda t, a, i, q: CROW, Z)
    for g in range(-2, 3):
        w.part = "tail"; rd(w, [p for p in [at(590 + 44 * k, 250 - 44 * k, -360 + 34 * g) for k in range(7)] if np.linalg.norm(p) > 560], 34, 26, 58, lambda k, *_, g=g: W.BLUE if g % 2 else CROW, normal=Z)
    hanger(w, c + f * 268 - u * 190, W.unit(f * 0.3 + Z), W.unit(u + s * 0.12), 1.75, TREE, "good")                       # it's wood, it's off a suit


def tree(w):
    for q, a0 in enumerate((40, 140, 265)):                                # not a decent twig on it
        a = math.radians(a0); o = at(math.cos(a), 0, math.sin(a)); P = curve([at(0, -1040, 0), o * 260 - Y * 860, o * 520 - Y * 640, o * 730 - Y * 330, o * 830 + Y * 40, o * 800 + Y * 420, o * 640 + Y * 700], 560, 1090, 24); tube_(w, P, [(0, 92), (0.4, 54), (1, 14)], "bough", 38, 15, lambda t, g, i, k: W.BLUE if i % 7 == 3 else TREE, Z if q else X)
        for k in range(4):
            b = P[len(P) * (k + 2) // 7]; d = W.unit(o * 0.5 + at(-math.sin(a), 0, math.cos(a)) * (1 if k % 2 else -1) + Y * 0.6); w.part = "twig"; rd(w, [p for p in [b + d * (60 + 44 * j) for j in range(4)] if 600 < np.linalg.norm(p) < 1110], 24, 26, 43, TREE)


def flat(w):
    man_(w, at(850, -430, 280), 420, W.unit(at(-0.75, 0.3, 0.6)), W.BLUE, TREE, "him")
    for i in range(12):
        a = math.radians(-6 + 6.6 * i); w.part = "rail"; p = at(960 * math.cos(a), -260, 960 * math.sin(a)); w.plate(p, Y, at(-math.sin(a), 0, math.cos(a)), (44, 40, 104), WIRE)
        for h in range(4):
            w.part = "bar"; e = at(960 * math.cos(a), -320 - 60 * h, 960 * math.sin(a))
            if np.linalg.norm(e) < 1118:
                w.plate(e, Z, Y, (24, 24, 56), W.BLUE if i % 4 == 0 else WIRE)
    for q in range(5):                                                     # his shirts
        c = at((660, 440, 250, 760, 540)[q], (-800, -880, -960, -620, -760)[q], (330, 420, 260, 480, 560)[q] * 0.9); a = 0.7 * q; s = at(math.cos(a), 0.2, math.sin(a)); s = W.unit(s); v = W.unit(np.cross(s, at(0.1, 1, 0.5))); n = np.cross(s, v); w.part = "shirt"
        for i in range(-1, 2):
            for j in range(3):
                w.plate(c + s * 52 * i + v * 52 * (j - 1), n, v, (48, 20, 48), W.BLUE if i == 0 else CROW if q == 2 else WIRE)
        for m in (-1, 1):
            w.plate(c + s * m * 110 - v * 40, n, W.unit(s * m + v * 0.6), (42, 20, 64), W.BLUE)


def build(w):
    nest(w)
    crow(w)
    tree(w)
    flat(w)
    big_(w, at(10, 850, 0), 1.14, "head", "eye", "bill")
    B.first(w, "eye", "good", "bill", "head", "wing", "shank", "body", "tail", "shirt", "himface", "him", "nest", "rail", "bar", "bough", "twig")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 620, 1380).tolist(), "target": at(20, 300, 0).tolist(), "fov": 80},
    "nest": {"pos": at(620, 120, 1280).tolist(), "target": at(40, -60, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
