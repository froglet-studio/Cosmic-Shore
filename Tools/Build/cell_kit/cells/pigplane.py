"""A pig in an aeroplane seat with its belt on and the core on its lap, looking down the aeroplane.

It's a comfort pig. It's not comfortable.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigplane"
SEED = 1877
NAME = "It Had Asked for the Aisle"
DESCRIPTION = "There was a woman in Connecticut and she's got on an aeroplane, and she's got a pig. It's for her nerves. And they've let her on. And it weighs five and a half stone. And she's put it in the seat. And there's a feller in the next one, he's come round the curtain and he's thought it was a duffel bag. And he's gone to sit down. And it's turned round and it's looked at him. And they've done the thing about the exits. And it's listened. It's the only one that did. And they've come with the trolley, and it's had his nuts, and it's had the packet. And then it's got down and it's gone up the aisle to have a look round, and it's done what pigs do. By first class. And the captain's come on. And they've both been asked to get off. And she's said, it's not usually like this. And the feller said, no, I bet. It was the pig's nerves, if anything."
SUBJECT = "emotional support pig in an aeroplane seat, taken off the flight before it left"
PARTS = {"nucleus": "Anythingtodeclare", "membrane": "Foam", "cytoplasm": ("Pappus", "even"), "sky": "Notoverinthestalls"}
ORIGIN = {
    "maker": "a living pig who listened to the bit about the exits",
    "today": "a feller who thought it was a duffel bag",
    "needs": "row twelve, before they had even shut the doors",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CABIN, SEATS, PIG = W.TEAMS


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

def pig(w):
    lump(w, at(0, 190, -520), X, Y, Z, (450, 440, 230), 400, 52, lambda i, d: W.BLUE if i % 9 == 0 else PIG, "body", 24)
    c = at(20, 680, 10); f = W.unit(at(0.14, -0.38, 0.91)); s, u = hd(w, c, f, (212, 190, 184), 380, (36, 24, 36), lambda i, d: PIG)
    snout_(w, c, s, u, f, 100, 1, 5, 178, 28, 34, lambda g, i: W.BLUE if g == 4 else PIG)
    for g, (R, n) in enumerate(((68, 11), (26, 5))):                       # the end of its nose
        for i in range(n):
            a = i / n * math.tau; w.part = "disc"; w.plate(c + f * 330 - u * 46 + (s * math.cos(a) + u * math.sin(a)) * R, f, s * math.cos(a) + u * math.sin(a), (math.tau * R / n * 0.88, 34, 40), PIG)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(c + f * 372 - u * 46 + s * m * 36, f, u, (28, 36, 44), CABIN); eye_(w, c + s * m * 104 + u * 44 + f * 166, W.unit(f + s * m * 0.4), u, 48, CABIN)
        for g in range(3):
            w.part = "ear"; rd(w, [c + s * m * (110 + 40 * g + 12 * k) + u * (178 - 14 * g - 6 * k * k) + f * (20 + 38 * k) for k in range(5)], 44, 38, 34, lambda k, *_, g=g: W.BLUE if g == 1 and k < 4 else PIG, normal=W.unit(u + f * 0.6))
        A = curve([at(380 * m, 360, -330), at(570 * m, 200, -60), at(610 * m, -60, 200), at(560 * m, -150, 380)], 520, 900, 19); tube_(w, A, [(0, 130), (0.6, 92), (1, 72)], "arm", 35, 10, lambda t, a, i, q: PIG, Z)
        for t in (-1, 1):
            lump(w, A[-1] + X * 34 * t + Z * 66 - Y * 12, X, Y, Z, (30, 34, 52), 13, 27, lambda i, d: W.BLUE, "trotter", 30)
        L = curve([at(300 * m, -330, -420), at(380 * m, -480, -60), at(390 * m, -480, 320)], 520, 900, 20); tube_(w, L, [(0, 150), (1, 88)], "leg", 36, 10, lambda t, a, i, q: W.BLUE if t > 0.93 else PIG, Y)
    for i in range(25):                                                    # with its belt on
        a = math.radians(24 + 132 * i / 24); w.part = "belt"; o = X * math.cos(a) + Z * math.sin(a); w.plate(o * 520 - Y * (250 + 30 * math.sin(a)), o, Y, (46, 40, 66), W.BLUE if i in (11, 12, 13) else SEATS)


def seats(w):
    for i in range(-6, 7):                                                 # row twelve
        for j in range(12):
            p = at(92 * i, -480 + 104 * j, -760 + 0.5 * abs(46 * i)); w.part = "seatback"
            if 560 < np.linalg.norm(p) < 1085:
                w.plate(p, Z, Y, (88, 26, 98), W.BLUE if j == 10 or abs(i) == 6 else SEATS)
    for m in (-1, 1):
        for k in range(8):
            w.part = "rest"; w.plate(at(690 * m, -230, -330 + 92 * k), Y, Z, (100, 34, 88), W.BLUE if k == 7 else SEATS)
            for j in range(3):
                w.plate(at(690 * m, -310 - 84 * j, -330 + 92 * k), X, Z, (80, 26, 88), SEATS)
    for i in range(3):                                                     # it's had his nuts
        for j in range(4):
            w.part = "packet"; w.plate(at(-690 + 42 * (i - 1), -120 + 42 * j, 420), W.unit(at(0.2, 0.3, 1)), Y, (40, 36, 40), SEATS if j % 3 else W.BLUE)


def cabin(w):
    n = 46
    for j in range(13):                                                    # looking down the aeroplane
        z = -780 + 128 * j; R = math.sqrt(max(0, 1060 ** 2 - z * z)); R = min(R, 960)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); p = o * R + Z * z; side = abs(math.sin(a) - 0.18) < 0.16; w.part = "skin"
            if R < 560 or np.linalg.norm(p) > 1075 or (side and j % 2):     # the windows
                continue
            if j % 2 and i % 3:
                continue
            w.plate(p, o, Z, (math.tau * R / n * 0.9, 9, 112), W.BLUE if side else CABIN)


def build(w):
    pig(w)
    seats(w)
    cabin(w)
    B.first(w, "nostril", "eye", "disc", "muzzle", "ear", "head", "trotter", "belt", "arm", "leg", "body", "packet", "rest", "seatback", "skin")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 740, 1300).tolist(), "target": at(20, 540, 60).tolist(), "fov": 72},
    "belt": {"pos": at(-420, -60, 1240).tolist(), "target": at(-180, -220, 240).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Bee", "Time"), ("Moth", "Charge"), ("Swallow", "Space"))]
HIVES = []
