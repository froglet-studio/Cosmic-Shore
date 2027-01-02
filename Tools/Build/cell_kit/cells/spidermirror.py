"""A spider on the top of a car's wing mirror with its legs round it, and the core's what you can see in the mirror.

It's going to be in there when you set off.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "spidermirror"
SEED = 1823
NAME = "It Has Been Coming to Work With Him"
DESCRIPTION = "There's a spider lives in his wing mirror. It's in behind the glass. And every morning he comes out and it's done a web from the mirror to the door, and it's beautiful, it's got the dew on. And he gets in and he sets off. And by the ring road the web's gone and it's got in behind the glass and shut its eyes. And he's doing seventy. And it's thinking, it's blowy. And they get to the car park, and it comes out and has a look, and it does another one. And there's flies there, it's near the bins. And then at half past five they go home. And he's sold the car. And he told the man about the clutch and he told him about the back window. And he said, and there's a spider. And the man said, does it come with it? And he said, I think you come with it, if I'm honest."
SUBJECT = "a spider living behind the wing mirror of a car with a web to the door"
PARTS = {"nucleus": "Moire", "membrane": "Closeshave", "cytoplasm": ("Drop", "even"), "sky": "Itwasthisbig"}
ORIGIN = {
    "maker": "a living spider who has never seen the driver",
    "today": "a man who does the ring road at seventy",
    "needs": "a car park, near the bins",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAR, WEB, SPIDER = W.TEAMS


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


def mirror(w):                                                             # it's in behind the glass
    def rim(a, k):
        e = 0.42; ca, sa = math.cos(a), math.sin(a); return np.array([math.copysign(abs(ca) ** e, ca) * 570 * k, math.copysign(abs(sa) ** e, sa) * 440 * k])
    for j, (k, z) in enumerate(((1.0, 190), (1.13, 130), (1.20, 20), (1.20, -90), (1.13, -200), (1.0, -300))):
        Q = [np.array([*rim(i / 400 * math.tau, k), 0]) for i in range(400)]; L = [0]
        for i in range(400):
            L.append(L[-1] + np.linalg.norm(Q[(i + 1) % 400] - Q[i]))
        n = int(L[-1] / 66)
        for i in range(n):
            t = (i + 0.5 * (j % 2)) / n * L[-1]; m = int(np.searchsorted(L, t)) % 400; p = Q[m]; d = W.unit(Q[(m + 3) % 400] - Q[m - 3]); o = np.array([d[1], -d[0], 0]); T = [0.9, 0.5, 0.1, -0.1, -0.5, -0.9][j]
            w.part = "rim" if j == 0 else "case"; w.plate(at(p[0], p[1], z), W.unit(at(*(o * (1 - abs(T)))) + Z * T), at(*d), (100, 10, 62), W.BLUE if j == 0 or (i % 9 == 0 and j == 2) else CAR)
    for k in range(7):                                                     # the bit that goes to the door
        for i in range(12):
            a = i / 12 * math.tau; o = Y * math.cos(a) * 1.0 + Z * math.sin(a) * 0.8; w.part = "arm"; w.plate(at(-690 - 38 * k, -250 - 14 * k, -60) + o * (104 + 5 * k), W.unit(o), X, (56, 14, 35), W.BLUE if k == 3 else CAR)
    slab(w, "door", at(-985, -150, -60), Y * 860 * 1.0, Z * 640, 10, 7, ANY, lambda i, j: W.BLUE if i == 7 else CAR, 12)


def spider(w):
    c = at(0, 730, 190); w.part = "belly"; ball(w, at(0, 850, -60), (X, Y, Z), (218, 176, 190), 270, (40, 24, 40), lambda i, d: W.BLUE if d[1] > 0.2 and int((d[1] + 1) * 7) % 2 == 0 and abs(d[0]) < 0.75 else SPIDER)
    f = W.unit(at(0.02, -0.34, 0.94)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); lump(w, c, s, u, f, (138, 104, 104), 110, 34, lambda i, d: SPIDER, "chest", 24)
    for x, y, r in ((-44, 20, 40), (44, 20, 40), (-108, 34, 24), (108, 34, 24)):                                   # it's having a look
        o = W.unit(f + s * x * 0.006); e = c + f * (112 - abs(x) * 0.32) + s * x + u * y; w.part = "eye"
        for k in range(8 if r > 30 else 6):
            g = k / (8 if r > 30 else 6) * math.tau; v = s * math.cos(g) + u * math.sin(g); w.plate(e + v * r * 0.72, o, v, (r * 0.52, 46, r * 0.5), W.BLUE)
        w.plate(e + o * 14, o, u, (r * 0.62, 46, r * 0.62), CAR)
    for m in (-1, 1):
        w.part = "fang"; rd(w, [c + f * 110 + s * m * 34 - u * (56 + 27 * k) for k in range(4)], 40, 36, 26, lambda k, *_: W.BLUE if k == 3 else SPIDER, normal=f)
    for m in (-1, 1):                                                      # and all its legs round it
        for q, V in enumerate(([(150, 690, 240), (330, 660, 320), (470, 520, 330), (500, 330, 300)], [(170, 720, 200), (440, 760, 250), (650, 560, 240), (690, 260, 220)],
                               [(170, 750, 130), (500, 880, 130), (800, 620, 110), (840, 200, 90)], [(150, 780, 60), (480, 960, -20), (900, 600, -60), (980, 60, -60)])):
            P = curve([at(x * m, y, z) for x, y, z in V], 490, 1090, 20); tube_(w, P, [(0, 46), (0.5, 36), (1, 20)], "leg", 24, 22, lambda t, a, i, k: W.BLUE if i % 9 in (0, 1) else SPIDER, Z)


def web(w):                                                                # it's got the dew on
    c = np.array([640.0, -560.0, 210.0])
    for q in range(17):
        a = q / 17 * math.tau; d = at(math.cos(a), math.sin(a), 0); w.part = "ray"; rd(w, [at(*c) + d * (40 + 46 * k) for k in range(8)], 20, 60, 44, WEB, normal=Z)
    for j in range(5):
        r = 76 + 68 * j
        for q in range(17):
            a, b = q / 17 * math.tau, (q + 1) / 17 * math.tau; A = at(*c) + at(math.cos(a), math.sin(a), 0) * r; E = at(*c) + at(math.cos(b), math.sin(b), 0) * r; n = max(1, int(r * 0.37 / 44)); w.part = "thread"
            for i in range(n):
                t = (i + 0.5) / n; p = A * (1 - t) + E * t; p = p * (1 - 0.0); w.plate(p + Z * 54, Z, W.unit(E - A), (20, 44, np.linalg.norm(E - A) / n * 0.86), W.BLUE if (q + j) % 5 == 0 else WEB)
    for q in range(22):
        a = q * W.GOLDEN; r = 90 + 250 * ((q * 0.7549) % 1); p = at(*c) + at(math.cos(a), math.sin(a), 0) * r + Z * 122
        if np.linalg.norm(p) < 1080:
            lump(w, p, X, Y, Z, (24, 24, 20), 7, 23, lambda i, d: WEB, "dew", 30)


def build(w):
    mirror(w)
    spider(w)
    web(w)
    B.first(w, "eye", "fang", "leg", "chest", "belly", "dew", "thread", "ray", "rim", "case", "arm", "door")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 820, 1240).tolist(), "target": at(180, 560, 80).tolist(), "fov": 76},
    "web": {"pos": at(740, -420, 1080).tolist(), "target": at(460, -420, 120).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Bee", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
