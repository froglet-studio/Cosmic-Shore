"""A lobster in the tank at a restaurant with rubber bands on its claws, and the core's the bubbles.

It's seen the menu. It can read it from there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lobstertank"
SEED = 2157
NAME = "It Can Read the Menu from There"
DESCRIPTION = "A lobster in the tank by the door of a restaurant, with its claws up either side of the core and a rubber band on each. It's been in there since June. It's the only one left. It can see the board, and it's seen the price go up, and it was quite pleased. And people come in, and they look, and they say hello to it, and then they have the soup. There's a boy that comes on a Friday with his grandad. He puts his hand on the glass, and it puts a claw on the other side. And he's been saving. And he's come in on his birthday in a tie, and he's got an envelope, and he's asked for the lobster, please, and the waiter's said how would you like it. And he's said, in a bucket. It's off the end of the pier now. It's kept the bands."
SUBJECT = "a lobster in a restaurant tank with rubber bands on its claws, bought by a boy and let go"
PARTS = {"nucleus": "Suds", "membrane": "Cilia", "cytoplasm": ("Bubbles", "even"), "sky": "Aquarium"}
ORIGIN = {
    "maker": "a living lobster that's seen the menu",
    "today": "a boy with an envelope",
    "needs": "a restaurant on the front with a tank in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TANK, DINERS, LOBSTER = W.TEAMS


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



def claw(w, m):
    """it's got a rubber band on"""
    A = curve([at(230 * m, 470, 170), at(520 * m, 420, 230), at(700 * m, 180, 270), at(690 * m, -60, 330)], 520, 1040, 18); tube_(w, A, [(0, 52), (0.6, 60), (1, 78)], "arm", 34, 25, lambda t, a, i, q: W.BLUE if i % 6 == 0 else LOBSTER, Z)
    c = at(690 * m, 20, 420); u = W.unit(at(-0.10 * m, 0.98, 0.05)); s = W.unit(np.cross(u, Z)) * m; n = np.cross(s, u) * m
    for r in range(13):                                                    # the big half, and the thumb
        t = r / 12; hw = (150 if m > 0 else 122) * math.sin(math.pi * (0.16 + 0.78 * t)) ** 0.8; y = -190 + 430 * t
        for g in range(-3, 4):
            x = hw * g / 3; w.part = "claw"; gap = t > 0.46 and abs(x + 30) < 26
            if not gap:
                for z in (1, -1):
                    w.plate(c + u * y + s * x + Z * z * 58 * math.sqrt(max(0.05, 1 - (g / 3.4) ** 2)), W.unit(Z * z + s * 0.35 * g), u, (hw / 3 * 0.88, 25, 33), W.BLUE if (t > 0.5 and g in (-1, 0)) or r == 0 else LOBSTER)
    for i in range(20):                                                    # there
        a = i / 20 * math.tau; w.part = "band"; hw = 176 if m > 0 else 146; w.plate(c + u * 90 + s * hw * math.cos(a) + Z * 92 * math.sin(a), W.unit(s * math.cos(a) / hw + Z * math.sin(a) / 92), u, (46, 30, 62), TANK if i % 5 else W.BLUE)


def lobster(w):
    lk = lambda t, a, i, q: W.BLUE if i % 7 == 6 else LOBSTER
    P = curve([at(0, 540, 260), at(0, 640, 60), at(0, 600, -240)], 560, 900, 18); tube_(w, P, [(0, 92), (0.3, 168), (1, 176)], "shell", 46, 20, lk, Y)
    T = curve([at(0, 560, -290), at(0, 380, -560), at(0, 40, -700), at(0, -300, -640)], 600, 900, 19); tube_(w, T, [(0, 170), (1, 96)], "tail", 46, 20, lambda t, a, i, q: W.BLUE if i % 4 == 3 else LOBSTER, Z)
    for k in range(-2, 3):
        w.part = "fan"; o = W.unit(at(0.42 * k, -0.9, 0.2)); rd(w, [at(0, -340, -610) + o * (50 + 46 * j) for j in range(5)], 96, 26, 43, lambda j, *_: W.BLUE if j == 4 else LOBSTER, normal=Z)
    w.part = "beak"; rd(w, [at(0, 566 + 9 * k, 300 + 38 * k) for k in range(4)], 60, 40, 36, LOBSTER, taper=lambda t: 1.2 - 0.9 * t)
    for m in (-1, 1):
        w.part = "stalk"; rd(w, [at((56 + 18 * k) * m, 590 + 26 * k, 300 + 26 * k) for k in range(4)], 30, 30, 32, W.BLUE); lump(w, at(134 * m, 700, 410), X, Y, Z, (46, 46, 46), 24, 27, lambda i, d: W.BLUE if d[2] > 0.6 else TANK, "eye", 26)
        V = curve([at(40 * m, 560, 350), at(280 * m, 700, 460), at(620 * m, 720, 400), at(900 * m, 420, 330), at(980 * m, 60, 300)], 540, 1085, 34); w.part = "feeler"; rd(w, V, 22, 24, 33, lambda k, *_: W.BLUE if k % 4 == 3 else LOBSTER, taper=lambda t: 1.3 - 0.7 * t)
        w.part = "feeler"; rd(w, curve([at(24 * m, 570, 380), at(110 * m, 520, 520), at(200 * m, 400, 600)], 540, 1000, 30), 18, 22, 28, W.BLUE)
        for k in range(4):                                                 # and those
            z = 150 - 130 * k; w.part = "leg"; rd(w, curve([at(150 * m, 520, z), at(470 * m, 520, z), at(600 * m, 160, z - 40), at(540 * m, -300, z - 10), at(560 * m, -520, z)], 500, 1050, 34), 38, 36, 33, lambda j, *_: W.BLUE if j % 5 == 4 else LOBSTER, taper=lambda t: 1.2 - 0.6 * t)
        claw(w, m)


def tank(w):
    H, V, D = 850, 560, 380                                                # and it's the only one left
    for y in (-V, V + 60):
        for z in (-D, D):
            w.part = "edge"; rd(w, [at(x, y, z) for x in np.linspace(-H, H, 24)], 44, 44, 72, W.BLUE if z > 0 else TANK)
        for x in (-H, H):
            w.part = "edge"; rd(w, [at(x, y, z) for z in np.linspace(-D, D, 11)], 44, 44, 74, TANK)
    for x in (-H, H):
        for z in (-D, D):
            w.part = "edge"; rd(w, [at(x, y, z) for y in np.linspace(-V, V + 60, 17)], 44, 44, 70, TANK)
    for i in range(-9, 10):                                                # gravel
        for j in range(-4, 5):
            w.part = "gravel"; w.plate(at(90 * i, -V + 20 + 14 * math.sin(3 * i + 5 * j), 84 * j), Y, X, (76, 26, 80), W.BLUE if (i * 3 + j * 5) % 7 == 0 else TANK)
    b = at(420, -430, 190)                                                 # somebody's put it a castle in
    for r in range(4):
        for i in range(9):
            a = i / 9 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "castle"
            if r < 3 or i % 2:
                w.plate(b + o * 76 + Y * 46 * r, o, Y, (46, 28, 42), W.BLUE if r == 3 else DINERS)


def diners(w):
    for q, (x, z, h) in enumerate(((-640, 720, 380), (-340, 800, 300), (560, 780, 360))):
        man_(w, at(x, -650, z), h, W.unit(at(-x * 0.6, 150, -z)), DINERS, W.BLUE, ("boy", "grandad", "waiter")[q])
    for i in range(-4, 5):                                                 # the board, and it's gone up
        for j in range(5):
            p = at(76 * i, 760 + 70 * j - 40, -420); w.part = "menu"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Z, Y, (70, 26, 64), W.BLUE if abs(i) == 4 or j == 0 else DINERS)
    for r in range(4):                                                     # and tables
        for x in (-1, 1):
            b = at(930 * x, -440, -330 + 190 * r); w.part = "table"
            if np.linalg.norm(b) < 1085:
                ro_(w, "table", b, Y, X, 52, 9, 48, 34, lambda i: W.BLUE if i % 3 == 0 else DINERS)


def build(w):
    lobster(w)
    tank(w)
    diners(w)
    B.first(w, "eye", "stalk", "band", "claw", "feeler", "beak", "arm", "leg", "shell", "tail", "fan", "boyface", "boy", "grandadface", "grandad", "waiterface", "waiter", "castle", "edge", "gravel", "menu", "table")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 200, 1470).tolist(), "target": at(0, 80, 0).tolist(), "fov": 84},
    "claw": {"pos": at(1000, 200, 980).tolist(), "target": at(80, 60, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Scallop", "Space"))]
HIVES = []
