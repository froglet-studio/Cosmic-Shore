"""A baby sloth holding on to a teddy, and the core is the teddy's tummy.

It has to be holding on to something. That's the main thing about it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "slothteddy"
SEED = 1929
NAME = "It Weighs the Same as a Loaf, Not Counting the Bear"
DESCRIPTION = "There's a hospital in Costa Rica and it's for sloths. And there's a baby one's come in, it fell off its mother. And they've got to weigh it. And it won't be put down, it has to be holding on to something. It's held on to the nurse, and it's held on to the scales, and it's held on to the tap. So somebody's fetched a teddy. And it's gone, very, very slowly, and it's put one arm round. And they've all waited. And it's put the other one. And it's shut its eyes. So they've weighed them both and they've took off the bear. And the nurse has gone home, and she's got a teddy with one ear on her list that says, staff."
SUBJECT = "orphan baby sloth hugging a teddy bear while it is weighed"
PARTS = {"nucleus": "Kusudama", "membrane": "Onemorechapter", "cytoplasm": ("Clover", "even"), "sky": "Everyothersunday"}
ORIGIN = {
    "maker": "a living baby sloth who is holding on",
    "today": "a nurse with a list",
    "needs": "a hospital for sloths",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TEDDY, SCALES, SLOTH = W.TEAMS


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

def teddy(w):
    for g, (r, z) in enumerate(((500, 200), (560, 90), (590, -40), (570, -180), (500, -320), (370, -430))):    # the tummy
        ro_(w, "tummy", at(0, 0, z), W.unit(Z + X * 0.001), Y, r, int(r / 11), 104, 26, lambda i, g=g: W.BLUE if (3 * i + 5 * g) % 13 == 0 else TEDDY)
    c = at(190, 720, 160); f = W.unit(at(0.16, -0.20, 0.96)); s, u = hd(w, c, f, (176, 164, 160), 340, (32, 27, 32), lambda i, d: W.BLUE if i % 15 == 0 else TEDDY, "bear")
    lump(w, c + f * 158 - u * 46, s, u, f, (78, 62, 54), 56, 30, lambda i, d: W.BLUE if i % 3 else TEDDY, "bearnose", 28)
    w.part = "button"; w.plate(c + f * 222 - u * 22, f, u, (52, 32, 34), SCALES)
    w.part = "button"; rd(w, [c + f * 220 - u * (52 + 20 * k) for k in range(3)], 14, 30, 20, SCALES)
    for m in (-1, 1):
        ro_(w, "button", c + s * m * 74 + u * 40 + f * 150, W.unit(f + s * m * 0.3), u, 24, 8, 26, 34, SCALES)
        if m > 0:                                                          # it's only got the one ear
            continue
    m = 1; e = c + s * m * 158 + u * 122; e = e if e @ X > c @ X else c - s * m * 158 + u * 122; lump(w, e, s, u, f, (76, 76, 40), 50, 31, lambda i, d: W.BLUE if d[2] > 0.4 else TEDDY, "bearear", 28)
    for m in (-1, 1):
        S = at(370 * m, -640, 330); lump(w, S, X, Y, Z, (150, 150, 130), 210, 34, lambda i, d: W.BLUE if d[2] > 0.72 else TEDDY, "bearfoot", 26)
        L = curve([at(420 * m, -420, -60), at(470 * m, -560, 130), at(400 * m, -620, 230)], 640, 900, 18); tube_(w, L, [(0, 130), (1, 130)], "bearleg", 42, 20, fur(TEDDY), Y)


def sloth(w):
    P = curve([at(-60, -300, -640), at(-120, 200, -700), at(-240, 560, -430), at(-330, 700, -200)], 640, 900, 18); tube_(w, P, [(0, 190), (0.5, 210), (1, 130)], "body", 48, 14, fur(SLOTH), Z)
    c = at(-330, 750, 60); f = W.unit(at(-0.16, -0.24, 0.95)); s, u = hd(w, c, f, (164, 146, 140), 300, (31, 27, 31), lambda i, d: W.BLUE if d[2] > 0.45 and not (-0.05 < d[1] < 0.28) else SLOTH)
    lump(w, c + f * 138 - u * 26, s, u, f, (54, 40, 40), 30, 29, lambda i, d: W.BLUE if d[1] < 0 else SCALES, "nose", 28)
    for m in (-1, 1):
        for j in range(5):                                                 # and it's shut its eyes
            w.part = "eye"; w.plate(c + s * m * 74 + u * (26 + 2.6 * (j - 2) ** 2) + f * 146 + s * 17 * (j - 2), W.unit(f + s * m * 0.3), u, (16, 36, 18), SCALES)
        for j in range(3):
            w.part = "smile"; w.plate(c + s * m * (24 + 20 * j) - u * (72 - 9 * j * j * 0.6) + f * (150 - 10 * j), f, u, (19, 32, 15), SCALES)
    for tag, K in (("arm", [at(-470, 600, -90), at(-720, 300, 20), at(-690, -80, 210), at(-450, -300, 420), at(-130, -330, 530)]), ("arm", [at(300, 520, -420), at(640, 380, -160), at(720, 60, 90), at(560, -200, 330), at(270, -260, 520)])):
        A = curve(K, 590, 940, 18); tube_(w, A, [(0, 96), (0.5, 76), (1, 58)], tag, 34, 22, lambda t, a, i, q: W.BLUE if (i + 2 * q) % 9 == 0 else SLOTH, Z); d = W.unit(A[-1] - A[-4])
        for j in range(3):
            w.part = "claw"; rd(w, [A[-1] + d * (36 + 28 * k) + at(0, 40 * (j - 1), 14 - 3 * k * k * 0.6) for k in range(5)], 24, 40, 28, lambda k, *_: W.BLUE, taper=lambda t: 1.2 - 0.6 * t)


def scales(w):
    for g, r in enumerate((130, 250, 370, 490, 600)):                      # they've weighed them both
        ro_(w, "pan", at(0, -830 + (24 if g == 4 else 0), 40), Y, X, r, max(8, int(r / 14)), 112, 36, lambda i, g=g: W.BLUE if (i + g) % 5 == 0 else SCALES)
    c = at(0, -640, 640); f = W.unit(at(0, 0.25, 0.96)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    ro_(w, "dial", c, f, u, 120, 18, 34, 34, SCALES); ro_(w, "dial", c, f, u, 78, 12, 30, 28, W.BLUE); w.part = "hand"; rd(w, [c + f * 26 + W.unit(u + s * 0.8) * 26 * k for k in range(5)], 20, 32, 25, SLOTH)
    man_(w, at(-840, -640, 260), 440, W.unit(at(0.5, 0.45, 0.6)), SCALES, SLOTH, "nurse")
    patch_(w, at(-690, -330, 530), X, Y, Z, 3, 3, 46, "list", lambda i, j: W.BLUE if j % 2 else SCALES, 26)
    for q, (x, z) in enumerate(((860, -220), (780, 300))):
        w.part = "drip"; rd(w, [p for p in (at(x, -720 + 60 * k, z) for k in range(20)) if np.linalg.norm(p) < 1070], 44, 44, 58, lambda k, *_: W.BLUE if k % 6 == 0 else SCALES)


def build(w):
    sloth(w)
    big_(w, at(-300, 680, 40), 1.16, "head", "nose", "eye", "smile")
    teddy(w)
    scales(w)
    B.first(w, "eye", "nose", "smile", "claw", "arm", "head", "button", "bearnose", "bearear", "bear", "bearfoot", "body", "hand", "dial", "bearleg", "tummy", "list", "nurseface", "nurse", "drip", "pan")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 860, 1280).tolist(), "target": at(-80, 680, 100).tolist(), "fov": 68},
    "arms": {"pos": at(120, -180, 1420).tolist(), "target": at(0, -220, 300).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Beetle", "Time"), ("Butterfly", "Charge"), ("Macaw", "Space"))]
HIVES = []
