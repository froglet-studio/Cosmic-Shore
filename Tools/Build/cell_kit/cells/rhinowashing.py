"""A rhinoceros with somebody's washing on its horn, going right over the core at a run.

It can't see. It's got a pillow case.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "rhinowashing"
SEED = 2139
NAME = "It Has Gone Through Four Gardens and It Has Got a Sheet"
DESCRIPTION = "A rhinoceros going right over the core at a run with the whole of the washing line on it. It only wanted the grass. And it's put its head up and it's all gone white. And it's gone. It's gone through at number nine, and it's got their towels. It's gone through at number eleven. It's got a duvet cover on with rockets, and four socks, and Mr Okafor's good shirt on the horn with the arms out. It looks like he's riding it. And there's people out on their steps, and they've been very good, they've all said which are theirs. And it's got to the river, and it's stopped, and it's stood there and breathed. And a lady's gone up with the basket. She's took the pegs off, one at a time. She's folded it. And it's had its horn done with a dry cloth. It comes back Mondays."
SUBJECT = "a rhinoceros running off with a washing line and the clothes on its horn"
PARTS = {"nucleus": "Windcups", "membrane": "Fronds", "cytoplasm": ("Pappus", "even"), "sky": "Savanna"}
ORIGIN = {
    "maker": "a living white rhinoceros that comes back Mondays",
    "today": "a lady with a basket",
    "needs": "four gardens with the washing out",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GARDEN, WASHING, RHINO = W.TEAMS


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



def rhino(w):
    """at a run"""
    cw = lambda t, a, i, q: W.BLUE if i % 9 == 0 or (i % 9 == 4 and q % 5 == 0) else RHINO
    P = curve([at(-660, 470, -60), at(-380, 640, -40), at(0, 690, -20), at(360, 650, 20), at(560, 560, 60)], 640, 900, 20); tube_(w, P, [(0, 170), (0.3, 226), (0.7, 226), (1, 190)], "body", 56, 9, cw, Y)
    c = at(700, 360, 220); f = W.unit(at(0.52, -0.42, 0.74)); s, u = hd(w, c, f, (128, 132, 150), 180, (36, 28, 36), lambda i, d: RHINO)
    for g in range(6):                                                     # a long square face
        R = 112 - 5 * g + (12 if g > 3 else 0)
        for i in range(14):
            a = i / 14 * math.tau; o = s * math.cos(a) * 0.92 + u * math.sin(a); p = c + f * (100 + 34 * g) - u * 16 + o * R; w.part = "muzzle"
            if np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(o), f, (math.tau * R / 14 * 0.88, 28, 32), W.BLUE if g == 5 else RHINO)
    for h0, n, k in ((230, 7, 1.0), (96, 4, 0.66)):                        # the horn that it's all on
        for j in range(n):
            p = c + f * (h0 + 5 * j - 1.2 * j * j) + u * (110 + 38 * j)
            r = 44 * k * (1 - j / (n + 0.6))
            for i in range(6):
                a = i / 6 * math.tau; o = s * math.cos(a) + f * math.sin(a); w.part = "horn"
                if np.linalg.norm(p + o * r) < 1118:
                    w.plate(p + o * r, o, u, (max(18, r * 0.95), 26, 36), W.BLUE)
    for m in (-1, 1):
        eye_(w, c + s * m * 124 + u * 34 + f * 84, W.unit(s * m + f * 0.4), u, 38, GARDEN); w.part = "ear"
        rd(w, [c + s * m * (80 + 12 * k) + u * (108 + 36 * k) - f * (50 + 6 * k) for k in range(4)], 58, 30, 34, lambda k, *_: W.BLUE if k == 3 else RHINO, taper=lambda t: 1.1 - 0.7 * abs(t - 0.4), normal=f)
        for x, lean, lift in ((-560, -190 * m - 40, 0), (470, 210 * m + 30, 1)):
            z = 150 * m; L = curve([at(x, 420, z), at(x + 0.35 * lean + (40 if x > 0 else -40), 60, z * 1.3), at(x + 0.9 * lean + (110 if x > 0 else -110), -260, z * 1.4)], 520, 1080, 18)
            tube_(w, L, [(0, 136), (0.5, 92), (1, 84)], "leg", 42, 12, lambda t, a, i, q: W.BLUE if t > 0.9 else cw(t, a, i, q), Z); lump(w, L[-1] + at(0, -46, 10), X, Y, Z, (92, 38, 92), 22, 36, lambda i, d: W.BLUE, "foot", 28)
    w.part = "tail"; rd(w, [at(-800 - 34 * k, 500 + 46 * k - 7 * k * k, -60) for k in range(6)], 30, 30, 46, lambda k, *_: W.BLUE if k > 3 else RHINO)


def washing(w):
    """they've all said which are theirs"""
    def sheet(o, e, d, nx, ny, look, wave=0.0, tag="sheet"):
        n = W.unit(np.cross(e, d))
        for i in range(nx):
            for j in range(ny):
                p = o + e * 62 * i + d * 62 * j + n * wave * math.sin(0.9 * i + 0.5 * j); w.part = tag
                if 484 < np.linalg.norm(p) < 1118:
                    w.plate(p, W.unit(n - e * wave * 0.013 * math.cos(0.9 * i + 0.5 * j)), d, (58, 84, 58), look(i, j))
    st = lambda i, j: W.BLUE if j in (0, 5) else WASHING
    sheet(at(-200, 610, 290), X, W.unit(-Y + Z * 0.45), 7, 6, lambda i, j: W.BLUE if (i + j) % 3 == 0 else WASHING, 10)                       # a duvet cover
    L = [at(560 - 118 * k, 800 - 40 * abs(k - 4) + 30 * math.sin(1.3 * k), 130 - 40 * k) for k in range(13)]; w.part = "line"; rd(w, [p for p in curve(L, 640, 1090, 54)], 18, 24, 50, W.BLUE)
    for q, (x, y, z) in enumerate(((-640, 700, -170), (-860, 560, -240), (-980, 330, -250))):
        sheet(at(x, y, z), W.unit(-X - Y * 0.25), W.unit(-Y * 0.55 - X * 0.8), 3, 5, st if q % 2 else (lambda i, j: W.BLUE if i == 1 else WASHING), 14, "towel")
    c = at(770, 670, 350)                                                  # Mr Okafor's good shirt with the arms out
    for i in range(-2, 3):
        for j in range(5):
            w.part = "shirt"; w.plate(c + at(44 * i, -44 * j + 60, 0), Z, Y, (40, 60, 40), W.BLUE if i == 0 else WASHING)
    for m in (-1, 1):
        w.part = "shirt"; rd(w, [p for p in [c + at(m * (126 + 42 * k), 60 + 16 * k, 10 * k) for k in range(5)] if np.linalg.norm(p) < 1118], 62, 28, 38, lambda k, *_: W.BLUE if k == 4 else WASHING, normal=Z)
    for q in range(5):                                                     # and four socks
        a = math.radians(60 + 62 * q); p = at(700 * math.cos(a) - 100, -300 - 40 * (q % 2), 620 * math.sin(a)); w.part = "sock"; rd(w, [p + Y * (90 - 36 * k) + X * max(0, k - 2) * 40 for k in range(5)], 60, 60, 34, lambda k, *_: W.BLUE if k in (0, 4) else WASHING, normal=Z)


def gardens(w):
    for i in range(-9, 10):
        for g in range(-6, 8):
            p = at(116 * i, -560, 116 * g); w.part = "grass"
            if 520 < np.linalg.norm(p) < 1092:
                w.plate(p, Y, X, (108, 8, 104), W.BLUE if i % 5 == 0 else GARDEN)
    for q in range(24):                                                    # it's gone through at number nine
        a = math.radians(186 + 7.3 * q); o = at(math.cos(a), 0, math.sin(a)); w.part = "fence"
        if q in (10, 11, 12, 13):
            continue
        rd(w, [o * 960 + Y * (-490 + 68 * k) for k in range(4 + q % 2)], 74, 24, 60, W.BLUE if q % 5 == 0 else GARDEN, normal=o)
    for x, z in ((-880, 330), (900, -60)):
        w.part = "prop"; rd(w, [at(x, -490 + 72 * k, z) for k in range(11)], 34, 34, 64, GARDEN)
    man_(w, at(-600, -540, 560), 330, W.unit(at(0.7, 0.3, 0.1)), GARDEN, W.BLUE, "lady")


def build(w):
    rhino(w)
    big_(w, at(700, 360, 220), 1.10, "head", "eye", "ear", "muzzle", "horn")
    washing(w)
    gardens(w)
    B.first(w, "eye", "horn", "ear", "muzzle", "head", "shirt", "sheet", "towel", "line", "foot", "leg", "body", "tail", "sock", "ladyface", "lady", "prop", "fence", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 300, 1470).tolist(), "target": at(40, 140, 0).tolist(), "fov": 84},
    "shirt": {"pos": at(980, 520, 900).tolist(), "target": at(60, 200, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Swallow", "Time"), ("Bee", "Charge"), ("Mouse", "Space"))]
HIVES = []
