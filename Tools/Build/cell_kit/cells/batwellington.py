"""A bat asleep hanging in a wellington boot, and the core's in there with it, down where the foot goes.

They were by the back door. It was looking for a cave.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "batwellington"
SEED = 2145
NAME = "It Is Dry and It Is Dark and There Is Only the One Way In"
DESCRIPTION = "A bat asleep in a wellington, hung upside down off the top, and the core's down where the foot goes. It was a wet October. They were by the back door in a row, there were six. And it's been in all of them. And there's a small red one that's got a frog's eyes on it, and it didn't like the look of that. And it's gone in Dad's. It's a very good cave. It smells of a lot of other people. And Dad's come out in his socks, it's Saturday, and he's picked them up. And he always bangs them. He's done it every day of his life. And he's not. He doesn't know why. He's had a look in. And he's gone to the match in his slippers. It came out in April, and it went round the light, and it was off. He's had them bronzed, that pair."
SUBJECT = "a bat roosting asleep in a wellington boot by the back door"
PARTS = {"nucleus": "Swings", "membrane": "Roots", "cytoplasm": ("Moth", "even"), "sky": "Winterroom"}
ORIGIN = {
    "maker": "a living bat that was looking for a cave",
    "today": "a dad in his slippers",
    "needs": "a back door with six pairs by it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PORCH, BOOT, BAT = W.TEAMS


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



def bat(w):
    """hung upside down off the top"""
    c = at(0, 740, 200); lump(w, c, X, Y, Z, (120, 170, 104), 150, 34, lambda i, d: W.BLUE if i % 9 == 0 else BAT, "body", 28)
    h = at(0, 540, 340); f = W.unit(at(0.14, -0.10, 0.98)); s = X; u = -Y; lump(w, h, s, u, f, (96, 84, 88), 90, 29, lambda i, d: BAT, "head", 28); lump(w, h + f * 84 + u * 8, s, u, f, (44, 34, 34), 14, 25, lambda i, d: W.BLUE, "muzzle", 28)
    for m in (-1, 1):
        for k in range(3):                                                 # it's been in all of them, and it's asleep
            w.part = "eye"; w.plate(h + s * m * (34 + 15 * k) + f * (82 - 7 * k) + u * (30 - 6 * (k == 1)), W.unit(f + s * m * 0.4), s, (17, 30, 14), PORCH)
        for k in range(4):                                                 # ears hanging down
            p = h + s * m * (58 + 9 * k) + u * (74 + 34 * k); w.part = "ear"
            if np.linalg.norm(p) > 500:
                w.plate(p, f, u, (62 - 13 * k, 28, 32), W.BLUE if k in (0, 1) else BAT)
        for q in range(5):                                                 # wings let down, one each side
            a0 = at((170 + 60 * q) * m, 800 - 60 * q, 30 - 20 * q); a1 = at((420 + 66 * q) * m, 240 - 90 * q, 250 - 60 * q)
            for j in range(8):
                p = a0 + (a1 - a0) * (j / 7) + at(70 * m * math.sin(j / 7 * math.pi), 0, 50 * math.sin(j / 7 * math.pi)); w.part = "wing"
                if 500 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(Z + X * m * 0.25), W.unit(a1 - a0), (62, 60, 82), W.BLUE if j == 7 else BAT)
        w.part = "finger"; rd(w, curve([at(110 * m, 820, 150), at(330 * m, 700, 220), at(560 * m, 330, 260), at(610 * m, -60, 190)], 520, 1080, 56), 26, 30, 52, W.BLUE)
        w.part = "foot"; rd(w, [at(46 * m, 910 + 34 * k, 170) for k in range(4)], 30, 30, 32, PORCH)


def boot(w):
    """it smells of a lot of other people"""
    for r in range(14):                                                    # the leg of it, cut open at the front
        y = 860 - 100 * r; k = 1 if r < 8 else 1 + 0.03 * (r - 8); a0 = 0.30 if r < 13 else 2
        for i in range(34):
            a = i / 34 * math.tau; o = at(math.sin(a), 0, math.cos(a)); Rx = min(690, math.sqrt(max(1, 1075 ** 2 - y * y))) * k; p = at(o @ X * Rx, y, o @ Z * Rx * 0.86); w.part = "boot"
            if o @ Z > a0 or not 484 < np.linalg.norm(p) < 1110 or y < -520 and o @ X < -0.2:
                continue
            w.plate(p, o, Y, (math.tau * Rx / 34 * 0.88, 10, 90), W.BLUE if r == 0 or (i + r * 2) % 9 == 0 else BOOT)
    F = curve([at(420, -640, 60), at(100, -660, 200), at(-300, -650, 330), at(-640, -640, 420)], 620, 1080, 20)
    for k, p in enumerate(F):                                              # and the foot
        t = k / (len(F) - 1); R = 190 + 30 * math.sin(math.pi * t) - 450 * max(0, t - 0.8)
        if k % 4 == 0:
            d = W.unit(F[min(k + 2, len(F) - 1)] - F[max(k - 2, 0)]); g = W.unit(np.cross(Y, d))
            for i in range(20):
                a = i / 20 * math.tau; o = g * math.cos(a) + Y * math.sin(a); q = p + o * R; w.part = "toe"
                if 484 < np.linalg.norm(q) < 1112 and not (o @ Y > 0.2 and t < 0.45):
                    w.plate(q, o, d, (math.tau * R / 20 * 0.88, 16, 72), W.BLUE if o @ Y < -0.75 or k % 12 == 0 else BOOT)
    for i in range(36):                                                    # a band round the top
        a = i / 36 * math.tau; o = at(math.sin(a), 0, math.cos(a)); p = at(o @ X * 540, 900, o @ Z * 460); w.part = "band"
        if np.linalg.norm(p) < 1112:
            w.plate(p, o, Y, (84, 40, 62), W.BLUE if i % 2 else BOOT)


def porch(w):
    for i in range(-8, 9):
        for g in range(-7, 9):
            p = at(118 * i, -890, 118 * g); w.part = "mat"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (108, 26, 108), W.BLUE if (i + g) % 4 == 0 else PORCH)
    for q, (x, z, k) in enumerate(((840, 380, 0.9), (880, 120, 0.9), (-860, -260, 0.75), (-760, -520, 0.75), (-900, 60, 0.5))):       # in a row, there were six
        b = at(0.80 * x, -770, 0.86 * z)
        for r in range(6):
            for i in range(12):
                a = i / 12 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = b + o * 92 * k + Y * 76 * r * k; w.part = "pair"
                if np.linalg.norm(p) < 1112:
                    w.plate(p, o, Y, (44 * k, 26, 68 * k), W.BLUE if r == 5 else PORCH)
        lump(w, b + at(-110 * k * (1 if x > 0 else -1), 10, 60 * k), X, Y, Z, (110 * k, 60 * k, 70 * k), 22, 44 * k, lambda i, d: PORCH, "pair", 28)


def build(w):
    bat(w)
    boot(w)
    porch(w)
    B.first(w, "eye", "muzzle", "ear", "head", "finger", "foot", "body", "wing", "band", "toe", "boot", "pair", "mat")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 300, 1460).tolist(), "target": at(0, 140, 0).tolist(), "fov": 84},
    "side": {"pos": at(-980, 420, 960).tolist(), "target": at(0, 60, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
