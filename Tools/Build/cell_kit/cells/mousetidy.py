"""A mouse stood up at the back of a bench with its arms round the core, putting it away, with nuts and bolts all round.

It does it every night. It can't think with it like this.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mousetidy"
SEED = 1733
NAME = "He Thought It Was His Wife"
DESCRIPTION = "There's a man, he's retired, he's got a shed. And he makes things. And he leaves it, he goes in for his tea. And he's come down in the morning and it's all been put away. All the screws, and the little nuts, and the pegs, they're all in the box. And he's said to his wife, that's good of you. And she's said, I've not been near it. So he's tipped it all out again, and he's gone to bed, and it's all in the box again. And he's thought, I'm going funny. So he's put a camera up. And it's a mouse. It's come out at ten o'clock and it's looked at the state of it. And it's done the lot. It's carrying a bolt that's bigger than it is. It's had a go at a screwdriver. And he's stopped tidying up. He's got somebody in."
SUBJECT = "A wood mouse tidying a workbench in a retired man's shed in Wales at night, nuts bolts and screws into a tray"
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Veins", "cytoplasm": ("Splinter", "even"), "sky": "Pinpricks"}
ORIGIN = {
    "maker": "a living mouse who can't leave it like that",
    "today": "a man who's retired",
    "needs": "a shed in Wales, every night at ten",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BENCH, BOLT, MOUSE = W.TEAMS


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


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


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

def mouse(w):
    c = at(0, 690, 210); f = W.unit(at(0, -0.10, 1)); s, u = hd(w, c, f, (190, 170, 146), 330, (31, 26, 31), lambda i, d: MOUSE); w.part = "snout"; w.rod([c + f * (118 + 21 * k) - u * (34 + 2 * k) for k in range(6)], 112, 90, 21, lambda k, *_: BOLT if k == 5 else W.BLUE if k == 3 else MOUSE, taper=lambda t: 1.2 - 0.75 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 36 + f * 118, W.unit(f + s * m * 0.4), u, 54, BENCH); b = c + s * m * 236 + u * 150 - f * 40
        for r, n, k, C in ((134, 22, 46, MOUSE), (88, 15, 42, BOLT), (46, 8, 40, BOLT), (12, 3, 26, BOLT)):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); p = b + o * r; w.part = "ear"; w.plate(p, f, o, (math.tau * r / n * 0.88, 24, k), C) if np.linalg.norm(p) < 1112 else None
        for g in range(4):
            e = c + f * 196 + s * m * 30 - u * (18 + 16 * g); d = W.unit(s * m + u * (0.35 - 0.25 * g) + f * 0.1); w.part = "whisker"; rd(w, [e + d * (24 + 26 * k) for k in range(8)], 14, 14, 26, W.BLUE)
        A = curve([at(150 * m, 560, 40), at(500 * m, 370, 120), at(600 * m, 20, 230), at(440 * m, -160, 420), at(230 * m, -190, 500)], 520, 800, 21); tube_(w, A, [(0, 96), (0.6, 70), (1, 48)], "arm", 34, 24, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else MOUSE, Z)
        for g in range(4):
            w.part = "finger"; rd(w, [at((200 - 24 * k) * m, -120 - 40 * g, 520 + 3 * k) for k in range(5)], 24, 28, 23, BOLT)
        L = curve([at(300 * m, -420, -120), at(520 * m, -400, 90), at(470 * m, -500, 330)], 510, 900, 21); tube_(w, L, [(0, 120), (1, 70)], "leg", 36, 24, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else MOUSE, Z)
        for g in (-1, 0, 1):
            w.part = "toe"; rd(w, [at(450 * m + 34 * g + 4 * g * k, -545, 370 + 23 * k) for k in range(6)], 30, 30, 23, BOLT)
    for r, z, n in ((480, -250, 48), (560, -190, 54), (590, -100, 58)):
        for i in range(n):
            a = i / n * math.tau; w.part = "side"; w.plate(ring(a, r, z), W.unit(ring(a, 1) + Z * 0.002 * z), Z, (math.tau * r / n * 0.9, 30, 80), W.BLUE if i % 9 == 0 else MOUSE)
    w.part = "tail"; rd(w, list(curve([at(-560, -330, -160), at(-800, -430, 60), at(-900, -200, 260), at(-780, 60, 300), at(-860, 260, 220)], 520, 1090, 23)), 38, 38, 23, lambda k, *_: W.BLUE if k % 4 == 3 else BOLT)


def nut(w, c, n, r, tag="nut", C=None):
    """six flat sides and a hole"""
    n = W.unit(n); g = W.unit(np.cross(n, Y + X * 0.3)); h = np.cross(g, n)
    for i in range(6):
        for j in (-1, 1):
            a = (i + 0.25 * j) / 6 * math.tau; m = i / 6 * math.tau; o = g * math.cos(m) + h * math.sin(m); e = -g * math.sin(m) + h * math.cos(m); w.part = tag
            p = c + o * r + e * r * 0.28 * j
            if 500 < np.linalg.norm(p) < 1104:
                w.plate(p, o, n, (r * 0.50, r * 0.52, r * 0.9), W.BLUE if i == 0 else BOLT)


def bolt(w, p, d, L):
    d = W.unit(d); nut(w, p, d, 62, "bolthead"); w.part = "bolt"
    rd(w, [p + d * (70 + 30 * k) for k in range(L)], 72, 72, 24, lambda k, *_: W.BLUE if k % 3 == 2 else BOLT)


def bench(w):                                                              # look at the state of it
    slab(w, "bench", at(0, -640, 60), X * 1700, Z * 1300, 20, 15, ANY, lambda i, j: W.BLUE if (2 * i + 5 * j) % 17 == 0 else BENCH, 14)
    slab(w, "front", at(0, -440, 610), X * 860, Y * 190, 14, 4, ANY, lambda i, j: W.BLUE if j == 0 or i % 13 == 0 else BENCH, 18)
    for m in (-1, 1):
        slab(w, "front", at(446 * m, -440, 420), Z * 370, Y * 190, 6, 4, ANY, lambda i, j: W.BLUE if j == 0 else BENCH, 18)
    for q, (x, y, z, a, r) in enumerate(((760, -540, 330, 0.3, 92), (690, -560, -60, 1.2, 80), (-700, -540, 380, 0.6, 96), (640, 760, 60, 0.4, 84), (930, 330, 140, 1.0, 90), (-640, 780, 40, 0.8, 80))):
        nut(w, at(x, y, z), at(math.sin(a) * 0.5, 0.3, 1), r * 1.15)
    bolt(w, at(820, 40, 280), at(-0.15, -1, 0.1), 11); bolt(w, at(560, -760, 480), at(-1, 0.05, 0), 12); bolt(w, at(-420, -780, 520), at(-0.9, 0.35, -0.2), 9); bolt(w, at(880, 600, 60), at(-0.3, -0.9, 0.3), 5)


def build(w):
    mouse(w)
    bench(w)
    B.first(w, "eye", "snout", "whisker", "ear", "head", "finger", "arm", "toe", "leg", "tail", "bolthead", "bolt", "nut", "side", "front", "bench")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 780, 1200).tolist(), "target": at(0, 700, 180).tolist(), "fov": 78},
    "bits": {"pos": at(700, -260, 1120).tolist(), "target": at(420, -460, 240).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Swallow", "Space"))]
HIVES = []
