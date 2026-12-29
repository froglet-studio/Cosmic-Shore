"""Church organ pipes standing round the back of the core, the bellows with holes in, and three mice looking pleased.

It's Christmas Eve. It doesn't go.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mouseorgan"
SEED = 1878
NAME = "They Had to Do It on a Guitar"
DESCRIPTION = "It's Christmas Eve and it's a little church in Austria and the organ won't go. He's put his foot down and there's just been a puff. So he's gone round the back with a candle. And there's a hole in the bellows. And there's three mice sat in it. And they've had the leather. They've had it for the winter. And the priest's come in, and he's said, what are we going to do, they'll be here at midnight. And he's said, well I've got a guitar. And the priest's had a poem in a drawer. So they've done it with that. It was very quiet. They'd only the two of them singing, and it had got snow outside. And there's everybody stood there with their hats off. And the mice have come to the front of the hole to have a listen. It's gone all round the world, that. That's what they say. And there's them that say there weren't any mice. Well, somebody had the leather."
SUBJECT = "mice that ate the organ bellows so that Silent Night was first played on a guitar on Christmas Eve"
PARTS = {"nucleus": "MusicBox", "membrane": "Veins", "cytoplasm": ("Snowflake", "even"), "sky": "Nobodyelsesturn"}
ORIGIN = {
    "maker": "three living mice who have had the leather",
    "today": "a man who had a guitar",
    "needs": "a little church in Austria, on Christmas Eve",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ORGAN, GUITAR, MICE = W.TEAMS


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

def mouse(w, b, d, n, k):
    """b where it stands, d where it looks, n the way up"""
    s = W.unit(np.cross(n, d)); n = W.unit(np.cross(d, s)); P = [b + d * x * k + n * (96 + 40 * math.sin((x + 190) / 330 * math.pi)) * k for x in range(-190, 141, 15)]; tube_(w, W.resample(np.array(P), 17), [(0, 70 * k), (0.35, 108 * k), (1, 74 * k)], "body", 33, 22, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else MICE, n)
    c = b + d * 200 * k + n * 176 * k; f = W.unit(d + Z * 0.5 - n * 0.1); s2, u = hd(w, c, f, (90 * k, 84 * k, 98 * k), int(130 * k), (28, 32, 28), lambda i, e: MICE)
    for g in range(3):
        for i in range(7):
            a = i / 7 * math.tau; R = (46 - 11 * g) * k; o = s2 * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (90 + 25 * g) * k - u * 12 * k + o * R, o, f, (math.tau * R / 7 * 0.86, 30, 24 * k), W.BLUE if g == 1 else MICE)
    lump(w, c + f * 166 * k - u * 14 * k, s2, u, f, (22, 20, 20), 6, 22, lambda i, e: ORGAN, "nose", 34)
    for m in (-1, 1):
        eye_(w, c + s2 * m * 58 * k + u * 22 * k + f * 58 * k, W.unit(f + s2 * m * 0.8), u, 44 * k, ORGAN); o = c + s2 * m * 92 * k + u * 82 * k - f * 14 * k
        for i in range(12):
            a = i / 12 * math.tau; w.part = "ear"; w.plate(o + (s2 * math.cos(a) + u * math.sin(a)) * 54 * k, f, s2 * math.cos(a) + u * math.sin(a), (26 * k, 38, 36 * k), MICE)
        w.part = "ear"; w.plate(o, f, u, (58 * k, 32, 58 * k), W.BLUE)
        w.part = "paw"; rd(w, [b + d * (110 + 16 * j) * k + s * m * 46 * k + n * (70 - 26 * j) * k for j in range(3)], 34 * k, 40, 25, W.BLUE)
    T = [b - d * (230 + 26 * j) * k + n * (70 + 20 * math.sin(j * 0.6)) * k + s * 0.7 * j * j * k for j in range(11)]; w.part = "tail"; rd(w, [p for p in T if 470 < np.linalg.norm(p) < 1100], 26, 38, 26, lambda j, *_: W.BLUE if j % 3 == 2 else MICE)


def pipes(w):
    N = 15                                                                 # he's put his foot down
    for i in range(N):
        q = (i - 7) / 7; a = math.radians(270 + 74 * q); c = X * 780 * math.cos(a) + Z * 700 * math.sin(a) * 1.0; top = 720 - 470 * abs(q) ** 1.2; r = 62 - 14 * abs(q); K = int((top + 480) / 62)
        for k in range(K):
            y = -480 + 62 * k; m = 8
            for t in range(m):
                b = t / m * math.tau; o = X * math.cos(b) + Z * math.sin(b); p = c + o * r + Y * y; w.part = "pipe"
                if 500 < np.linalg.norm(p) < 1085 and o @ Z > -0.5 and not (k == 3 and o @ Z > 0.6):   # the mouth of it
                    w.plate(p, o, Y, (math.tau * r / m * 0.86, 13, 58), W.BLUE if k in (2, 4, K - 1) else ORGAN)


def bellows(w):
    for g in range(9):                                                     # there's a hole in the bellows
        z = -300 + 88 * g; R = 520 + (64 if g % 2 else 0); n = 40
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a)
            if o @ Y > 0.62 or (g in (4, 5, 6) and 0.80 < abs(o @ X) and o @ Y > -0.35):
                continue
            w.part = "leather"; p = o * R * (1.0 if abs(o @ X) < 0.75 else 1.06) + Z * z; w.plate(p, W.unit(o + Z * (0.75 if g % 2 else -0.75)), Z, (math.tau * R / n * 0.88, 20, 96), W.BLUE if g % 4 == 0 else GUITAR)


def church(w):
    h, s = man_(w, at(-820, -640, 420), 460, W.unit(at(0.5, 0.55, 0.65)), GUITAR, MICE, "man"); c = at(-640, -330, 640); d = W.unit(at(0.62, 0.62, 0.30)); f = W.unit(at(0.3, 0.1, 0.95)); e = W.unit(np.cross(f, d))
    for g, (x, R) in enumerate(((-60, 104), (70, 78))):                    # well, I've got a guitar
        for j, r in enumerate((R, R - 42)):
            n = max(6, int(math.tau * r / 44))
            for i in range(n):
                a = i / n * math.tau; w.part = "guitar"; w.plate(c + d * x + (d * math.cos(a) + e * math.sin(a)) * r, f, d * math.cos(a) + e * math.sin(a), (math.tau * r / n * 0.88, 40, 40), W.BLUE if j else GUITAR)
    w.part = "neck"; rd(w, [c + d * (170 + 34 * k) + f * 24 for k in range(7)], 40, 40, 33, lambda k, *_: W.BLUE if k > 5 else GUITAR, normal=f)
    for x in (-420, 420):                                                  # round the back with a candle
        for k in range(5):
            for i in range(8):
                a = i / 8 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "candle"; w.plate(at(x, -620 + 44 * k, 730) + o * 38, o, Y, (28, 34, 42), W.BLUE)
        w.part = "flame"; rd(w, [at(x, -380 + 28 * k, 730) for k in range(4)], 40, 44, 27, MICE, taper=lambda t: 1.2 - 0.8 * t)
    floor_(w, -720, ORGAN)


def build(w):
    mouse(w, at(-70, 520, 160), W.unit(at(1, 0, 0.15)), W.unit(at(0, 1, 0.1)), 1.35)
    mouse(w, at(640, -10, 230), W.unit(at(0.10, 0.92, 0.36)), W.unit(at(0.9, 0, 0.4)), 1.0)
    mouse(w, at(-640, -30, 230), W.unit(at(-0.10, 0.92, 0.36)), W.unit(at(-0.9, 0, 0.4)), 1.0)
    pipes(w)
    bellows(w)
    church(w)
    B.first(w, "nose", "eye", "muzzle", "ear", "head", "paw", "body", "tail", "flame", "candle", "neck", "guitar", "manface", "man", "leather", "pipe", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(320, 820, 1240).tolist(), "target": at(80, 640, 180).tolist(), "fov": 70},
    "guitar": {"pos": at(-660, -60, 1300).tolist(), "target": at(-480, -280, 360).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Hare", "Space"))]
HIVES = []
