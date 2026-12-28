"""A camel at a petrol station having the water, and the core's the dial on the pump.

It says thank you when it's finished. It takes a while.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "camelpetrol"
SEED = 2158
NAME = "It Has Had a Hundred Litres and It Is Still Thinking"
DESCRIPTION = "A camel stood on the forecourt over the core, with the water hose in its mouth, and the core's the dial. It's come out of the desert. It's not had a drink since the ninth. And there's a man with it, and he's gone in to pay, and he's looking at the magazines. It does a hundred litres in ten minutes, a camel. You can see it going down the neck. And there's a queue. There's a man in a sports car that's put his hand on the horn, and the camel's looked at him with its mouth full. He's took his hand off. And it's gone clunk. And they've both looked at the dial, the camel and the lad, and it wants it to be a round number. So it's had a bit more. It's gone one over. They always do. It'll be at it again on the thirtieth."
SUBJECT = "a camel drinking from a hose at a petrol station"
PARTS = {"nucleus": "Moire", "membrane": "Geese", "cytoplasm": ("Drop", "even"), "sky": "Oasis"}
ORIGIN = {
    "maker": "a living camel that's not had a drink since the ninth",
    "today": "a man looking at the magazines",
    "needs": "a petrol station on the edge of a desert",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, PUMP, CAMEL = W.TEAMS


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



def camel(w):
    """you can see it going down the neck"""
    cw = lambda t, a, i, q: W.BLUE if i % 9 == 0 else CAMEL
    P = curve([at(-540, 470, -120), at(-380, 560, -120), at(-90, 620, -110), at(230, 570, -80), at(400, 480, -30)], 570, 900, 19); tube_(w, P, [(0, 128), (0.25, 160), (0.45, 188), (0.7, 176), (1, 140)], "body", 48, 18, cw, Y)
    for r in range(6):                                                     # the hump, it was nearly flat
        R = 205 * math.sqrt(1 - (r / 6.2) ** 2); n = max(6, int(math.tau * R / 48))
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "hump"; p = at(-80, 710, -110) + at(o @ X * R * 1.2, 40 * r, o @ Z * R * 0.8)
            if 484 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(o + Y * 0.25 * r), Y, (math.tau * R / n * 0.95, 24, 46), W.BLUE if r == 5 or (i + r) % 6 == 0 else CAMEL)
    N = curve([at(400, 460, 0), at(560, 300, 130), at(720, 310, 230), at(760, 520, 250), at(700, 640, 270)], 540, 1040, 18); tube_(w, N, [(0, 136), (0.4, 92), (1, 72)], "neck", 38, 25, lambda t, a, i, q: W.BLUE if i % 5 == 0 else CAMEL, Z)
    c = at(680, 660, 360); f = W.unit(at(0.06, -0.22, 0.97)); s, u = hd(w, c, f, (100, 98, 110), 130, (31, 27, 31), lambda i, d: CAMEL); snout_(w, c, s, u, f, 74, 0, 5, 100, 27, 9, lambda g, i: W.BLUE if g > 2 else CAMEL); e = c + f * 230 - u * 40
    for m in (-1, 1):
        w.part = "nostril"; w.plate(e + s * m * 26 + u * 30 + f * 10, f, W.unit(u + s * m * 0.7), (20, 30, 40), SAND)
        eye_(w, c + s * m * 82 + u * 30 + f * 50, W.unit(s * m + f * 0.8), u, 48, SAND)
        for g in range(4):
            w.part = "lash"; rd(w, [c + s * m * (98 + 14 * k) + u * (62 + 7 * k) + f * (40 + 18 * g + 6 * k) for k in range(3)], 12, 16, 17, W.BLUE)
        w.part = "ear"; rd(w, [c + s * m * (74 + 20 * k) + u * (90 + 14 * k) - f * 40 for k in range(4)], 42, 30, 26, lambda k, *_: W.BLUE if k == 3 else CAMEL, taper=lambda t: 1.1 - 0.5 * t)
        for x in (-500, 420):
            z = 120 * m - 40; L = curve([at(x * 0.95, 380, z), at(x * 1.14, 60, z * 1.3), at(x * 1.10, -180, z * 1.4), at(x * 1.14, -500, z * 1.4)], 508, 1060, 19); tube_(w, L, [(0, 110), (0.3, 62), (0.5, 66), (0.8, 42), (1, 60)], "leg", 34, 26, cw, Z); lump(w, L[-1] + at(8, -26, 10), X, Y, Z, (70, 28, 70), 14, 36, lambda i, d: W.BLUE, "foot", 28)
    w.part = "rope"; rd(w, curve([at(-640, 470, -120), at(-710, 330, -120), at(-720, 180, -110)], 560, 1000, 32), 34, 32, 31, lambda k, *_: W.BLUE if k > 6 else CAMEL)
    H = curve([e - u * 34 + f * 20, e - u * 120 + f * 90, at(640, 260, 640), at(380, 40, 760), at(0, -330, 820), at(-420, -360, 700), at(-760, -240, 440)], 560, 1085, 32); w.part = "hose"; rd(w, H, 34, 34, 31, lambda k, *_: W.BLUE if k % 5 == 0 else PUMP)
    w.part = "nozzle"; rd(w, [e - u * (30 + 28 * k) + f * (12 + 18 * k) for k in range(3)], 58, 52, 30, PUMP)


def dial(w):
    """it wants it to be a round number"""
    for r, (R, n) in enumerate(((452, 44), (500, 48))):
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "dial"
            w.plate(o * R + Z * (170 if r == 0 else 130), W.unit(Z + o * 0.2), o, (math.tau * R / n * 0.88, 40, 42), W.BLUE if (r == 0 and i % 4 == 0) or r == 1 and i % 12 == 0 else PUMP)
    for i in range(12):
        a = (i + 0.5) / 12 * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "tick"; w.plate(o * 466 + Z * 222, Z, o, (24, 28, 62), W.BLUE)


def station(w):
    """there's a queue"""
    floor_(w, -600, SAND, "forecourt", 940, 14)
    b = at(-800, -560, 380)                                                # the pump, with the hose coming off it
    for j in range(8):
        for n, v, h in ((X, Z, 66), (-X, Z, 66), (Z, X, 92), (-Z, X, 92)):
            for g in (-1, 0, 1):
                w.part = "pump"; w.plate(b + n * (94 if abs(n @ X) > 0.5 else 68) + v * h * 0.66 * g + Y * (30 + 62 * j), n, Y, (h * 0.6, 34, 56), W.BLUE if j in (5, 6) and abs(n @ Z) > 0.5 else PUMP)
    lump(w, b + Y * 570, X, Y, Z, (76, 76, 40), 40, 34, lambda i, d: W.BLUE if i % 2 else PUMP, "globe", 28)
    for q, (x, z, d) in enumerate(((760, 420, 0.5), (500, 740, 0.9), (60, 890, 1.2))):                  # a sports car, and two more
        o = W.unit(at(math.cos(d + 1.2), 0, -math.sin(d + 1.2) * 0.6)); g = np.cross(Y, o); c = at(x, -520, z)
        for i in range(-3, 4):
            top = 40 if abs(i) == 3 else 58 if abs(i) == 2 else 112
            for m in (-1, 1):
                w.part = "car"; w.plate(c + o * 46 * i + g * 66 * m + Y * 2, g * m, Y, (42, 30, 62), PUMP)
                if abs(i) < 2:
                    w.plate(c + o * 46 * i + g * 54 * m + Y * 66, W.unit(g * m + Y * 0.4), Y, (42, 28, 52), W.BLUE)
            w.part = "car"; w.plate(c + o * 46 * i + Y * top * 0.9, W.unit(Y + o * 0.25 * i), o, (108, 28, 44), W.BLUE if q == 0 and i == 0 else PUMP)
        for m in (-1, 1):
            for i in (-2, 2):
                ro_(w, "wheel", c + o * 46 * i + g * 86 * m - Y * 34, g, Y, 26, 7, 22, 26, lambda k: W.BLUE)
    man_(w, at(-560, -580, -640), 380, W.unit(at(0.4, 0.2, 0.8)), SAND, W.BLUE, "lad")


def build(w):
    camel(w)
    big_(w, at(680, 660, 360), 1.12, "head", "eye", "ear", "muzzle", "nostril", "lash")
    dial(w)
    station(w)
    B.first(w, "eye", "nostril", "lash", "nozzle", "hose", "muzzle", "ear", "head", "neck", "tick", "foot", "leg", "hump", "body", "rope", "dial", "globe", "pump", "wheel", "car", "ladface", "lad", "forecourt")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(140, 180, 1470).tolist(), "target": at(40, 80, 0).tolist(), "fov": 84},
    "pump": {"pos": at(-1000, 160, 980).tolist(), "target": at(-40, 40, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Beetle", "Time"), ("Swallow", "Charge"), ("Mouse", "Space"))]
HIVES = []
