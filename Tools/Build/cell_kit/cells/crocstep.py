"""A crocodile across somebody's doorstep, all the way along the bottom, and the core's the hall light.

It does keep the draught out.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crocstep"
SEED = 2104
NAME = "It Does Keep the Draught Out, You Have to Say That"
DESCRIPTION = "A crocodile lying across the front doorstep, right along the bottom, with the core for the hall light. It came up with the flood. The flood's gone, it went on Thursday. And it's a warm step, it faces south. It fits. You couldn't have got one that fitted better, there's not a gap at either end. And she's opened the door for the milk. And there's the milk, and there's that, and it's in between. And it's not moved. She's not sure it's a real one, her sister sends things. And she's put a toe out. And it's opened one eye. And she's shut the door. And she's said to him, you know that draught. And he's said, what draught."
SUBJECT = "A crocodile lying across a front doorstep"
PARTS = {"nucleus": "Thatwasout", "membrane": "Roots", "cytoplasm": ("Leaf", "even"), "sky": "Smoke"}
ORIGIN = {
    "maker": "a living crocodile who came up with the flood",
    "today": "somebody who's come down for the milk",
    "needs": "a front step that faces south",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HOUSE, STEP, CROCODILE = W.TEAMS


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



def crocodile(w):
    P = curve([at(1010, -300, -260), at(900, -390, 60), at(640, -470, 300), at(280, -500, 440), at(-120, -490, 480), at(-460, -430, 440), at(-640, -360, 380)], 520, 1100, 30)
    tube_(w, P, [(0, 26), (0.25, 92), (0.5, 156), (0.75, 158), (1, 116)], "body", 46, 15, lambda t, a, i, q: W.BLUE if i % 4 == 0 and q % 2 else CROCODILE, Y)
    n = len(P)
    for i in range(1, n - 1):                                              # not a gap at either end
        t = i / (n - 1); r = np.interp(t, (0, .25, .5, .75, 1), (26, 92, 156, 158, 116)); g = W.unit(P[i + 1] - P[i - 1]); sd = W.unit(np.cross(Y, g))
        for m in ((-0.55, 0.55) if t > 0.3 else (0,)):
            w.part = "ridge"; w.plate(P[i] + Y * (r * (0.86 if m else 1) + 40) + sd * r * m, sd, W.unit(Y + g * 0.5), (44, 26, 58), W.BLUE if i % 2 else CROCODILE)
    c = at(-660, -290, 420); f = W.unit(at(0.12, -0.04, 0.99)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); lump(w, c, s, u, f, (132, 88, 130), 120, 36, lambda i, d: CROCODILE, "head", 28)
    for k in range(9):                                                     # a long way to the front of it
        p = c + f * (126 + 34 * k); hw = 128 - 9.6 * k + (16 if k > 6 else 0)
        for g in range(-2, 3):
            for v in (-1, 1):
                w.part = "jaw"; e = p + s * hw * g / 2 + u * v * (30 - (10 if abs(g) == 2 else 0)) - u * 14
                if np.linalg.norm(e) < 1125:
                    w.plate(e, W.unit(u * v + s * g * 0.25), f, (hw / 2 * 0.84, 24, 31), W.BLUE if v < 0 else CROCODILE)
        for m in (-1, 1):
            w.part = "fang"; e = p + s * m * (hw + 18) - u * 14
            if np.linalg.norm(e) < 1125:
                w.plate(e, W.unit(s * m), u, (18, 22, 40), W.BLUE)
    for m in (-1, 1):
        w.part = "nostril"; q = c + f * 398 + s * m * 26 + u * 40
        if np.linalg.norm(q) < 1125:
            w.plate(q, u, f, (26, 26, 26), HOUSE)
        lump(w, c + s * m * 70 + u * 86 + f * 24, s, u, f, (46, 44, 50), 18, 28, lambda i, d: CROCODILE, "brow", 26)
    e = c + s * 70 * (1 if s @ Z > 0 else -1) + u * 96 + f * 60; eye_(w, e, W.unit(f + u * 0.3 + Z * 0.5), u, 50, STEP)                                # it's opened one eye
    for x, z, m in ((440, 640, 1), (-330, 700, 1), (420, 110, -1)):
        A = [at(x, -490, z - 120 * m), at(x - 40, -540, z + 10 * m), at(x - 110, -600, z + 70 * m)]; tube_(w, curve(A, 500, 1080, 14), [(0, 74), (1, 44)], "limb", 32, 20, lambda t, a, i, q: CROCODILE, Z); w.part = "claw"
        for g in range(-1, 2):
            rd(w, [p for p in [at(x - 120 - 32 * k, -640, z + 70 * m + 36 * g * (0.5 + 0.3 * k)) for k in range(3)] if np.linalg.norm(p) < 1118], 28, 28, 30, lambda k, *_: W.BLUE if k == 2 else CROCODILE)


def house(w):
    for m in (-1, 1):                                                      # she's opened the door for the milk
        P = [at(540 * m, -560 + 66 * k, -60) for k in range(21)]; w.part = "frame"; rd(w, [p for p in P if 480 < np.linalg.norm(p) < 1090], 96, 64, 62, lambda k, *_: W.BLUE if k % 5 == 0 else HOUSE, normal=Z)
        for j in range(17):
            for i in range(4):
                p = at((650 + 100 * i + 50 * (j % 2)) * m, -560 + 84 * j, -90); w.part = "brick"
                if 560 < np.linalg.norm(p) < 1100:
                    w.plate(p, Z, X, (74, 24, 92), W.BLUE if (i * 5 + j * 3) % 7 == 0 else HOUSE)
    for i in range(-5, 6):
        w.part = "lintel"; p = at(100 * i, 780 - 2.0 * i * i, -60); w.plate(p, Z, Y, (92, 64, 110), W.BLUE if i == 0 else HOUSE)
    for q in range(9):                                                     # a fan over the top of it
        a = math.radians(18 + 18 * q); w.part = "fan"; rd(w, [at(0, 440, -90) + at(math.cos(a), math.sin(a), 0) * (110 + 48 * k) for k in range(5) if 440 + (110 + 48 * k) * math.sin(a) < 715 and abs((110 + 48 * k) * math.cos(a)) < 480], 22, 26, 46, HOUSE)
    for j in range(13):
        for i in range(5):
            p = at(-500 + 10 * i, -520 + 92 * j, -170 - 104 * i); w.part = "door"
            if 500 < np.linalg.norm(p) < 1100:
                w.plate(p, X, Y, (96, 34, 84), W.BLUE if i in (0, 4) or j % 4 == 0 else STEP)
    man_(w, at(190, -430, -620), 560, W.unit(at(-0.15, 0.0, 1)), STEP, W.BLUE, "her")


def step(w):
    for r in range(3):
        for i in range(-8, 9):
            for j in range(3):
                p = at(110 * i, -690 - 96 * r, 120 + 100 * j + 200 * r - 60); w.part = "step"
                if 560 < np.linalg.norm(p) < 1110:
                    w.plate(p, Y, X, (92, 26, 102), W.BLUE if (i + j) % 7 == 0 else STEP)
    for q, x in enumerate((520, 640)):                                     # and there's the milk
        o = at(x, -560, 640); V = ((0, 46), (44, 46), (88, 44), (128, 28), (160, 26))
        for h, R in V:
            ro_(w, "milk", o + Y * h, Y, X, R, 8, 20, 40, W.BLUE)
            for i in range(8):
                a = i / 8 * math.tau; w.part = "milk"; w.plate(o + Y * h + at(math.cos(a), 0, math.sin(a)) * R, at(math.cos(a), 0, math.sin(a)), Y, (math.tau * R / 8 * 0.8, 22, 38), STEP if h > 140 else W.BLUE)
    for m in (-1, 1):                                                      # a tub at each side
        o = at(800 * m, -470, -60)
        for h in range(3):
            ro_(w, "tub", o - Y * 62 * h, Y, X, 104 - 12 * h, 14, 26, 50, STEP)
        lump(w, o + Y * 130, X, Y, Z, (120, 116, 110), 60, 46, lambda i, d: W.BLUE if i % 4 == 0 else HOUSE, "bush", 28)


def build(w):
    crocodile(w)
    house(w)
    step(w)
    big_(w, at(-660, -290, 420), 1.12, "head", "eye", "brow", "jaw", "fang", "nostril")
    B.first(w, "eye", "nostril", "fang", "brow", "jaw", "head", "claw", "ridge", "limb", "body", "milk", "herface", "her", "fan", "door", "frame", "lintel", "bush", "tub", "brick", "step")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-460, 60, 1480).tolist(), "target": at(-120, -120, 60).tolist(), "fov": 80},
    "door": {"pos": at(520, 260, 1360).tolist(), "target": at(0, 40, -60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Dragonfly", "Time"), ("Koi", "Charge"), ("Butterfly", "Space"))]
HIVES = []
