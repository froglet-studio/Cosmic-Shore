"""A bull stood over a railway line with a train waiting, and the core's under it.

They've put the whistle on. It's put its head up to see if that was for it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bullrailway"
SEED = 2150
NAME = "They Have Tried the Whistle and It Rather Liked It"
DESCRIPTION = "A bull stood on the line, over the core, with the 10.42 stopped under its chin. It isn't doing anything. It's just where it is. The driver's blown the whistle, and the bull's put its head on one side, and it's done one back. And that's been going on for a bit. The guard has got down with a flag. He's got the red one and he's got the green one. And he's had a think, and he's put them both behind his back. There's a lady in the front coach that grew up on a farm, and she says he only wants his nose scratching. And nobody's looked at her. So she's got down, in her good shoes, and she's scratched it. And he's walked her all the way to the gate. She missed the train. He's stood with her till the next one."
SUBJECT = "a bull standing on a railway line holding up a train"
PARTS = {"nucleus": "Orrery", "membrane": "Fronds", "cytoplasm": ("Bee", "even"), "sky": "Foothills"}
ORIGIN = {
    "maker": "a living bull that's just where it is",
    "today": "a guard with both flags behind his back",
    "needs": "a line across a farm",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LINE, TRAIN, BULL = W.TEAMS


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



def bull(w):
    """it's put its head on one side"""
    cw = lambda t, a, i, q: W.BLUE if i % 9 == 0 else BULL
    P = curve([at(-540, 400, -170), at(-240, 500, -150), at(80, 550, -120), at(330, 590, -60), at(470, 540, 10)], 560, 900, 19); tube_(w, P, [(0, 150), (0.4, 176), (0.75, 236), (1, 190)], "body", 54, 14, cw, Y)
    N = curve([at(470, 520, 60), at(570, 500, 180), at(610, 480, 260)], 560, 1000, 18); tube_(w, N, [(0, 190), (1, 130)], "neck", 44, 24, cw, Z)
    c = at(620, 440, 360); f = W.unit(at(0.10, -0.34, 0.93)); s, u = hd(w, c, f, (124, 118, 122), 170, (33, 28, 33), lambda i, d: BULL); r = math.radians(12); s, u = s * math.cos(r) + u * math.sin(r), u * math.cos(r) - s * math.sin(r)
    snout_(w, c, s, u, f, 92, 2, 4, 112, 28, 24, lambda g, i: W.BLUE if g > 2 else BULL); e = c + f * 224 - u * 86
    ro_(w, "ring", e - u * 56 + f * 24, f, u, 44, 11, 22, 28, lambda i: LINE)
    for m in (-1, 1):
        lump(w, e + s * m * 38 + u * 12 + f * 10, s, u, f, (20, 17, 14), 4, 24, lambda i, d: LINE, "nostril", 28)
        eye_(w, c + s * m * 96 + u * 26 + f * 70, W.unit(s * m + f * 0.8), u, 42, LINE); w.part = "ear"; rd(w, [c + s * m * (130 + 38 * k) + u * (30 - 14 * k) - f * 20 for k in range(4)], 62, 30, 38, BULL, taper=lambda t: 1.15 - 0.6 * t, normal=f)
        w.part = "horn"; rd(w, curve([c + s * m * 90 + u * 96, c + s * m * 200 + u * 130, c + s * m * 280 + u * 200, c + s * m * 290 + u * 310], 500, 1120, 34), 52, 46, 33, W.BLUE, taper=lambda t: 1.2 - 0.8 * t)
        for x in (-540, 470):
            z = 140 * m - 50; L = curve([at(x * 0.94, 380, z), at(x * 1.06, 60, z * 1.2), at(x * 1.04, -200, z * 1.2), at(x * 1.06, -440, z * 1.2)], 505, 1060, 19); tube_(w, L, [(0, 136), (0.4, 80), (0.85, 52), (1, 66)], "leg", 38, 22, lambda t, a, i, q: LINE if t > 0.93 else cw(t, a, i, q), Z)
    for i in range(26):                                                    # curls between the horns
        d = W.unit(u * (0.9 + 0.3 * math.sin(3 * i)) + s * (((i * 0.618) % 1) * 1.5 - 0.75) + f * (((i * 0.7549) % 1) * 0.9)); w.part = "curl"; w.plate(c + d * 146, d, s, (34, 38, 30), W.BLUE if i % 3 == 0 else BULL)
    T = curve([at(-690, 440, -170), at(-770, 300, -160), at(-790, 40, -140), at(-770, -130, -130)], 560, 1050, 20); tube_(w, T, [(0, 36), (0.7, 26), (0.85, 52), (1, 30)], "tail", 28, 27, lambda t, a, i, q: W.BLUE if t > 0.75 else BULL, Z)


def line(w):
    """it's stopped, under its chin"""
    for i in range(64):                                                    # sleepers, right round
        a = i / 64 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "sleeper"; w.plate(o * 790 - Y * 600, Y, o, (48, 26, 300), W.BLUE if i % 4 == 0 else LINE)
    for R in (710, 870):
        n = int(math.tau * R / 66)
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "rail"; w.plate(o * R - Y * 560, Y, np.cross(Y, o), (28, 40, 60), W.BLUE)
    for q in range(4):                                                     # an engine and three coaches
        a = math.radians(66 - 33 * q) if q else math.radians(70); o = at(math.cos(a), 0, math.sin(a)); d = W.unit(np.cross(o, Y)) * -1; b = o * 790 - Y * 420; g = np.cross(Y, d)
        if q == 0:
            for k in range(6):
                for i in range(16):
                    h = i / 16 * math.tau; n = Y * math.cos(h) + g * math.sin(h); w.part = "engine"; w.plate(b + d * (-150 + 58 * k) + n * 96, n, d, (34, 26, 52), W.BLUE if k == 5 or k == 2 else TRAIN)
            for i in range(9):
                h = i * W.GOLDEN; R = 78 * math.sqrt((i + 0.5) / 9); w.part = "engine"; w.plate(b + d * 172 + (Y * math.cos(h) + g * math.sin(h)) * R, d, Y, (40, 28, 40), W.BLUE if i == 0 else TRAIN)
            w.part = "funnel"; rd(w, [b + d * 90 + Y * (110 + 34 * k) for k in range(4)], 66, 66, 32, TRAIN, taper=lambda t: 0.8 + 0.5 * t)
            for k in range(3):
                lump(w, b + d * (70 - 60 * k) + Y * (300 + 66 * k), X, Y, Z, (30 + 10 * k,) * 3, 12 + 4 * k, 26, lambda i, e: W.BLUE, "steam", 24)
        else:
            for m in (-1, 1):
                for k in range(-3, 4):
                    for j in range(3):
                        w.part = "coach"; w.plate(b + g * 88 * m + d * 52 * k + Y * (-60 + 62 * j), g * m, Y, (47, 26, 56), W.BLUE if j == 1 and k % 2 == 0 else TRAIN)
            for k in range(-3, 4):
                for j in (-1, 0, 1):
                    w.part = "coach"; w.plate(b + d * 52 * k + g * 60 * j + Y * (122 - 16 * abs(j)), W.unit(Y + g * 0.4 * j), d, (56, 24, 47), W.BLUE if k == 0 else TRAIN)
        for m in (-1, 1):
            for k in (-1.4, 0, 1.4):
                ro_(w, "wheel", b + g * 98 * m + d * 78 * k - Y * 96, g, Y, 34, 8, 25, 26, lambda i: W.BLUE if i % 2 else LINE)


def field(w):
    floor_(w, -700, LINE, "field", 860, 10)
    man_(w, at(-560, -600, 640), 330, W.unit(at(0.8, 0.3, -0.3)), TRAIN, W.BLUE, "guard")
    for m, C in ((-1, TRAIN), (1, W.BLUE)):
        w.part = "flag"; rd(w, [at(-560 - 50 - 12 * k, -470 + 40 * k, 600 + 30 * m) for k in range(5)], 22, 24, 40, W.BLUE); w.plate(at(-650, -250, 600 + 34 * m), Z, Y, (80, 24, 60), C)
    man_(w, at(900, -600, -240), 320, W.unit(at(-0.8, 0.5, 0.3)), TRAIN, W.BLUE, "lady")


def build(w):
    bull(w)
    big_(w, at(620, 440, 360), 1.15, "head", "eye", "ear", "muzzle", "horn", "nostril", "ring", "curl")
    line(w)
    field(w)
    B.first(w, "eye", "nostril", "ring", "muzzle", "horn", "ear", "head", "curl", "neck", "leg", "body", "tail", "funnel", "wheel", "engine", "coach", "steam", "guardface", "guard", "flag", "ladyface", "lady", "rail", "sleeper", "field")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 160, 1470).tolist(), "target": at(40, 60, 0).tolist(), "fov": 84},
    "side": {"pos": at(1040, 140, 960).tolist(), "target": at(80, 40, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Hare", "Space"))]
HIVES = []
