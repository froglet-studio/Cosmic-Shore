"""A beaver in somebody's front hall that's built a dam out of shoes, with the core behind it.

There isn't any water. It's in case.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beaverhall"
SEED = 2155
NAME = "There Is No Water in the Hall and That Is Why"
DESCRIPTION = "A beaver sat in a front hall with a dam right across it, and the core's behind the dam. They'd had it in for the winter, it was only little. It had lost its mother. And it's never seen a river, and it's never been shown. And one night they've heard something being dragged. It's done it out of shoes. It's a boot and then a slipper, and it's packed it with a scarf. And there's a clock in it, and there's a leg of a chair. It's very well made. They can't get to the toilet. He's climbed over it, and it's looked at him, and it's mended where he's trod. And the water board's come about something else, and he's stood there, and he's asked who did it. There was a burst pipe in the March. It went as far as the shoes, and it stopped."
SUBJECT = "a rescued beaver kit building a dam out of shoes in the hallway of a house"
PARTS = {"nucleus": "Rootball", "membrane": "Foam", "cytoplasm": ("Splinter", "even"), "sky": "Lanternroom"}
ORIGIN = {
    "maker": "a living beaver that's never been shown",
    "today": "a family with no shoes on",
    "needs": "a hall with a coat stand and a front door",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HALL, SHOES, BEAVER = W.TEAMS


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



def sit_(w, C, m0=1.0, foot=None, wide=600, low=-480, sh=470, th=11):
    """somebody sat up behind the core with an arm down each side of it"""
    P = curve([at(0, -380, -560), at(0, 60, -700), at(0, 420, -520), at(0, 590, -250)], 620, 900, 18); tube_(w, P, [(0, 250 * m0), (0.5, 250 * m0), (1, 170 * m0)], "body", 54, 9, fur(C, 17), Z)
    for m in (-1, 1):
        L = curve([at(180 * m, sh + 30, -300), at((wide - 90) * m, sh - 110, -20), at(wide * m, 0, 200), at((wide - 50) * m, low, 330)], 540, 980, 18)
        tube_(w, L, [(0, 136 * m0), (0.4, 92 * m0), (0.8, 74 * m0), (1, 84 * m0)], "leg", 40, th, lambda t, a, i, q: (W.BLUE if foot is None else foot) if t > 0.88 else W.BLUE if i % 8 == 0 else C, Z)
        w.part = "paw"; w.plate(L[-1] + W.unit(L[-1] - L[-2]) * 26, W.unit(L[-1] - L[-2]), Z, (110 * m0, 26, 110 * m0), W.BLUE)



def beaver(w):
    """it's mended where he's trod"""
    sit_(w, BEAVER, 1.12, None, 610, -250, 440, 13)
    c = at(0, 640, 240); f = W.unit(at(0.16, -0.34, 0.92)); s, u = hd(w, c, f, (168, 146, 158), 270, (33, 26, 33), lambda i, d: BEAVER)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 46 + f * 120, W.unit(f + s * m * 0.5 + u * 0.1), u, 46, HALL)
        for i in range(8):
            a = i / 8 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(c + s * m * 138 + u * 138 + o * 25, f, o, (21, 36, 28), W.BLUE if i % 2 else BEAVER)
        lump(w, c + s * m * 45 - u * 42 + f * 146, s, u, f, (58, 48, 40), 28, 28, lambda i, d: W.BLUE if i % 4 == 0 else BEAVER, "cheek")
        w.part = "tooth"; rd(w, [c + s * m * 19 - u * (98 + 26 * k) + f * 172 for k in range(3)], 34, 36, 25, W.BLUE, normal=f)
        for g in range(3):
            d = W.unit(s * m - u * (0.05 + 0.2 * g)); w.part = "whisker"; rd(w, [c + s * m * 100 - u * 44 + f * 160 + d * (12 + 26 * k) for k in range(5)], 13, 16, 25, W.BLUE)
    lump(w, c + u * 6 + f * 176, s, u, f, (50, 30, 28), 18, 27, lambda i, d: HALL, "nose")
    for j in range(8):                                                     # it's very good for patting
        for i in range(5):
            if abs(i - 2) < 2.7 - 0.07 * (j - 4) ** 2:
                w.part = "tail"; p = at(-600 - 50 * j, -330 + 20 * j, -300 + 58 * (i - 2)); w.plate(p, W.unit(at(0.35, 1, 0)), X, (52, 32, 46), W.BLUE if (i + j) % 2 else BEAVER)


def shoe(w, b, d, k, C, boot=False):
    """one, on its side or on its foot"""
    g = W.unit(np.cross(Y, d))
    for j in range(5):
        t = j / 4; hw = k * (0.24 + 0.10 * math.sin(math.pi * (0.2 + 0.7 * t))); w.part = "shoe"
        w.plate(b + d * k * (t - 0.5) * 1.0, Y, d, (hw * 1.9, 24, k * 0.22), W.BLUE)
        h = k * (0.44 if j < 2 else 0.36 - 0.07 * (j - 2))
        for m in (-1, 1):
            w.plate(b + d * k * (t - 0.5) + g * m * hw * 0.80 + Y * (h * 0.5 + 16), W.unit(g * m + Y * 0.3 * t), Y, (k * 0.22, 24, h), C)
        if j > 1:
            w.plate(b + d * k * (t - 0.5) + Y * (h + 24), W.unit(Y + d * 0.35 * (j - 1)), d, (hw * 1.2, 24, k * 0.22), W.BLUE if j == 2 else C)
    if boot:
        for r in range(4):
            for i in range(7):
                a = i / 7 * math.tau; o = d * math.cos(a) + g * math.sin(a); w.part = "shoe"; w.plate(b - d * k * 0.36 + o * k * 0.23 + Y * (k * 0.52 + 48 * r), o, Y, (k * 0.18, 24, 44), W.BLUE if r == 3 else C)


def dam(w):
    """it's a boot and then a slipper"""
    q = 0
    for r in range(4):                                                     # right across, from the one wall to the other
        for i in range(9 - (r % 2)):
            a = math.radians(154 - (128 / 8) * (i + 0.5 * (r % 2))); R = 830 - 22 * r; o = at(math.cos(a), 0, math.sin(a)); b = o * R - Y * (590 - 98 * r); q += 1
            if np.linalg.norm(b) < 1060:
                t = at(-math.sin(a), 0, math.cos(a)); shoe(w, b, W.unit(t * (1 if q % 2 else -1) + o * (0.35 if q % 3 else -0.3)), 128 + 14 * (q % 3), W.BLUE if q % 4 == 0 else HALL if q % 7 == 3 else SHOES, r == 3 and i % 3 == 1)
    for k in range(7):                                                     # it's packed it with a scarf
        a = math.radians(150 - 20 * k); o = at(math.cos(a), 0, math.sin(a)); w.part = "scarf"; rd(w, [o * (740 - 14 * j) + Y * (-520 + 74 * j + 22 * math.sin(k * 2)) for j in range(4)], 56, 30, 70, lambda j, *_: W.BLUE if j % 2 else SHOES)
    K = at(430, -200, 760); ro_(w, "clock", K, W.unit(Z + Y * 0.2), Y, 70, 14, 34, 36, lambda i: W.BLUE if i % 7 == 0 else SHOES)


def hall(w):
    floor_(w, -680, HALL, "tiles", 840, 14)
    for i in range(-4, 5):                                                 # the front door
        for j in range(-6, 8):
            p = at(78 * i, 110 * j + 20, -760); w.part = "door"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Z, Y, (72, 20, 100), W.BLUE if abs(i) == 4 or j in (0, 5) else HALL)
    for r in range(15):                                                    # a coat stand with two coats on
        w.part = "stand"; w.plate(at(-860, -600 + 66 * r, -160), X, Y, (34, 34, 60), W.BLUE if r % 5 == 0 else HALL)
    for a in range(6):
        o = at(math.cos(a * math.tau / 6), 0, math.sin(a * math.tau / 6)); w.part = "stand"; rd(w, [at(-860, 330, -160) + o * (30 + 34 * k) + Y * 7 * k * k for k in range(4)], 24, 26, 36, HALL)
    for m, x in ((1, -770), (-1, -930)):
        for r in range(7):
            for i in range(-2, 3):
                p = at(x + (34 + 3 * r) * i * 0.8, 280 - 72 * r, -90 + 40 * m - 10 * i * i); w.part = "coat"
                if np.linalg.norm(p) < 1108:
                    w.plate(p, W.unit(Z + X * 0.25 * i), Y, (32, 24, 66), W.BLUE if i == 0 and r % 2 else SHOES if m > 0 else HALL)
    man_(w, at(870, -660, 60), 480, W.unit(at(-0.8, 0.2, 0.5)), HALL, W.BLUE, "him")


def build(w):
    beaver(w)
    big_(w, at(0, 640, 240), 1.12, "head", "eye", "ear", "cheek", "tooth", "whisker", "nose")
    dam(w)
    hall(w)
    B.first(w, "eye", "nose", "tooth", "cheek", "ear", "whisker", "head", "paw", "leg", "tail", "body", "clock", "shoe", "scarf", "himface", "him", "coat", "stand", "door", "tiles")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(80, 240, 1460).tolist(), "target": at(0, 100, 0).tolist(), "fov": 84},
    "side": {"pos": at(-980, 320, 960).tolist(), "target": at(0, 20, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
