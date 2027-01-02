"""A moose on a pair of skis going over the core, and the chair lift going back up without anybody in it.

It's got one front one and one back one. That's how it was explained.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mooseskis"
SEED = 2172
NAME = "It Was Told to Bend Its Knees and It Has Got Eight"
DESCRIPTION = "A moose going down a ski slope with the core between its legs, on somebody's skis. They'd left them stuck up in the snow outside the café. It'd gone to eat them. And it's put a foot on one, and it's put a foot on the other, and the café's gone. It's leaned a bit and it went round. It's leaned the other way. It turns out it's got a gift. There's a class of eleven little ones all in a line, in bibs, with their arms out, and it's gone straight past the front of them, and the teacher's said, like that. And it's come to the bottom, and there's a man with a stopwatch. It's took nine seconds off. They've looked in the rules, and it doesn't say. It's stood there with a medal on and a flat hat of snow. It only knows how to go down. It's got the bus back up."
SUBJECT = "a moose skiing downhill on a pair of skis past a ski school class"
PARTS = {"nucleus": "Bismuth", "membrane": "Roots", "cytoplasm": ("Snowflake", "even"), "sky": "Sierra"}
ORIGIN = {
    "maker": "a living moose that's got a gift",
    "today": "a teacher with eleven little ones",
    "needs": "a hill with a café at the top of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, SKIS, MOOSE = W.TEAMS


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



def moose(w):
    """it's leaned a bit and it went round"""
    cw = lambda t, a, i, q: W.BLUE if i % 9 == 0 else MOOSE
    P = curve([at(-500, 480, -110), at(-220, 580, -110), at(100, 640, -100), at(400, 580, -40)], 570, 860, 19); tube_(w, P, [(0, 140), (0.5, 172), (0.85, 196), (1, 158)], "body", 50, 18, cw, Y)
    N = curve([at(300, 600, 0), at(280, 600, 110), at(250, 580, 220)], 540, 1000, 18); tube_(w, N, [(0, 154), (1, 106)], "neck", 42, 24, cw, Z)
    c = at(240, 580, 310); f = W.unit(at(0.46, -0.34, 0.82)); s, u = hd(w, c, f, (104, 104, 116), 140, (31, 28, 31), lambda i, d: MOOSE)
    for g in range(7):                                                     # a nose with a lot of nose in it
        R = 84 + (0, 2, 5, 12, 18, 14, 2)[g]
        for i in range(13):
            a = i / 13 * math.tau; o = s * math.cos(a) * 0.86 + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (92 + 31 * g) - u * (8 + 5 * g) + o * R, W.unit(o), f, (math.tau * R / 13 * 0.86, 28, 29), W.BLUE if g == 6 else MOOSE)
    lump(w, c + f * 300 - u * 40, s, u, f, (72, 80, 26), 26, 30, lambda i, d: W.BLUE, "muzzle", 26)
    for m in (-1, 1):
        lump(w, c + f * 326 - u * 26 + s * m * 36, s, u, f, (16, 26, 12), 4, 24, lambda i, d: SNOW, "nostril", 28); eye_(w, c + s * m * 92 + u * 34 + f * 46, W.unit(s * m + f * 0.6), u, 54, SNOW); w.part = "ear"; rd(w, [c + s * m * (92 + 32 * k) + u * (68 + 4 * k) - f * 40 for k in range(4)], 54, 28, 32, MOOSE, taper=lambda t: 1.1 - 0.7 * abs(t - 0.4), normal=f)
        A0 = c + X * m * 54 + Y * 100 - Z * 20; w.part = "antler"; rd(w, [A0 + X * m * 34 * k + Y * 18 * k for k in range(4)], 44, 38, 35, W.BLUE)
        for i in range(5):                                                 # like a pair of hands
            for j in range(3):
                p = A0 + at(m * (146 + 44 * i), 40 + 12 * i + 44 * j, 0); w.part = "antler"
                if np.linalg.norm(p) < 1105 and not (j == 2 and i == 0):
                    w.plate(p, Z, Y, (41, 30, 41), W.BLUE)
            for j in range(2):
                p = A0 + at(m * (146 + 44 * i), 172 + 12 * i + 36 * j, 0); w.part = "antler"
                if np.linalg.norm(p) < 1105:
                    w.plate(p, Z, Y, (20, 30, 34), W.BLUE)
    w.part = "bell"; rd(w, [N[-3] - Y * (110 + 32 * k) for k in range(4)], 42, 36, 31, MOOSE, taper=lambda t: 1.2 - 0.7 * t)
    for k in range(7):                                                     # and a scarf that somebody dropped
        for j in range(2):
            w.part = "scarf"; p = at(330 - 80 * k, 760 + 24 * math.sin(k) + 40 * j, 60 - 10 * k); w.plate(p, Z, X, (38, 28, 74), W.BLUE if k % 2 else SKIS)
    for x, z, x1 in ((-440, 190, -620), (-440, -170, -560), (400, 190, 640), (400, -170, 560)):       # bent, all of them
        L = curve([at(x, 440, z * 0.7), at(x1 + (60 if x > 0 else -60), 160, z * 1.1), at(x1 - (30 if x > 0 else -30), -130, z * 1.2), at(x1, -400, z * 1.2)], 508, 1050, 18); tube_(w, L, [(0, 118), (0.4, 62), (0.5, 66), (0.8, 42), (1, 56)], "leg", 34, 24, lambda t, a, i, q: SNOW if t > 0.9 else cw(t, a, i, q), Z)
    for z in (226, -204):                                                  # one each side, it's got four in them
        for k in range(29):
            x = -900 + 66 * k; y = -462 + max(0, x - 760) ** 1.4 * 0.35
            p = at(x, y, z); w.part = "ski"
            if np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(Y - X * (0.6 if x > 800 else 0)), X, (92, 34, 62), W.BLUE if k % 7 == 3 else SKIS)


def hill(w):
    for i in range(-9, 10):
        for j in range(-8, 9):
            p = at(112 * i, -560 - 0.10 * 112 * i - 26 * math.sin(0.9 * j + 0.3 * i) - 0.00008 * (112 * j) ** 2, 112 * j); w.part = "snow"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Y + X * 0.10), X, (104, 13, 104), W.BLUE if (i * 2 + j * 5) % 11 == 0 else SNOW)
    for k in range(17):                                                    # the lift, with nobody in it
        p = at(-960 + 118 * k, 330 + 30 * k, -560); w.part = "cable"
        if np.linalg.norm(p) < 1110:
            w.plate(p, Z, W.unit(at(1, 0.25, 0)), (22, 24, 112), W.BLUE)
    for x in (-780, -430, 520):
        b = at(x, 330 + 30 * (x + 960) / 118, -560)
        if np.linalg.norm(b) < 1080:
            w.part = "chair"; rd(w, [b - Y * (30 + 40 * k) for k in range(4)], 22, 24, 38, W.BLUE)
            for i in range(-1, 2):
                w.plate(b + at(56 * i, -196, 40), Y, X, (76, 30, 52), SKIS); w.plate(b + at(56 * i, -150, -4), Z, X, (62, 28, 52), W.BLUE if i == 0 else SKIS)
    for q in range(6):                                                     # in bibs, with their arms out
        b = at(-560 + 190 * q, -650 - 19 * (q - 3), 720 - 26 * (q - 2.5) ** 2); h, s = man_(w, b, 170, W.unit(at(0.2, 0.3, -0.9)), SKIS, W.BLUE, "little")
        for m in (-1, 1):
            w.part = "bib"; rd(w, [b + at(m * (46 + 28 * k), 96 + 5 * k, 0) for k in range(3)], 26, 28, 27, SKIS)


def build(w):
    moose(w)
    big_(w, at(240, 580, 310), 1.1, "head", "eye", "ear", "muzzle", "nostril", "antler")
    hill(w)
    B.first(w, "eye", "nostril", "muzzle", "antler", "ear", "head", "bell", "neck", "scarf", "leg", "ski", "body", "littleface", "bib", "little", "chair", "cable", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 200, 1470).tolist(), "target": at(40, 60, 0).tolist(), "fov": 84},
    "side": {"pos": at(1000, 260, 980).tolist(), "target": at(60, 20, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Swallow", "Time"), ("Moth", "Charge"), ("Mouse", "Space"))]
HIVES = []
