"""A horse bringing a Christmas tree home on a sledge, going right over the core, and the core's the light in the window it's going to.

It won't go in at the door.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "horsetree"
SEED = 2142
NAME = "They Have Told Him It Is Bigger Than It Looked in the Wood"
DESCRIPTION = "A horse bringing a tree home on a sledge in the snow, and the core's the light in the window. They'd gone up for a small one. And there was one just behind that, and one behind that. And he's said that'll never go in. And she's said it will. It took the pair of them all afternoon. And the horse has stood there, with snow on its eyelashes, and it's looked at the tree, and it's looked at the sledge. And it's pulled. It's got the bells on. And it's come all the way down with its breath going up and the tree going along behind like somebody's skirt. And it's got to the house. And it doesn't go in. It doesn't go in the door, it doesn't go in the window. And they've had to have it in the yard. The horse ate the bottom half by New Year."
SUBJECT = "a horse pulling a Christmas tree home on a sledge through the snow"
PARTS = {"nucleus": "Kusudama", "membrane": "Fronds", "cytoplasm": ("Snowflake", "even"), "sky": "Snowfirs"}
ORIGIN = {
    "maker": "a living horse with the bells on",
    "today": "two people who'd gone up for a small one",
    "needs": "a house with a light in the window",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, TREE, HORSE = W.TEAMS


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



def horse(w):
    """it's got the bells on"""
    cw = lambda t, a, i, q: W.BLUE if i % 10 == 0 else HORSE
    P = curve([at(-300, 560, -80), at(0, 600, -60), at(320, 590, -20), at(540, 560, 40)], 590, 900, 19); tube_(w, P, [(0, 190), (0.5, 180), (1, 176)], "body", 54, 14, cw, Y)
    N = curve([at(540, 590, 60), at(640, 670, 150), at(660, 700, 240)], 600, 1060, 18); tube_(w, N, [(0, 150), (0.5, 108), (1, 86)], "neck", 42, 22, cw, Z)
    for k in range(9):
        p = N[int(k / 8 * (len(N) - 1))] + W.unit(at(-0.7, 0.7, -0.1)) * (140 - 6 * k); w.part = "mane"
        if np.linalg.norm(p) < 1118:
            w.plate(p, Z, W.unit(at(-0.5, 0.8, 0)), (54, 30, 74), W.BLUE)
    c = at(690, 650, 330); f = W.unit(at(0.44, -0.70, 0.56)); s, u = hd(w, c, f, (82, 88, 108), 110, (30, 27, 30), lambda i, d: HORSE); snout_(w, c, s, u, f, 74, 4, 6, 92, 28, 8, lambda g, i: W.BLUE if g == 5 or (g < 5 and i == 3) else HORSE)
    for m in (-1, 1):
        eye_(w, c + s * m * 80 + u * 14 + f * 40, W.unit(s * m + f * 0.2), u, 38, SNOW); w.part = "ear"
        for k in range(3):
            p = c + s * m * 42 + u * (96 + 32 * k) - f * 40
            if np.linalg.norm(p) < 1118:
                w.plate(p, f, u, (46 - 12 * k, 28, 30), HORSE)
        for x, sw in ((-300, -150 * m), (470, 170 * m)):
            z = 120 * m; L = curve([at(x + (40 if x > 0 else -60), 420, z), at(x + (90 if x > 0 else -170) + 0.5 * sw, 120, z * 1.5 + 60), at(x + (40 if x > 0 else -230) + 0.8 * sw, -160, z * 1.6 + 60), at(x + (60 if x > 0 else -210) + sw, -430, z * 1.6 + 60)], 510, 1080, 19)
            tube_(w, L, [(0, 116), (0.35, 70), (0.8, 46), (1, 62)], "leg", 36, 22, lambda t, a, i, q: W.BLUE if t > 0.86 else cw(t, a, i, q), Z); lump(w, L[-1] + at(6, -44, 6), X, Y, Z, (62, 34, 62), 14, 34, lambda i, d: SNOW, "hoof", 28)
    for i in range(20):                                                    # a collar with bells
        a = i / 20 * math.tau; d = W.unit(at(0.62, 0.72, 0.3)); g = W.unit(np.cross(d, Z)); h = np.cross(d, g); w.part = "collar"; p = at(560, 620, 80) + (g * math.cos(a) + h * math.sin(a)) * 186
        if np.linalg.norm(p) > 484:
            w.plate(p, d, g * math.cos(a) + h * math.sin(a), (52, 50, 44), W.BLUE if i % 2 else SNOW)
    T = curve([at(-430, 600, -90), at(-540, 520, -60), at(-560, 330, -20), at(-600, 160, 10)], 560, 1000, 18); tube_(w, T, [(0, 44), (0.5, 66), (1, 26)], "tail", 34, 27, lambda t, a, i, q: W.BLUE if q % 2 else HORSE, Z)


def tree(w):
    """there was one just behind that"""
    def spot(t, a, r):
        return at(-330 - 620 * t, -420 + 40 * t, 700 - 640 * t) + (at(0.70, 0, 0.72) * math.cos(a) + Y * math.sin(a)) * r
    ax = W.unit(at(-620, 40, -640))
    for r in range(9):                                                     # like somebody's skirt
        t = r / 8; R = 250 * (1 - t) ** 0.85 + 22; n = max(6, int(math.tau * R / 62))
        for i in range(n):
            a = i / n * math.tau + 0.4 * r; o = at(0.70, 0, -0.68) * math.cos(a) + Y * math.sin(a); o = W.unit(o - ax * (o @ ax)); p = spot(t, a, 0) + o * R * 0.72
            for j in (0, 1):
                q = p + o * R * 0.20 * j - ax * (24 + 46 * j); w.part = "tree"
                if 484 < np.linalg.norm(q) < 1112:
                    w.plate(q, W.unit(o + ax * 0.9), W.unit(o - ax * 1.0), (math.tau * R / n * 0.82, 44, 62), W.BLUE if j and i % 4 == 0 else TREE)
    w.part = "stump"; rd(w, [at(-330, -420, 700) - ax * (30 + 48 * k) for k in range(3)], 62, 62, 44, W.BLUE)
    for m in (-1, 1):                                                      # and the sledge
        o = W.unit(np.cross(Y, ax)); w.part = "sledge"; R = [at(-330 - 620 * t, -650, 700 - 640 * t) + o * 130 * m for t in np.linspace(-0.12, 0.92, 13)]; rd(w, [p for p in R if np.linalg.norm(p) < 1100], 36, 44, 66, SNOW)
        for q in (2, 6, 9):
            w.part = "sledge"; w.plate(R[q] + Y * 48, o, Y, (44, 30, 60), SNOW)
        w.part = "trace"; rd(w, curve([at(-330, -560, 700) + o * 100 * m, at(-60 + 60 * m, -480, 640), at(300, -160, 560 + 60 * m), at(560, 330, 330 + 60 * m), at(570, 520, 220 + 40 * m)], 540, 1080, 56), 18, 24, 52, W.BLUE)


def snow(w):
    for i in range(-9, 10):
        for g in range(-8, 9):
            x = 116 * i; z = 116 * g; p = at(x, -760 + 34 * math.sin(0.006 * x + 0.004 * z), z); w.part = "ground"
            if np.linalg.norm(p) < 1098:
                w.plate(p, W.unit(Y - X * 0.2 * math.cos(0.006 * x + 0.004 * z)), X, (106, 9, 106), W.BLUE if g % 4 == 0 and i % 2 else SNOW)
    for i in range(-3, 4):                                                 # and it doesn't go in the door
        for j in range(5):
            if abs(i) == 3 or j == 4 or (i in (-1, 1)) and j < 4 or j == 0:
                w.part = "house"; p = at(150 + 104 * i, -560 + 100 * j, -780)
                if 500 < np.linalg.norm(p) < 1105:
                    w.plate(p, Z, Y, (94, 34, 92), W.BLUE if j == 4 else SNOW)
    for m in (-1, 1):
        for k in range(5):
            p = at(150 + m * (50 + 88 * k), 90 - 58 * k + 120, -780); w.part = "roof"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Y + X * m * 0.7), W.unit(X * m - Y * 0.7), (150, 34, 98), W.BLUE if k % 2 else SNOW)
    man_(w, at(840, -720, 330), 330, W.unit(at(-0.6, 0.4, 0.4)), SNOW, W.BLUE, "him")


def build(w):
    horse(w)
    big_(w, at(690, 650, 330), 1.14, "head", "eye", "ear", "muzzle")
    tree(w)
    snow(w)
    B.first(w, "eye", "muzzle", "ear", "head", "collar", "mane", "neck", "hoof", "leg", "body", "tail", "tree", "stump", "trace", "sledge", "himface", "him", "roof", "house", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 280, 1470).tolist(), "target": at(20, 120, 0).tolist(), "fov": 84},
    "tree": {"pos": at(-960, 300, 1000).tolist(), "target": at(-60, 40, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Moth", "Time"), ("Hare", "Charge"), ("Swallow", "Space"))]
HIVES = []
