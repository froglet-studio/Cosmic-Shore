"""A cat sitting on a printer, and something's coming out of it, and the core's what it's warm for.

It's had page two.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "printercat"
SEED = 2068
NAME = "There Is Somebody in There and They Want to Come Out"
DESCRIPTION = "A cat sitting on a printer, over the core. It's warm. That's why it's on there, it's nothing to do with the printer. And then there's a noise. There's something in there. It's gone rrr, and it's gone tick tick tick. And there's a bit of white come out. And it's put a foot on it, very quick. And it's gone back in. No, it hasn't, there's more. There's a lot more, and it's got it by the corner now and it's pulling. It's somebody's holiday insurance. And it's jammed. And she's shouted from downstairs has it come out. And it's got both feet in the paper tray. It's in up to the shoulder. It'll have them out of there."
SUBJECT = "A house cat on a computer printer attacking the paper as it comes out."
PARTS = {"nucleus": "Thatwasout", "membrane": "Chimneypots", "cytoplasm": ("Splinter", "even"), "sky": "Hearth"}
ORIGIN = {
    "maker": "a living cat, on a warm printer",
    "today": "forty-one pages of somebody's insurance",
    "needs": "a back bedroom with a desk in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PRINTER, PAPER, CAT = W.TEAMS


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



def cat(w):
    B_ = curve([at(0, 470, -360), at(0, 250, -560), at(40, -40, -650), at(60, -260, -560)], 580, 940, 19); tube_(w, B_, [(0, 170), (0.5, 250), (1, 260)], "body", 54, 15, fur(CAT, 7), X)
    c = at(0, 650, 60); f = W.unit(at(0.10, -0.42, 0.90)); s, u = hd(w, c, f, (190, 158, 150), 270, (39, 29, 39), lambda i, d: W.BLUE if abs(d[0]) < 0.13 and d[1] > 0.3 or abs(abs(d[0]) - 0.42) < 0.08 and d[1] > 0.45 else CAT)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * 28 + f * 124, W.unit(f + s * m * 0.35), u, 58, PRINTER); lump(w, c + s * m * 42 - u * 50 + f * 134, s, u, f, (56, 44, 40), 22, 28, lambda i, d: W.BLUE, "cheek", 26)
        for k in range(5):
            w.part = "ear"; w.plate(c + s * m * (108 + 9 * k) + u * (132 + 33 * k) + f * 6, f, u, (118 - 23 * k, 40, 31), W.BLUE if k == 4 else CAT)
        for g in range(3):
            o = W.unit(s * m + u * (0.26 - 0.26 * g) + f * 0.2); w.part = "whisker"; rd(w, [c + s * m * 84 - u * (44 + 10 * g) + f * 140 + o * (30 + 36 * j) for j in range(5)], 13, 13, 33, W.BLUE)
    w.part = "nose"; w.plate(c - u * 14 + f * 190, f, u, (46, 26, 30), PRINTER)
    for K, sx in (([at(230, 440, -200), at(500, 280, -80), at(580, 0, 40), at(520, -250, 240)], 1), ([at(-230, 440, -200), at(-540, 300, 0), at(-560, 60, 300), at(-330, -190, 520)], -1)):   # very quick
        A = curve(K, 545, 960, 17); tube_(w, A, [(0, 116), (0.6, 74), (0.86, 66), (1, 84)], "leg", 40, 15, lambda t, a, i, q: W.BLUE if t > 0.88 or i % 8 == 7 else CAT, Z)
        d = W.unit(A[-1] - A[-3])
        for g in range(-1, 2):
            lump(w, A[-1] + d * 40 + X * 50 * g, X, Y, Z, (32, 34, 36), 9, 28, lambda i, k: W.BLUE, "toe", 26)
    T = curve([at(260, -150, -560), at(620, -130, -480), at(860, 60, -350), at(870, 330, -260), at(740, 470, -230)], 600, 1060, 18); tube_(w, T, [(0, 66), (0.8, 52), (1, 34)], "tail", 34, 18, lambda t, a, i, q: W.BLUE if i % 6 == 5 else CAT, Z)


def printer(w):
    """it's nothing to do with the printer"""
    def wall(n0, u0, R, x0, x1, y0, y1, tag):
        a = np.cross(u0, n0); nx = max(1, round((x1 - x0) / 92)); ny = max(1, round((y1 - y0) / 78)); w.part = tag
        for i in range(nx):
            for j in range(ny):
                p = n0 * R + a * (x0 + (i + 0.5) * (x1 - x0) / nx) + u0 * (y0 + (j + 0.5) * (y1 - y0) / ny)
                if 470 < np.linalg.norm(p) < 1110:
                    w.plate(p, n0, a, ((y1 - y0) / ny * 0.9, 16, (x1 - x0) / nx * 0.9), W.BLUE if j == ny - 1 or (i * 5 + j * 3) % 17 == 0 else PRINTER)
    wall(Z, Y, 470, -720, 720, -640, -470, "front"); wall(-Z, Y, 470, -720, 720, -640, -300, "back")
    for m in (-1, 1):
        wall(X * m, Y, 740, -470, 470, -640, -300, "side"); wall(Y, X * m, -300, -450, 450, 440, 730, "top")
    for k in range(8):                                                     # it's warm
        w.part = "light"; w.plate(at(640, -272, 380 - 40 * k), Y, Z, (44, 60, 26), CAT if k < 3 else W.BLUE)
    for i in range(9):
        w.part = "button"; w.plate(at(-560 - 46 * (i % 3), -262, 300 - 60 * (i // 3)), Y, Z, (34, 40, 40), PAPER if i % 2 else W.BLUE)


def paper(w):
    """somebody's holiday insurance"""
    L = [at(0, -430 - 0.00042 * (k * 44) ** 2 + 26 * math.sin(k * 0.9), 500 + 44 * k) for k in range(13)]
    for k, p in enumerate(L):
        for j in range(-5, 6):
            q = p + X * 62 * j; w.part = "page"
            if np.linalg.norm(q) < 1130:
                w.plate(q, W.unit(at(0, 1, 0.3 * math.cos(k * 0.9))), Z, (56, 14, 39), W.BLUE if k % 3 == 1 and abs(j) < 4 and (j * 3 + k) % 7 else PAPER)
    for q, (cx, cy, cz, tl) in enumerate(((760, 330, 330, 0.5), (-800, 260, 260, -0.4), (560, 860, -200, 0.9), (-560, 840, -240, -0.8), (-840, -120, 420, 0.3), (850, -60, 460, -0.6))):  # it's had page two
        c = at(cx, cy, cz); n = W.unit(at(-0.3 * math.copysign(1, cx), 0.2 * tl, 1)); a = W.unit(np.cross(W.unit(at(tl, 1, 0)), n)); b = np.cross(n, a); w.part = "sheet"
        for i in range(-2, 3):
            for j in range(-3, 4):
                p = c + a * 48 * i + b * 48 * j + n * 0.004 * (48 * i) ** 2
                if np.linalg.norm(p) < 1130:
                    w.plate(p, n, b, (43, 24, 43), W.BLUE if j % 2 and abs(i) < 2 else PAPER)
    for q in range(4):
        w.part = "tray"; rd(w, [at(x, -560 - 26 * q, -640 - 60 * q) for x in range(-420, 421, 70)], 120, 24, 66, lambda k, *_: PAPER)


def build(w):
    cat(w)
    printer(w)
    paper(w)
    big_(w, at(0, 650, 60), 1.0, "head")
    B.first(w, "eye", "nose", "whisker", "cheek", "ear", "head", "toe", "leg", "tail", "body", "light", "button", "page", "sheet", "front", "top", "side", "back")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-280, 520, 1420).tolist(), "target": at(0, 260, 60).tolist(), "fov": 76},
    "pages": {"pos": at(420, -80, 1440).tolist(), "target": at(0, -160, 200).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Bee", "Charge"), ("Swallow", "Space"))]
HIVES = []
