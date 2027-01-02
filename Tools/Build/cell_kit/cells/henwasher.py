"""The front of a washing machine, and there's a hen going round in it, and the core's in the middle with the bubbles.

She got in herself. It was warm. She's on delicates.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "henwasher"
SEED = 2214
NAME = "She Is On Delicates and She Has Asked for a Bit Longer"
DESCRIPTION = "The round door of a washing machine with the core in the middle of the drum, and a hen going round it with her feet up, and six eggs and a sock. It had just finished a load. She'd come in out of the rain, and there was a round hole, and it was warm, and somebody'd left a towel. So she's sat down. And he's come in and he's shoved the door to with his knee. It's an eco wash. It goes very slow, does that, it's got a sort of a sway. And he's come back in with his tea and there's been this face go past. And he's dropped his tea. It's got to finish before it'll let you open it. And he's sat on the floor in front of it, and he's waved, every time she's come round. And it's clicked. And she's stepped out, and she's twice the size, she's like a cloud. She's looked at him and she's got back in. The eggs come out white. They'd been brown."
SUBJECT = "A hen going round inside the drum of a front loading washing machine with eggs and a sock."
PARTS = {"nucleus": "Suds", "membrane": "Cilia", "cytoplasm": ("Bubbles", "even"), "sky": "Portholes"}
ORIGIN = {
    "maker": "a living hen that came in out of the rain",
    "today": "a man who's dropped his tea",
    "needs": "a kitchen with a towel in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MACHINE, SOCK, HEN = W.TEAMS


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

def machine(w):
    """it's got to finish before it'll let you"""
    for R, z, wd, th, C in ((900, 260, 74, 40, 0), (970, 290, 74, 50, 1), (1020, 220, 70, 40, 0)):
        n = 64
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), math.sin(a), 0); p = o * R + Z * z; w.part = "door"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Z, o, (math.tau * R / n * 0.9, th * 0.34, wd), W.BLUE if C == 0 and i % 8 < 1 else MACHINE)
    for g in range(6):                                                     # with holes in it, for the wet
        z = 160 - 120 * g; R = math.sqrt(1010 ** 2 - z * z) * 0.95; n = 40
        for i in range(n):
            a = (i + 0.5 * (g % 2)) / n * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "drum"
            if (i + g) % 2:
                w.plate(o * R + Z * z, o, Z, (math.tau * R / n * 0.80, 13, 96), W.BLUE if i % 4 else MACHINE)
    for q in range(3):
        a = q / 3 * math.tau + 0.5; o = at(math.cos(a), math.sin(a), 0)
        for g in range(5):
            for r in range(3):
                w.part = "paddle"; w.plate(o * (880 - 50 * r) + Z * (60 - 110 * g), np.cross(o, Z), o, (100, 22, 44), MACHINE)
    for k in range(5):                                                     # that's the handle, it's hot
        w.part = "catch"; w.plate(at(-1000, -80 + 40 * k, 340), Z, Y, (60, 60, 36), SOCK)


def hen(w):
    a0 = math.radians(128); R = 740; c = at(R * math.cos(a0), R * math.sin(a0), 110); o = W.unit(c); t = W.unit(np.cross(o, Z)); u = -o
    f = W.unit(t + Z * 0.3); s = W.unit(np.cross(u, f)); u = np.cross(f, s)
    lump(w, c, s, u, f, (186, 176, 230), 250, 48, lambda i, d: HEN, "body", 50)
    h = c + f * 270 + u * 70 + Z * 130; h = h * max(1, 660 / np.linalg.norm(h)); g_ = W.unit(at(0, 0, 1) + f * 0.6); s2, u2 = hd(w, h, g_, (126, 128, 122), 130, (35, 60, 35), lambda i, d: HEN)
    for m in (-1, 1):
        eye_(w, h + s2 * m * 84 + u2 * 30 + g_ * 78, W.unit(g_ + s2 * m * 0.7), u2, 62, MACHINE)
        for k in range(7):                                                 # with her feet up
            w.part = "leg"; p = c + s * m * 56 - u * (150 + 34 * k) + f * (20 + 14 * k) + Z * 60
            if 490 < np.linalg.norm(p) < 1100:
                w.plate(p, s, u, (44, 90, 32), SOCK)
        for j in range(4):
            for i in range(3):
                w.part = "wing"; p = c + s * m * (198 + 20 * i) + u * (60 - 60 * i) - f * (70 * j - 90)
                if 490 < np.linalg.norm(p) < 1100:
                    w.plate(p, s * m, f, (54, 30, 66), W.BLUE if (i + j) % 3 == 0 else HEN)
    for k in range(4):
        w.part = "comb"; w.plate(h + u2 * (134 + 18 * (k % 2)) + g_ * (40 - 30 * k), s2, u2, (40, 90, 50), SOCK)
    for k in range(3):
        w.part = "beak"; w.plate(h + g_ * (134 + 24 * k) - u2 * 8 * k, u2, g_, (76 - 20 * k, 90, 26), SOCK)
    for r in range(4):
        for i in range(-2, 3):
            w.part = "tail"; p = c - f * (190 + 40 * r) + u * (40 + 34 * r) + s * i * (22 + 9 * r)
            if 490 < np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(u + f * 0.6), W.unit(f - u * 0.6), (34, 34, 48), W.BLUE if r == 3 else HEN)


def wash(w):
    for q in range(6):                                                     # and six eggs
        a = math.radians(190 + 34 * q); R = 640 + 90 * (q % 2); c = at(R * math.cos(a), R * math.sin(a), 140 - 60 * (q % 3)); b = math.radians(50 * q); u = at(math.cos(b), math.sin(b), 0); s = np.cross(u, Z)
        lump(w, c, s, u, Z, (62, 80, 62), 38, 34, lambda i, d: W.BLUE if q % 3 == 0 and abs(d[1]) < 0.3 else HEN, "egg", 34)
    K = [at((620 + 26 * math.sin(k)) * math.cos(math.radians(58 - 11 * k)), (640 + 26 * math.sin(k)) * math.sin(math.radians(58 - 11 * k)), 120 + 20 * math.sin(0.8 * k)) for k in range(9)]
    tube_(w, curve(K, 500, 1000, 24), [(0, 74), (0.6, 74), (0.75, 100), (1, 60)], "sock", 38, 70, lambda t, a, i, q: W.BLUE if i % 4 < 2 else SOCK, Z)
    for q in range(30):
        a = q * W.GOLDEN; R = 520 + 330 * ((q * 0.7549) % 1); c = at(R * math.cos(a), R * math.sin(a), 230 - 40 * (q % 5)); r = 20 + 8 * (q % 3)
        for i in range(6):
            b = i / 6 * math.tau; w.part = "bubble"; w.plate(c + at(r * math.cos(b), r * math.sin(b), 0), Z, at(math.cos(b), math.sin(b), 0), (r * 0.9, 30, 14), SOCK if q % 3 == 0 else W.BLUE)
    b = at(240, -930, 470); h, s = man_(w, b, 200, W.unit(at(-0.2, 0.7, -0.7)), SOCK, W.BLUE, "man")


def build(w):
    hen(w)
    wash(w)
    machine(w)
    B.first(w, "eye", "beak", "comb", "head", "leg", "body", "wing", "tail", "egg", "sock", "catch", "manface", "man", "bubble", "paddle", "door", "drum")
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
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Ladybird", "Space"))]
HIVES = []
