"""A man asleep with a fishing rod, and a kingfisher on the end of it, over the core, which is the float.

It's had four. He's had none.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kingfisherrod"
SEED = 2081
NAME = "It Says This Is the Best Spot on the Whole River"
DESCRIPTION = "A man asleep in a folding chair with his rod out, and a kingfisher sat on the end of it, and the core's the float. He's been here since five. He's got the good maggots. He's got a flask, and he's got a net you could get a dog in. And it came down the river like a firework, and it sat down on the end, because it's a stick, and it's over the water. And it's gone in. And it's come out with one, and it's hit it on his rod. It's hit it on his rod quite hard, twice, and it's gone down head first. That's four. And he's felt that. He's felt something. And he's gone oh, he's gone oh, hang on, in his sleep."
SUBJECT = "A common kingfisher perched on the end of a sleeping angler's fishing rod with a fish."
PARTS = {"nucleus": "Holditverygently", "membrane": "Fronds", "cytoplasm": ("Drop", "even"), "sky": "Andpullandpull"}
ORIGIN = {
    "maker": "a living kingfisher who's found a stick",
    "today": "a man who thinks he's got a bite",
    "needs": "a slow bend in a river, early",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RIVER, MAN, KINGFISHER = W.TEAMS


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



def rod_(t):
    """it's a stick, and it's over the water"""
    return at(-720 + 1000 * t, -20 + 1010 * t - 460 * t * t, 330 - 300 * t)


def bird(w):
    B_ = curve([at(430, 330, -160), at(360, 500, -80), at(270, 700, 10)], 520, 960, 18); tube_(w, B_, [(0, 100), (0.4, 186), (1, 150)], "body", 46, 24, lambda t, a, i, q: W.BLUE if i % 5 == 4 else KINGFISHER, Z)
    c = at(210, 850, 60); f = W.unit(at(-0.88, -0.10, 0.46)); s, u = hd(w, c, f, (136, 130, 152), 190, (35, 34, 35), lambda i, d: W.BLUE if d[1] > 0.55 and i % 2 else KINGFISHER)
    for m in (-1, 1):
        eye_(w, c + s * m * 108 + u * 22 + f * 60, W.unit(s * m + f * 0.4), u, 44, RIVER); w.part = "bill"; rd(w, [p for p in [c + f * (132 + 34 * k) + u * m * (26 - 3 * k) for k in range(9)] if np.linalg.norm(p) < 1125], 56, 44, 35, lambda k, *_: W.BLUE if k < 2 else RIVER, taper=lambda t: 1.2 - 0.8 * t)
        lump(w, c + s * m * 104 - u * 34 - f * 50, s, u, f, (30, 46, 52), 12, 28, lambda i, d: W.BLUE, "patch", 28)
        for r in range(5):
            for k in range(4):
                p = at(330 + 30 * r + 214 * m, 660 - 74 * r - 32 * k, 40 - 30 * r); w.part = "wing"
                if 480 < np.linalg.norm(p) < 1115:
                    w.plate(p, W.unit(at(0.75 * m, 0.1, 0.65)), W.unit(at(0.45, -0.88, -0.1)), (34, 28, 72), W.BLUE if (r + k) % 3 == 0 else KINGFISHER)
        for g in (-1, 0, 1):
            w.part = "foot"; rd(w, [at(300 + 60 * m + 22 * g, 560 - 22 * k, 110 + 20 * k) for k in range(3)], 22, 30, 28, lambda k, *_: MAN)
    for k in range(5):
        for g in (-1, 0, 1):
            w.part = "tail"; w.plate(at(470 + 34 * k + 32 * g, 280 - 56 * k + 16 * g, -190 - 10 * k), Z, W.unit(at(0.5, -0.85, 0)), (30, 28, 58), W.BLUE if g == 0 else KINGFISHER)
    F = [c + f * 300 + Y * (-150 + 38 * k) - X * 6 * (k - 4) ** 2 for k in range(9)]   # that's four
    for k, p in enumerate(F):
        w.part = "fish"; q = 1 - ((k - 5) / 5.5) ** 2; n = 3 if k > 1 else 2
        for g in range(n):
            pp = p + X * ((g - (n - 1) / 2) * (34 if k > 1 else 50))
            if np.linalg.norm(pp) < 1125:
                w.plate(pp, W.unit(f * 0.3 + Z), Y, (28, 26, 34), W.BLUE if k == 7 or (g + k) % 3 == 0 else RIVER)


def man(w):
    """he's gone oh, hang on"""
    B_ = curve([at(-840, -430, 160), at(-880, -180, 100), at(-850, 60, 60)], 620, 1060, 18); tube_(w, B_, [(0, 130), (0.5, 146), (1, 118)], "coat", 46, 12, lambda t, a, i, q: W.BLUE if i % 9 == 5 else MAN, Z)
    c = at(-790, 230, 130); f = W.unit(at(0.45, -0.44, 0.78)); s, u = hd(w, c, f, (98, 108, 100), 120, (31, 22, 31), lambda i, d: MAN if d[1] > 0.3 else W.BLUE)
    for m in (-1, 1):
        for k in range(-1, 2):
            w.part = "lid"; w.plate(c + f * 106 + s * (38 * m + 15 * k) + u * (6 - 6 * k * k), f, u, (14, 26, 12), RIVER)
    w.part = "mouth"; w.plate(c + f * 106 - u * 48, f, u, (28, 28, 34), RIVER)
    for n in range(18):
        a = n / 18 * math.tau; o = s * math.cos(a) + f * math.sin(a); w.part = "brim"; w.plate(c + u * 66 + o * 126, u, o, (40, 24, 58), MAN)
    for K, tag in (([at(-840, 40, 170), at(-740, -120, 330), at(-690, 0, 350)], "arm"), ([at(-820, -430, 230), at(-620, -400, 460), at(-600, -640, 520)], "boot"), ([at(-880, -440, 80), at(-760, -440, 300), at(-780, -660, 330)], "boot")):
        L = curve(K, 560, 1080, 17); tube_(w, L, [(0, 66), (1, 48)], tag, 32, 13, lambda t, a, i, q: W.BLUE if t > 0.86 else MAN, X)
    P = curve([rod_(t / 30) for t in range(31)], 480, 1100, 20); tube_(w, P, [(0, 40), (0.2, 30), (1, 20)], "rod", 26, 30, lambda t, a, i, q: W.BLUE if i % 8 == 0 else MAN, Z)
    e = rod_(1.0); L = [at(e @ X, e @ Y - 60 - 48 * k, e @ Z + 460 * min(1, k / 5)) for k in range(12)]; w.part = "line"; rd(w, [p for p in L if np.linalg.norm(p) > 490], 12, 14, 44, W.BLUE)
    for k in range(4):                                                     # a net you could get a dog in
        for q in range(10):
            a = q / 10 * math.tau; R = 150 - 26 * k; p = at(-560 + R * math.cos(a), -330 - 60 * k, 760 + 0.6 * R * math.sin(a)); w.part = "net"
            if np.linalg.norm(p) < 1110:
                w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (R * 0.4, 24, 24), W.BLUE if k == 0 else MAN)
    for q in range(9):
        for g in range(3):
            w.part = "bank"; p = at(-980 + 110 * g + 20 * (q % 2), -700 + 22 * (g % 2), 520 - 130 * q)
            if 560 < np.linalg.norm(p) < 1115:
                w.plate(p, Y, Z, (100, 26, 118), W.BLUE if (q + g) % 5 == 0 else MAN)


def river(w):
    for r in range(6):
        R = 470 + 100 * r; n = int(math.tau * R / 118)
        for i in range(n):
            a = i / n * math.tau + 0.1 * r; p = at(R * math.cos(a), -520 + 16 * math.sin(4 * a + r), R * math.sin(a)); w.part = "river"
            if p @ X > -640 and np.linalg.norm(p) < 1110:
                w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (104, 10, 90), W.BLUE if r % 2 and i % 3 == 0 else RIVER)
    for q in range(11):
        x = 520 + 46 * (q % 5); z = -480 + 60 * q; p0 = at(x, -490, z); H = 9 + q % 5; w.part = "reed"; rd(w, [p for p in [p0 + at(1.6 * k * k, 48 * k, 0) for k in range(H)] if 540 < np.linalg.norm(p) < 1105], 26, 24, 46, lambda k, *_, H=H: W.BLUE if k > H - 4 else RIVER)


def build(w):
    bird(w)
    man(w)
    river(w)
    big_(w, at(210, 850, 60), 1.12, "head", "eye", "bill", "patch")
    B.first(w, "eye", "patch", "bill", "head", "fish", "foot", "wing", "body", "tail", "lid", "mouth", "brim", "arm", "rod", "coat", "boot", "line", "net", "reed", "bank", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 560, 1420).tolist(), "target": at(60, 300, 0).tolist(), "fov": 78},
    "him": {"pos": at(-900, 240, 1240).tolist(), "target": at(-300, 60, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Swallow", "Charge"), ("Mouse", "Space"))]
HIVES = []
