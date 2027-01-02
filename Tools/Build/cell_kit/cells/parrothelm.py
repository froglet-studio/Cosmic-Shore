"""A ship's wheel with the core in the middle of it, and there's a parrot got hold of it with both feet.

They've all gone for a lie down. It said, I'll give you a shout.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parrothelm"
SEED = 2213
NAME = "It Said It Would Give Them a Shout"
DESCRIPTION = "A great big ship's wheel, all handles, with the core for the hub, and a parrot on the top of it with one foot on each side, steering. There's nobody else up. The captain had been awake for two days, and there was a parrot on his shoulder and it said, go on, I've got it. In his voice. So he's gone. And the first mate's come up, and it's told him, in the captain's voice, to have the afternoon off. And it's told the cook. It's always wanted to go left. And they've gone left. And it's got its eyes shut a bit in the wind, and it's singing. They all woke up on the Friday and it was ever so hot and there was a lot of trees, and there was about four hundred parrots. They'd got a table laid. And the captain's looked at it. It said, land ahoy, in his voice, and it's gone and stood behind its mum. It did say it would give them a shout."
SUBJECT = "A parrot steering a sailing ship, standing on the ship's wheel in the captain's hat while the crew sleep."
PARTS = {"nucleus": "Armillary", "membrane": "Veins", "cytoplasm": ("Feather", "even"), "sky": "Tallships"}
ORIGIN = {
    "maker": "a living parrot that's always wanted to go left",
    "today": "a captain who'd been awake for two days",
    "needs": "an island with four hundred parrots and a table laid",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHIP, CAPTAIN, PARROT = W.TEAMS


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



def mask_(w, tag, look, zf, kx=1.0, ky=1.0, R0=452, R1=960, step=46, wide=48, th=24):
    """a great big face, all the way round the core: look(x, y) says the colour, or nothing at all; zf(r) how far it comes out"""
    r = R0
    while r <= R1:
        n = int(math.tau * r / wide)
        for i in range(n):
            a = (i + 0.5 * (int(r / step) % 2)) / n * math.tau; x, y = r * kx * math.cos(a), r * ky * math.sin(a); C = look(x, y)
            p = at(x, y, zf(r)); o = at(math.cos(a), math.sin(a), 0); w.part = tag
            if C is not None and 486 < np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(Z + o * (zf(r - 20) - zf(r + 20)) / 40), o, (math.tau * r / n * 0.90 * (kx + ky) / 2, th, step * 0.90), C)
        r += step


def bigeye_(w, c, r, ring, dark, tag="eye", squint=1.0):
    """one eye: a rim, a colour, and a dark middle with a light in it"""
    for rr, k, C, d in ((1.0, 22, ring, 0), (0.70, 15, dark, 12), (0.36, 8, dark, 20)):
        for i in range(k):
            a = i / k * math.tau; w.part = tag; w.plate(c + at(r * rr * math.cos(a), r * rr * squint * math.sin(a), d), Z, X * math.cos(a) + Y * math.sin(a), (math.tau * r * rr / k * 0.88, 30, r * 0.27), C)
    w.part = tag; w.plate(c + at(-r * 0.34, r * 0.40 * squint, 54), Z, Y, (r * 0.30, 22, r * 0.30), W.BLUE)

def helm(w):
    """it's always wanted to go left"""
    for R, z, wd, C in ((720, 90, 80, 0), (720, -90, 80, 0), (770, 0, 160, 1), (672, 0, 160, 2)):
        n = 48
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "rim"; w.plate(o * R + Z * z, Z if C == 0 else o, o if C == 0 else Z, (math.tau * R / n * 0.9, 12, wd), W.BLUE if C == 2 or i % 6 == 0 else SHIP)
    for q in range(8):
        a = (q + 0.5) / 8 * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "spoke"
        for r, wd in ((512, 60), (556, 80), (600, 66), (640, 52)):
            for i in range(6):
                b = i / 6 * math.tau; v = np.cross(Z, o) * math.cos(b) + Z * math.sin(b); w.plate(o * r + v * wd * 0.55, v, o, (wd * 0.52, 13, 40), W.BLUE if wd == 80 else SHIP)
        for k, wd in enumerate((52, 70, 80, 74, 56, 40)):                  # you've to hold it by these
            for i in range(7):
                b = i / 7 * math.tau; v = np.cross(Z, o) * math.cos(b) + Z * math.sin(b); w.part = "handle"; p = o * (820 + 42 * k) + v * wd * 0.6
                if np.linalg.norm(p) < 1112:
                    w.plate(p, v, o, (wd * 0.50, 13, 38), W.BLUE if k == 0 else SHIP)


def parrot(w):                                                             # one foot on each side
    lump(w, at(0, 660, 260), X, Y, Z, (130, 200, 120), 130, 40, lambda i, d: W.BLUE if d[2] > 0.5 and int(d[1] * 5 + 9) % 2 else PARROT, "body", 34)
    f = W.unit(at(0.45, -0.12, 0.88)); s, u = hd(w, at(0, 890, 300), f, (116, 112, 112), 90, (34, 38, 34), lambda i, d: PARROT); H = at(0, 890, 300)
    for m in (-1, 1):
        eye_(w, H + s * m * 82 + u * 22 + f * 62, W.unit(f * 0.6 + s * m), u, 56, SHIP)
        for k in range(8):                                                 # the wind's got in it
            for g in range(5):
                p = at((150 + 74 * k) * m, 830 - 34 * k - (40 + 8 * k) * g + 9 * k * math.sin(0.5 * k), 190 - 18 * k + 8 * g); w.part = "wing"
                if 620 < np.linalg.norm(p) < 1112 and g < 5 - (k > 5):
                    w.plate(p, W.unit(Z + Y * 0.2), W.unit(Y + X * 0.15 * m), (66, 60, 44 + 5 * k), W.BLUE if g == 3 else PARROT if g < 3 else CAPTAIN)
        for g in range(3):
            w.part = "claw"; rd(w, [at((250 + 34 * (g - 1)) * m, 700 - 26 * k, 130 + 44 * math.sin(math.pi * k / 4)) for k in range(5)], 24, 44, 28, CAPTAIN)
        w.part = "shin"; rd(w, [at((110 + 32 * k) * m, 560 + 34 * k, 270 - 26 * k) for k in range(5)], 40, 40, 44, PARROT)
    for k in range(6):
        t = k / 5; w.part = "beak"; w.plate(H + f * (112 + 60 * math.sin(math.pi * 0.62 * t)) - u * (-18 + 22 * k), W.unit(f * (1 - t) - u * t * 0.5 + f * 0.3), u, (70 - 10 * k, 44, 25), CAPTAIN)
    for i in range(14):                                                    # and it's got his hat on
        a = i / 14 * math.tau; o = s * math.cos(a) + f * math.sin(a); w.part = "hat"
        for g in range(2):
            p = H + u * (100 + 34 * g) + o * (96 - 14 * g)
            if np.linalg.norm(p) < 1114:
                w.plate(p, W.unit(o + u * 0.3 * g), u, (math.tau * 96 / 14 * 0.88, 30, 34), CAPTAIN if g == 0 else W.BLUE)
    for q in (-1, 0, 1):
        w.part = "tail"; rd(w, [p for p in (at(40 * q + 16 * q * k, 520, 100 - 46 * k) - Y * 10 * k for k in range(9)) if np.linalg.norm(p) > 500], 46, 24, 44, lambda k, *_: W.BLUE if k % 4 == 3 else PARROT if q else CAPTAIN)


def deck(w):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(108 * i, -900, 108 * j); w.part = "deck"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, X, (98, 6, 104), W.BLUE if i % 3 else SHIP)
    for k in range(4):
        for i in range(9):
            a = i / 9 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "post"; p = at(0, -860 + 24 * k, -40) + o * (150 - 16 * k)
            if np.linalg.norm(p) < 1108:
                w.plate(p, o, Y, (math.tau * 140 / 9 * 0.8, 24, 24), SHIP)
    for q, x in enumerate((-560, 560)):                                    # they've all gone for a lie down
        c = at(x, -740, 420); lump(w, c, X, Z, Y, (150, 70, 50), 70, 38, lambda i, d: W.BLUE if d[0] * (1 if q else -1) > 0.7 else CAPTAIN, "asleep", 80)
        for k in range(6):
            w.part = "hatnose"; w.plate(c + at((120 if q else -120) + 24 * math.cos(k), 60, 24 * math.sin(k)), Y, X, (24, 40, 24), CAPTAIN)


def build(w):
    parrot(w)
    helm(w)
    deck(w)
    B.first(w, "eye", "beak", "hat", "claw", "head", "body", "shin", "wing", "tail", "handle", "spoke", "rim", "asleep", "hatnose", "post", "deck")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 60, 1490).tolist(), "target": at(0, 0, 0).tolist(), "fov": 98},
    "side": {"pos": at(-940, 240, 1060).tolist(), "target": at(0, 0, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Gull", "Time"), ("Mouse", "Charge"), ("Butterfly", "Space"))]
HIVES = []
