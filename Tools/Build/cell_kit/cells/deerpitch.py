"""A deer going right over the core in the middle of a football match, and the core's the ball.

Nobody's marking it. They've not got anybody tall enough.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "deerpitch"
SEED = 1847
NAME = "It Has Been Given Offside"
DESCRIPTION = "There was a match on, it was nil nil, and there's a deer come on. It's come out of the tunnel. And it's gone straight down the middle, and they've all stood still. And it's gone round one and it's gone round another one, and there's five thousand people stood up. And there's a big defender put his arms out, and it's gone over him. And it's got the whole goal in front of it. And it's jumped it. It's gone right over the top, net and everything. And the crowd's gone mad. And the man on the thing said, and that's a substitution. And it's looked back at them from the car park. And they've started again, and it was nil nil. And they gave it man of the match. And there's a little lad had his face painted, he'd come to see the striker. And he's gone home, and he's had them paint him again."
SUBJECT = "deer that ran onto a football pitch in the middle of a match and jumped the goal"
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Threemoretogo", "cytoplasm": ("Grain", "even"), "sky": "Notinservice"}
ORIGIN = {
    "maker": "a living deer who has come on as a substitute",
    "today": "a big defender with his arms out",
    "needs": "a football ground, at nil nil",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PITCH, PLAYERS, DEER = W.TEAMS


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

def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)



def deer(w):
    P = curve([at(-560, 380, 0), at(-420, 540, 0), at(-80, 630, 0), at(240, 640, 20), at(440, 600, 50)], 550, 940, 18); tube_(w, P, [(0, 92), (0.25, 142), (0.55, 122), (0.85, 142), (1, 104)], "body", 37, 10, lambda t, a, i, q: W.BLUE if 6 < q < 13 and (i + q) % 4 == 0 else DEER, Z)
    N = curve([at(440, 590, 60), at(545, 600, 100), at(595, 630, 150)], 600, 1010, 18); tube_(w, N, [(0, 112), (1, 70)], "neck", 32, 13, lambda t, a, i, q: W.BLUE if t < 0.12 else DEER, Z)
    c = at(605, 650, 205); f = W.unit(at(0.66, -0.20, 0.72)); s, u = hd(w, c, f, (92, 92, 104), 150, (28, 22, 28), lambda i, d: DEER)
    for g in range(5):
        R = 54 - 5 * g
        for i in range(9):
            a = i / 9 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (98 + 25 * g) - u * 20 + o * R, o, f, (math.tau * R / 9 * 0.88, 24, 24), W.BLUE if g == 3 else DEER)
    lump(w, c + f * 226 - u * 18, s, u, f, (26, 22, 20), 8, 22, lambda i, d: PITCH, "nose", 28)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 22 + f * 44, W.unit(s * m + f * 0.7), u, 46, PITCH); w.part = "ear"; rd(w, [c + s * m * (92 + 27 * k) + u * (40 + 16 * k) - f * 24 for k in range(4)], 48, 34, 28, lambda k, *_: W.BLUE if k in (1, 2) else DEER, normal=f, taper=lambda t: 1.1 - 0.5 * t)
        A = [c + s * m * (40 + 34 * j) + u * (96 + 24 * j) for j in range(7)]; w.part = "antler"; rd(w, [p for p in A if np.linalg.norm(p) < 1118], 40, 42, 34, PLAYERS)
        for j, L in ((2, 3), (4, 3)):
            v = W.unit(u - s * m * 0.45); rd(w, [p for p in (A[j] + v * (30 + 27 * i) for i in range(L)) if np.linalg.norm(p) < 1118], 32, 40, 26, W.BLUE)
    for L in ([at(420, 480, 120), at(640, 330, 170), at(820, 420, 220), at(960, 330, 250)], [at(380, 460, -120), at(620, 230, -150), at(820, 220, -120), at(930, 60, -100)], [at(-480, 380, 130), at(-640, 180, 150), at(-560, -40, 180), at(-760, -230, 200)], [at(-520, 340, -120), at(-740, 200, -130), at(-770, -20, -120), at(-950, -120, -110)]):
        Q = curve(L, 480, 1060, 19); tube_(w, Q, [(0, 88), (0.35, 48), (1, 30)], "leg", 29, 15, lambda t, a, i, q: PITCH if t > 0.93 else DEER, Z)
    w.part = "tail"; rd(w, [at(-610 - 20 * k, 420 + 32 * k, 0) for k in range(4)], 56, 44, 32, W.BLUE)


def match(w):
    for x, z, k, q in ((640, 520, 380, 1), (-560, 640, 340, 1), (180, 860, 230, 0)):   # his arms out
        f = W.unit(at(-x * 0.7, 420, -z * 0.7)); h, s = man_(w, at(x, -620, z), k, f, PLAYERS, PITCH, "player")
        for m in (-1, 1):
            w.part = "arm"; rd(w, [h - Y * k * 0.38 + s * m * k * (0.20 + 0.075 * j) + Y * k * 0.04 * j * (1 + q) for j in range(6)], k * 0.13, 44, k * 0.074, lambda j, *_: W.BLUE if j == 5 else PLAYERS)


def pitch(w):
    for j in range(9):
        z = -720 + 180 * j
        for i in range(17):
            p = at(-960 + 120 * i, -680, z); w.part = "pitch"
            if 540 < np.linalg.norm(p) < 1108:
                r = math.hypot(p[0], p[2]); w.plate(p, Y, X, (172, 11, 113), W.BLUE if i == 8 or 640 < r < 730 else PITCH)
    G = [at(-900, -640, -420), at(-900, 60, -420), at(-900, 60, 420), at(-900, -640, 420)]
    for a, b in zip(G, G[1:]):                                             # it's gone right over the top
        n = int(np.linalg.norm(b - a) / 62); w.part = "post"; rd(w, [p for p in (a + (b - a) * i / n for i in range(n + 1)) if np.linalg.norm(p) < 1105], 58, 50, 55, W.BLUE)
    for i in range(10):
        w.part = "net"; Q = [at(-940 - 10 * k, 20 - 62 * k, -370 + 82 * i) for k in range(10)]; rd(w, [p for p in Q if np.linalg.norm(p) < 1105], 20, 34, 56, PLAYERS)
    for j in range(6):
        w.part = "net"; Q = [at(-970, -30 - 104 * j, -380 + 60 * i) for i in range(13)]; rd(w, [p for p in Q if np.linalg.norm(p) < 1105], 20, 34, 54, PLAYERS)


def build(w):
    deer(w)
    match(w)
    pitch(w)
    B.first(w, "nose", "eye", "muzzle", "antler", "ear", "head", "neck", "leg", "tail", "body", "arm", "playerface", "player", "post", "net", "pitch")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(680, 860, 1180).tolist(), "target": at(480, 580, 150).tolist(), "fov": 78},
    "marking": {"pos": at(-420, -260, 1220).tolist(), "target": at(-260, -260, 220).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Mass"), ("Hare", "Time"), ("Swallow", "Charge"), ("Moth", "Space"))]
HIVES = []
