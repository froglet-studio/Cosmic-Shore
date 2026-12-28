"""A pigeon stood on a chess board with the pieces all over, and the core's the king that's gone down.

It thinks it's won. It's walked round.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigeonchess"
SEED = 2140
NAME = "It Has Knocked Them All Over and It Is Walking Up and Down"
DESCRIPTION = "A pigeon in the middle of a chess board in the park, with the pieces all over, and the core's where the king was. There's two men who've played there since 1971. They don't talk. It's Mr Halloran's move. It's been his move since Wednesday. And it's landed. It's took a bishop with its foot. It's had the queen off the edge. And it's walked up and down, with its chest out, and it's gone round twice and bowed. And they've both looked at it. And Mr Halloran's not looked at the pigeon. He's looked at what's left. And he's put his hand out, very slowly, and he's stood one little one back up. And Mr Petrov's put his hat on. And he's said well played. It's the first thing that he's ever said. It was to the pigeon."
SUBJECT = "a pigeon walking about on a chess board and knocking over the pieces"
PARTS = {"nucleus": "Shields", "membrane": "Roots", "cytoplasm": ("Feather", "even"), "sky": "Woodland"}
ORIGIN = {
    "maker": "a living pigeon with its chest out",
    "today": "two men who don't talk",
    "needs": "a park with a table in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PARK, CHESS, PIGEON = W.TEAMS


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



def pigeon(w):
    """with its chest out"""
    def coat(t, a, i, q):
        return W.BLUE if (i % 10 in (0, 1) and t < 0.6) else PIGEON
    P = curve([at(-720, -40, -200), at(-460, 260, -240), at(-60, 520, -200), at(300, 620, -80), at(500, 560, 60)], 600, 900, 19); tube_(w, P, [(0, 90), (0.25, 190), (0.6, 244), (0.85, 214), (1, 130)], "body", 56, 22, coat, Y)
    N = curve([at(440, 620, 0), at(535, 720, 70), at(560, 800, 120)], 620, 1020, 16); tube_(w, N, [(0, 170), (0.5, 122), (1, 90)], "neck", 42, 27, lambda t, a, i, q: W.BLUE if (i + q) % 3 == 0 else PIGEON, Z)
    c = at(590, 830, 180); f = W.unit(at(0.72, -0.24, 0.65)); s, u = hd(w, c, f, (84, 84, 92), 110, (29, 26, 29), lambda i, d: PIGEON); w.part = "beak"
    rd(w, [c + f * (92 + 27 * k) - u * (12 + 5 * k) for k in range(4)], 38, 36, 27, PARK, taper=lambda t: 1.1 - 0.7 * t); lump(w, c + f * 98 + u * 22, s, u, f, (28, 20, 22), 7, 22, lambda i, d: W.BLUE, "cere", 26)
    for m in (-1, 1):
        eye_(w, c + s * m * 80 + u * 14 + f * 18, W.unit(s * m + f * 0.2), u, 38, PARK)
        for r in range(4):                                                 # wings shut, with two dark bars
            for q in range(9 - r):
                t = (q + 0.5 * r) / 9; b = P[int((0.80 - 0.62 * t) * (len(P) - 1))]; d = W.unit(P[int((0.80 - 0.62 * t) * (len(P) - 1)) - 3] - b); up = W.unit(b); o = W.unit(Z * m * 0.95 + up * (0.5 - 0.42 * r)); p = b + o * 262; w.part = "wing"
                if 484 < np.linalg.norm(p) < 1118:
                    w.plate(p, o, d, (74, 26, 78), W.BLUE if q in (5, 7) else PIGEON)
        x = 470 if m > 0 else -560; L = curve([at(x * 0.72, 420, 90), at(x, 120, 200), at(x + 20, -230, 260), at(x + 40, -420, 270)], 520, 1080, 18); tube_(w, L, [(0, 110), (0.35, 52), (1, 38)], "leg", 28, 28, lambda t, a, i, q: PIGEON if t < 0.3 else W.BLUE if i % 3 == 0 else PARK, Z); e = L[-1]
        for a in (-0.7, 0, 0.7, math.pi):
            v = X * math.cos(a) + Z * math.sin(a); w.part = "toe"; rd(w, [e + v * (30 + 40 * k) - Y * 20 for k in range(4 if a < 3 else 2)], 34, 30, 38, lambda k, *_: W.BLUE if k == 3 else PARK)
    for q in range(-2, 3):                                                 # a tail
        for j in range(4):
            d = W.unit(at(-0.82, -0.42, -0.12) + Z * 0.16 * q); p = at(-690, -10, -200) + Z * 50 * q + d * 66 * (j + 0.5); w.part = "tail"
            if np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(at(-0.45, 0.9, 0)), d, (50, 27, 62), W.BLUE if j == 2 else PIGEON)


def piece(w, b, ax, k, kind, C):
    """one of them: ax is which way up it is"""
    g = W.unit(np.cross(ax, Z + X * 0.13)); h = np.cross(ax, g)
    prof = [(0, 1.0), (0.32, 0.8), (0.62, 0.46), (1.0, 0.38), (1.4, 0.42)] + ([(1.85, 0.62), (2.25, 0.62)] if kind == "rook" else [])
    for y, r in prof:
        R = 82 * k * r; n = max(6, int(math.tau * R / 40))
        for i in range(n):
            a = i / n * math.tau; o = g * math.cos(a) + h * math.sin(a); p = b + ax * 100 * k * y + o * R; w.part = "piece"
            if 484 < np.linalg.norm(p) < 1115 and not (kind == "rook" and y > 2 and i % 2):
                w.plate(p, o, ax, (math.tau * R / n * 0.88, 28, 38 * k), W.BLUE if y in (0, 1.4) else C)
    if kind != "rook":
        lump(w, b + ax * 100 * k * 1.9, g, ax, h, (46 * k, 46 * k * (1.7 if kind == "bishop" else 1), 46 * k), 16, 28 * k, lambda i, d: C if i % 3 else W.BLUE, "piece", 28)


def board(w):
    """it's been his move since Wednesday"""
    for i in range(-4, 4):
        for g in range(-4, 4):
            for a in (0, 1):
                for b in (0, 1):
                    p = at(196 * (i + 0.25 + 0.5 * a), -500, 196 * (g + 0.25 + 0.5 * b)); w.part = "board"
                    if 484 < np.linalg.norm(p) < 1108:
                        w.plate(p, Y, X, (92, 13, 92), W.BLUE if (i + g) % 2 else CHESS)
    for q, (x, z, kind, lie) in enumerate(((-700, 480, "rook", 0), (-380, 620, "pawn", 1), (-60, 660, "bishop", 2), (250, 620, "pawn", 0), (640, 590, "rook", 3), (760, -300, "bishop", 0), (-760, -420, "pawn", 0), (380, -640, "rook", 0))):
        if lie:
            ax = W.unit(at(math.cos(2.1 * q), 0.06, math.sin(2.1 * q) * 0.6)); piece(w, at(x, -420, z), ax, 0.95, kind, CHESS)
        else:
            piece(w, at(x, -470, z), Y, 1.05, kind, CHESS)
    ax = W.unit(at(0.86, 0.34, 0.38)); g = W.unit(np.cross(ax, Y)); h = np.cross(ax, g)          # and the king's gone down
    for x0, R in ((-480, 330), (-420, 300), (440, 270), (500, 330)):
        for i in range(24):
            a = i / 24 * math.tau; o = g * math.cos(a) + h * math.sin(a); p = ax * x0 + o * R; w.part = "king"
            if 484 < np.linalg.norm(p) < 1115:
                w.plate(p, o, ax, (math.tau * R / 24 * 0.88, 28, 54), W.BLUE if abs(x0) == 500 or i % 4 == 0 else CHESS)


def park(w):
    man_(w, at(-900, -480, -170), 400, W.unit(at(0.9, 0.3, 0.3)), PARK, W.BLUE, "halloran"); man_(w, at(900, -480, 170), 400, W.unit(at(-0.9, 0.3, 0.2)), PARK, W.BLUE, "petrov")
    for r in range(5):                                                     # a table with one leg
        R = 230 + 40 * max(0, r - 2); n = 18
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "table"; w.plate(o * R + Y * (-580 - 92 * r), o, Y, (math.tau * R / n * 0.88, 30, 84), W.BLUE if r == 0 else PARK)
    for i in range(48):
        a = i / 48 * math.tau; k = 830 / max(abs(math.cos(a)), abs(math.sin(a))); o = at(math.cos(a), 0, math.sin(a)); p = o * min(k, 960) - Y * 520; w.part = "table"
        if np.linalg.norm(p) < 1108:
            w.plate(p, Y, o, (100, 40, 50), W.BLUE if i % 6 == 0 else PARK)


def build(w):
    pigeon(w)
    big_(w, at(590, 830, 180), 1.10, "head", "eye", "beak", "cere")
    board(w)
    park(w)
    B.first(w, "eye", "cere", "beak", "head", "neck", "toe", "wing", "leg", "body", "tail", "king", "piece", "halloranface", "halloran", "petrovface", "petrov", "table", "board")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 360, 1450).tolist(), "target": at(20, 120, 0).tolist(), "fov": 84},
    "side": {"pos": at(-960, 460, 980).tolist(), "target": at(0, 60, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Mouse", "Time"), ("Squirrel", "Charge"), ("Bee", "Space"))]
HIVES = []
