"""A hen on the back of a tortoise, going to the other end of the yard, and the core's what he's carrying.

She gets on at the gate.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hentortoise"
SEED = 2107
NAME = "It Takes Longer Than Walking but She Gets a Seat"
DESCRIPTION = "A hen sat on the back of a tortoise, going to the other end of the yard. The core's under his lid. He goes at ten past nine. He goes from the gate to the lettuces, it's about forty foot, and he gets there for his dinner. And she could walk it. She could walk it in no time, she's got the legs. But she's got on. She got on the once because it was wet, and she's had a look round from up there, and she's seen right over the wall. And now she's at the gate for ten past. And there's two more waiting. And he's not said anything. He's stopped for a dandelion, and she's looked at him. She's looked at him like it's not on the timetable."
SUBJECT = "A hen riding on the back of a tortoise"
PARTS = {"nucleus": "Armillary", "membrane": "Fronds", "cytoplasm": ("Clover", "even"), "sky": "Dawn"}
ORIGIN = {
    "maker": "a living hen with a seat by the window",
    "today": "a tortoise who goes at ten past nine",
    "needs": "a yard with a wall and some lettuces",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
YARD, TORTOISE, HEN = W.TEAMS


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



def hen(w):
    B_ = curve([at(360, 760, -90), at(210, 640, -60), at(20, 600, -30), at(-150, 680, 0), at(-210, 800, 20)], 500, 960, 16); tube_(w, B_, [(0, 90), (0.35, 214), (0.65, 200), (1, 104)], "body", 50, 44, lambda t, a, i, q: W.BLUE if (i * 2 + q * 5) % 9 == 0 else HEN, Z)
    c = at(-240, 890, 50); f = W.unit(at(-0.70, -0.14, 0.70)); s, u = hd(w, c, f, (90, 96, 92), 110, (30, 27, 30), lambda i, d: HEN)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 14 + f * 46, W.unit(s * m + f * 0.5), u, 40, YARD); lump(w, c + s * m * 22 - u * 96 + f * 62, s, u, f, (22, 44, 22), 9, 26, lambda i, d: TORTOISE, "wattle", 26)
        for r in range(4):
            for k in range(4):
                p = at(-60 + 84 * k + 20 * r, 680 - 52 * r, (170 if m > 0 else -230) - 12 * r * m); w.part = "wing"; w.plate(p, W.unit(at(0, 0.3, m)), W.unit(at(0.88, 0.3, 0)), (42, 26, 80), W.BLUE if (r + k) % 3 == 0 else HEN)
    for k in range(4):
        w.part = "comb"; w.plate(c + u * (110 + 18 * (k % 2)) + f * (46 - 28 * k), s, u, (26, 38, 54), TORTOISE)
    w.part = "bill"; rd(w, [c + f * (98 + 20 * k) - u * 4 * k for k in range(4)], 38, 36, 21, YARD, taper=lambda t: 1.2 - 0.7 * t)
    for g in range(-2, 3):
        w.part = "tail"; rd(w, [at(390 + 34 * k, 790 + 46 * k - 6 * k * k, -80 + 34 * g) for k in range(6)], 34, 26, 48, lambda k, *_, g=g: W.BLUE if g % 2 else HEN, normal=Z)


def tortoise(w):
    """he goes at ten past nine"""
    for r in range(6):                                                     # his lid, with the front of it up
        e = math.radians(-14 + 13 * r); R = 520; n = max(10, int(math.tau * R * math.cos(e) / 104))
        for i in range(n):
            a = i / n * math.tau + 0.12 * (r % 2); o = at(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)); p = at(o @ X * 580, o @ Y * 520, o @ Z * 520); w.part = "shell"
            if o @ Z > 0.52 and r < 4:
                continue
            w.plate(p, o, W.unit(np.cross(o, at(-math.sin(a), 0, math.cos(a)))), (math.tau * R * math.cos(e) / n * 0.86, 34, 104), W.BLUE if (i * 2 + r) % 7 == 0 else TORTOISE)
    for i in range(44):                                                    # the rim
        a = i / 44 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "rim"; w.plate(at(o @ X * 650, -190, o @ Z * 590), W.unit(Y + o * 0.7), W.unit(o - Y * 0.7), (76, 34, 92), W.BLUE if i % 3 == 0 else TORTOISE)
    N = curve([at(-560, -230, 60), at(-720, -160, 90), at(-800, 30, 130)], 540, 1080, 15); tube_(w, N, [(0, 110), (1, 80)], "neck", 36, 22, lambda t, a, i, q: W.BLUE if i % 3 == 0 else TORTOISE, Z)
    c = at(-830, 130, 170); f = W.unit(at(-0.50, -0.10, 0.86)); s, u = hd(w, c, f, (104, 88, 122), 120, (31, 28, 31), lambda i, d: TORTOISE, "head2")
    for m in (-1, 1):
        eye_(w, c + s * m * 86 + u * 26 + f * 48, W.unit(s * m + f * 0.6), u, 44, YARD, "eye2")
        w.part = "mouth"
        for k in range(4):
            w.plate(c + s * m * (12 + 24 * k) - u * (30 - 5 * k) + f * (124 - 13 * k), W.unit(f + s * m * 0.3), s, (14, 26, 24), YARD)
    w.part = "dandelion"; rd(w, [c + f * 140 - u * (36 + 28 * k) + s * 8 * k for k in range(5)], 18, 24, 27, YARD); lump(w, c + f * 146 - u * 176, s, u, f, (42, 30, 42), 16, 28, lambda i, d: W.BLUE, "dandelion", 26)
    for x, z in ((-500, 470), (-500, -430), (470, 470), (470, -430)):
        L = curve([at(x, -260, z), at(x * 1.16, -400, z * 1.1), at(x * 1.1, -560, z * 1.12)], 520, 1080, 16); tube_(w, L, [(0, 110), (1, 88)], "limb", 40, 20, lambda t, a, i, q: W.BLUE if (i + 2 * q) % 6 == 0 else TORTOISE, Z)
        for g in (-1, 0, 1):
            w.part = "claw"; w.plate(at(x * 1.1 + 40 * g, -606, z * 1.12 + 90), Y, Z, (28, 34, 44), W.BLUE)


def yard(w):
    floor_(w, -660, YARD, "yard", 860, 7)
    for q in range(6):                                                     # the lettuces
        o = at(-420 - 130 * (q % 3), -590, 730 - 60 * (q % 3) if q < 3 else -700 + 40 * (q % 3))
        for r in range(2):
            for i in range(8):
                a = i / 8 * math.tau + 0.4 * r; d = at(math.cos(a), 0, math.sin(a)); w.part = "lettuce"; e = o + d * (62 - 26 * r) + Y * (20 + 40 * r)
                if np.linalg.norm(e) < 1115:
                    w.plate(e, W.unit(d + Y * (0.5 - 0.3 * r)), W.unit(Y - d * 0.4), (44, 24, 62), W.BLUE if i % 4 == 0 else YARD)
    for i in range(22):                                                    # she's seen right over the wall
        a = math.radians(-172 + 7.8 * i)
        for h in range(4):
            p = at(940 * math.cos(a), -560 + 84 * h, 940 * math.sin(a)); w.part = "wall"
            if np.linalg.norm(p) < 1110:
                w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (114, 40, 74), W.BLUE if (i + 2 * h) % 7 == 0 else YARD)
    for q, (x, z) in enumerate(((760, 330), (840, 120))):                  # and there's two more waiting
        o = at(x, -500, z); lump(w, o, X, Y, Z, (96, 78, 70), 44, 36, lambda i, d: W.BLUE if i % 5 == 0 else HEN, "queue", 30); lump(w, o + at(-70, 110, 20), X, Y, Z, (42, 46, 42), 18, 28, lambda i, d: HEN, "queue", 26); w.part = "queue"
        w.plate(o + at(-122, 106, 24), Z, X, (22, 26, 40), YARD); w.plate(o + at(-66, 168, 20), Z, Y, (52, 26, 32), TORTOISE)
        for g in range(3):
            w.plate(o + at(104 + 14 * g, 54 + 34 * g, 0), Z, W.unit(X + Y), (30, 26, 60), HEN if g % 2 else W.BLUE)
        for m in (-1, 1):
            w.plate(o + at(24 * m, -106, 0), Z, Y, (18, 20, 60), YARD)


def build(w):
    hen(w)
    tortoise(w)
    yard(w)
    big_(w, at(-240, 890, 50), 1.34, "head", "eye", "comb", "bill", "wattle")
    big_(w, at(-830, 130, 170), 1.12, "head2", "eye2", "mouth")
    B.first(w, "eye", "bill", "comb", "wattle", "head", "wing", "body", "tail", "eye2", "mouth", "dandelion", "head2", "neck", "rim", "shell", "claw", "limb", "queue", "lettuce", "wall", "yard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-220, 520, 1440).tolist(), "target": at(-60, 240, 0).tolist(), "fov": 82},
    "him": {"pos": at(-900, 60, 1160).tolist(), "target": at(-420, -60, 60).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Swallow", "Time"), ("Mouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
