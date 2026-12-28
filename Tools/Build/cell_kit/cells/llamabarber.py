"""A llama in a barber's chair with the sheet round it, and the core's in its lap, and he's stood on a box.

It's just having a tidy up.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "llamabarber"
SEED = 2100
NAME = "It Is Not Going Anywhere Nice, It Just Wants to See"
DESCRIPTION = "A llama sat in a barber's chair with a sheet round its neck, and the core's in its lap. It's come in and it's sat down. There were two people before it, and they've said no, go on. And he's put the sheet on it. It took two sheets. And he's got the comb, and he's stood on a box, and he's said, what are we doing. And it's got a fringe down to there. It's not seen anything since March. And he's done the one side. And there's an eye. It's a lovely eye, it's got lashes on it like a yard brush. And it's looked in the mirror, and it's not said a word. And he's said, going anywhere nice. And it's spat."
SUBJECT = "A llama having its fringe cut in a barber's chair"
PARTS = {"nucleus": "SeedHead", "membrane": "Geese", "cytoplasm": ("Barb", "even"), "sky": "Window"}
ORIGIN = {
    "maker": "a living llama with one eye out",
    "today": "a barber on a box, and two who said go on",
    "needs": "a barber's shop on a corner",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CHAIR, SHEET, LLAMA = W.TEAMS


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



def llama(w):
    N = curve([at(0, 400, -330), at(0, 560, -230), at(0, 670, -110), at(10, 740, -30)], 520, 960, 16); tube_(w, N, [(0, 190), (0.4, 136), (1, 108)], "neck", 44, 16, lambda t, a, i, q: W.BLUE if (i + 2 * q) % 9 == 0 else LLAMA, Z)
    c = at(20, 815, 50); f = W.unit(at(-0.74, -0.16, 0.65)); s, u = hd(w, c, f, (106, 108, 114), 140, (32, 28, 32), lambda i, d: LLAMA); snout_(w, c, s, u, f, 74, 4, 5, 100, 24, 26, lambda g, i: W.BLUE if g > 2 else LLAMA); lump(w, c + f * 218 - u * 38, s, u, f, (56, 40, 26), 16, 26, lambda i, d: CHAIR if abs(d[0]) > 0.6 else W.BLUE, "nose", 24)
    for m in (-1, 1):
        w.part = "ear"; rd(w, [p for p in [c + s * m * (72 + 6 * k - 3 * k * k) + u * (96 + 34 * k) for k in range(4)] if np.linalg.norm(p) < 1140], 48, 32, 35, lambda k, *_: W.BLUE if k in (1, 2) else LLAMA, normal=W.unit(f + s * m * 0.3), taper=lambda t: 1.2 - 0.8 * t)
    e = c + s * 88 + u * 14 + f * 62; eye_(w, e, W.unit(s + f * 0.8), u, 58, CHAIR)                                      # there's an eye
    for k in range(5):
        w.part = "lash"; rd(w, [e + u * (36 + 14 * j) + W.unit(s + f * 0.8) * (16 + 12 * j) + W.unit(f - s * 0.8) * 13 * (k - 2) for j in range(2)], 11, 20, 18, CHAIR)
    for k in range(7):                                                     # and there's the other side
        w.part = "fringe"; o = -s * (14 + 17 * k) + f * (112 - 11 * k); rd(w, [c + o + u * (96 - 30 * j) + f * 8 * j for j in range(6)], 19, 28, 29, lambda j, *_, k=k: W.BLUE if (j + k) % 4 == 0 else LLAMA)
    for m in (-1, 1):                                                      # and its feet on the bar
        L = curve([at(190 * m, -420, 200), at(210 * m, -520, 390), at(200 * m, -700, 440)], 500, 1060, 16); tube_(w, L, [(0, 92), (0.6, 62), (1, 56)], "leg", 36, 18, lambda t, a, i, q: CHAIR if t > 0.84 else LLAMA, Z)


def sheet(w):
    """it took two"""
    for r in range(9):
        t = r / 8; y = 610 - 860 * t; R0 = 150 + 540 * t ** 0.62; n = max(14, int(math.tau * R0 / 92))
        for i in range(n):
            a = i / n * math.tau; R = R0 + 26 * t * math.cos(9 * a); o = at(math.cos(a), 0, math.sin(a)); z0 = -230 * (1 - t) ** 1.2; p = o * R + Y * y + Z * z0; w.part = "sheet"
            if np.linalg.norm(p) < 492 or np.linalg.norm(p) > 1110 or r > 1 and abs(a - math.pi / 2) < 0.30 + 0.34 * t:
                continue
            w.plate(p, W.unit(o + Y * 0.45), W.unit(Y - o * 0.5), (math.tau * R / n * 0.88, 20, 106), W.BLUE if r == 0 or i % 6 == 0 else SHEET)


def chair(w):
    for i in range(-3, 4):
        for j in range(8):
            p = at(104 * i, 520 - 118 * j, -640 + 8 * j); w.part = "backrest"
            if 520 < np.linalg.norm(p) < 1110:
                w.plate(p, Z, Y, (96, 40, 108), W.BLUE if abs(i) == 3 or j % 3 == 0 else CHAIR)
    for m in (-1, 1):
        w.part = "armrest"; rd(w, [at(780 * m, -180, -330 + 78 * k) for k in range(10)], 104, 54, 74, lambda k, *_: W.BLUE if k in (0, 9) else CHAIR, normal=Y)
        w.part = "armpost"; rd(w, [at(780 * m, -240 - 50 * k, 60) for k in range(5)], 60, 60, 48, CHAIR)
    for r in range(5):
        n = 12; R = 92 if r < 4 else 210
        for i in range(n * (1 if r < 4 else 2)):
            a = i / (n * (1 if r < 4 else 2)) * math.tau; w.part = "post"; w.plate(at(R * math.cos(a), -590 - 92 * r, -80 + R * math.sin(a)), at(math.cos(a), 0, math.sin(a)), Y, (44, 28, 84), W.BLUE if r == 2 else CHAIR)
    w.part = "bar"; rd(w, [at(-340 + 76 * k, -770, 470) for k in range(10)], 96, 40, 72, lambda k, *_: W.BLUE if k % 3 == 0 else CHAIR, normal=Y)


def shop(w):
    f = W.unit(at(0.85, 0.35, 0.4)); man_(w, at(-690, -40, 100), 420, f, SHEET, W.BLUE, "him")                                 # and he's stood on a box
    for h in range(3):
        for i in range(-2, 3):
            w.part = "crate"; w.plate(at(-700 + 66 * i, -110 - 70 * h, 190), Z, Y, (58, 30, 62), W.BLUE if h == 1 else LLAMA)
    for m in (-1, 1):
        A = [at(-590 + 58 * k, 300 + 62 * k, 170 + 90 * m - 9 * k * m) for k in range(7)]; w.part = "sleeve"; rd(w, A, 52, 48, 84, lambda k, *_: W.BLUE if k > 5 else SHEET); q = A[-1]; w.part = "scissor"
        for e in (-1, 1):
            rd(w, [q + W.unit(at(0.9, 0.35 + 0.22 * e, 0)) * (40 + 32 * k) for k in range(4)] if m > 0 else [q + at(36 * k, 24 * e, 0) for k in range(4)], 22, 28, 31, CHAIR)
    for i in range(34):                                                    # that's off since March
        a = i * W.GOLDEN; R = 380 + 430 * ((i * 0.7549) % 1); p = at(R * math.cos(a), -800 + 20 * (i % 3), R * math.sin(a)); w.part = "snip"
        if 600 < np.linalg.norm(p) < 1105:
            for j in range(3):
                w.plate(p + at(30 * math.cos(2.1 * j + i), 16 * j, 30 * math.sin(2.1 * j + i)), W.unit(at(0.3 * math.sin(i), 1, 0.3 * math.cos(j))), at(math.cos(i + j), 0, math.sin(i + j)), (28, 24, 60), W.BLUE if j == 2 else LLAMA)
    for m in (0, 1):                                                       # no, go on
        man_(w, at(840, -560 + 0 * m, -200 + 330 * m), 330, W.unit(at(-0.8, 0.3, 0.4)), CHAIR if m else SHEET, W.BLUE, "wait%d" % m)
    floor_(w, -870, SHEET, "lino", 660, 8)


def build(w):
    llama(w)
    sheet(w)
    chair(w)
    shop(w)
    big_(w, at(20, 815, 50), 1.42, "head", "eye", "muzzle", "nose", "ear", "lash", "fringe")
    B.first(w, "eye", "lash", "fringe", "nose", "muzzle", "ear", "head", "neck", "scissor", "sleeve", "himface", "him", "sheet", "leg", "crate", "armrest", "armpost", "backrest", "bar", "post", "wait0face", "wait1face", "wait0", "wait1", "snip", "lino")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 680, 1380).tolist(), "target": at(20, 360, 20).tolist(), "fov": 80},
    "him": {"pos": at(-820, 120, 1200).tolist(), "target": at(-120, 60, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
