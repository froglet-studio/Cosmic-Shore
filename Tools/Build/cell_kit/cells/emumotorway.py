"""An emu running over the core down the middle of a motorway, and everybody behind it doing twenty.

It's signalled. It hasn't, but it looked like it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "emumotorway"
SEED = 1806
NAME = "It Has Kept to Its Lane All the Way"
DESCRIPTION = "There's an emu got out and it's on the motorway. It'd been in a field in Leicestershire with a llama and it's had enough of the llama. And it's come down the slip road, very nicely, and joined. And it does thirty mile an hour, an emu. So it's not really holding anybody up, there's a caravan slower than that. But nobody wants to go past. You don't, do you, you want to have a look. So there's nine mile of traffic, and there's a police car in front with its lights on, and it's following that. It thinks that's another one. And there's been a feller on the radio, he said there's slow traffic southbound due to an emu. And he had to say it every ten minutes, and he said it perfectly well up till about the fourth. And it came off at the services."
SUBJECT = "an escaped emu running along a motorway in front of traffic"
PARTS = {"nucleus": "Parksanywhere", "membrane": "Fronds", "cytoplasm": ("Spark", "even"), "sky": "Hewentthatway"}
ORIGIN = {
    "maker": "a living emu who has had enough of the llama",
    "today": "a feller who does the traffic on the radio",
    "needs": "a motorway in Leicestershire",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, TRAFFIC, EMU = W.TEAMS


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


def wheel_(w, c, n, R, tag, C, D):
    """a wheel seen along n"""
    g = W.unit(np.cross(n, Y + X * 0.01)); h = np.cross(g, n)
    for r, k, t, C1 in ((R, 22, 52, C), (R * 0.55, 12, 40, D), (R * 0.2, 5, 40, W.BLUE)):
        for i in range(k):
            a = i / k * math.tau; o = g * math.cos(a) + h * math.sin(a); p = c + o * r; w.part = tag; w.plate(p, n, o, (math.tau * r / k * 0.88, t, R * 0.34), C1) if 520 < np.linalg.norm(p) < 1108 else None


def emu(w):
    P = curve([at(-560, 560, 40), at(-280, 650, 60), at(60, 680, 80), at(330, 640, 110)], 600, 900, 20); tube_(w, P, [(0, 90), (0.35, 196), (0.7, 200), (1, 126)], "body", 40, 17, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else EMU, Z)
    for q in range(36):                                                    # it's all hair, it goes like a skirt
        k = 4 + int((len(P) - 8) * ((q * 0.618) % 1)); a = math.radians(-70 + 140 * ((q * 0.7549) % 1)); o = W.unit(Z * math.cos(a) + Y * math.sin(a)); b = P[k] + o * 206; d = W.unit(at(-0.75, -0.62, 0.0) + o * 0.45)
        w.part = "feather"; rd(w, [b + d * (26 * h) for h in range(5)], 30, 24, 25, lambda h, *_: W.BLUE if h == 4 else EMU, taper=lambda t: 1.1 - 0.6 * t)
    N = curve([at(330, 640, 120), at(440, 650, 230), at(480, 730, 290), at(470, 830, 300)], 600, 1100, 18); tube_(w, N, [(0, 118), (0.45, 74), (1, 56)], "neck", 30, 20, lambda t, f, i, q: W.BLUE if t > 0.45 and i % 3 == 0 else EMU, Z)
    c = at(480, 850, 345); f = W.unit(at(0.52, -0.12, 0.85)); s, u = hd(w, c, f, (90, 82, 96), 150, (28, 25, 28), lambda i, d: EMU)
    for m in (-1, 1):
        eye_(w, c + s * m * 62 + u * 22 + f * 48, W.unit(s * m + f * 0.8), u, 50, TRAFFIC)
    for g in range(5):
        w.part = "bill"; w.plate(c + f * (100 + 24 * g) - u * 16, W.unit(u), f, (92 - 13 * g, 44 - 5 * g, 23), W.BLUE if g < 4 else ROAD)
    for g in range(9):
        a = g / 9 * math.pi * 2; w.part = "tuft"; rd(w, [c + u * (84 + 20 * k) + (s * math.cos(a) + f * math.sin(a)) * (14 + 12 * k) - f * 20 for k in range(3)], 14, 14, 20, W.BLUE)
    for K in ((at(140, 520, 200), at(470, 330, 330), at(760, 180, 330), at(660, -200, 340), at(900, -420, 330)), (at(-140, 520, 60), at(-480, 340, 120), at(-600, -20, 120), at(-880, -160, 110), at(-1000, -380, 100))):
        L = curve(list(K), 540, 1090, 20); tube_(w, L, [(0, 132), (0.35, 72), (0.5, 44), (1, 38)], "leg", 30, 20, lambda t, f1, i, q: W.BLUE if t > 0.45 and i % 4 == 0 else EMU, Z)
        for t in (-0.5, 0, 0.5):
            d = W.unit(X * math.cos(t) + Z * math.sin(t) - Y * 0.1); w.part = "toe"; rd(w, [L[-1] + d * (20 + 26 * k) - Y * 18 for k in range(5)], 38, 40, 25, lambda k, *_: W.BLUE if k == 4 else EMU)


def auto(w, x, y, z, k, C, blue=False):
    """a car coming this way"""
    c = at(x, y, z)
    slab(w, "car", c, X * 220 * k, Y * 96 * k, 6, 3, ANY, lambda i, j: W.BLUE if j == 0 else C, 60)
    slab(w, "car", c + Y * 92 * k - Z * 40, X * 170 * k, Y * 80 * k, 5, 2, ANY, lambda i, j: W.BLUE if 0 < i < 4 and j == 0 else C, 50)
    for m in (-1, 1):
        w.part = "headlamp"; w.plate(c + X * 84 * m * k + Z * 46, Z, Y, (40 * k, 30, 32 * k), W.BLUE); w.part = "tyre"; rd(w, [c + at(84 * m * k, -76 * k, 10 - 40 * h) for h in range(2)], 36 * k, 60 * k, 36, ROAD)
        if blue:
            w.part = "headlamp"; w.plate(c + X * 40 * m + Y * 152 * k - Z * 40, Z, Y, (50, 50, 36), W.BLUE)


def road(w):
    for j in range(16):
        for i in range(15):
            x, z = -700 + 100 * i, -760 + 104 * j; p = at(x, -820, z); w.part = "road"
            if np.linalg.norm(p) < 1090 and i not in (4, 10):
                w.plate(p, Y, X, (93, 16, 98), W.BLUE if i in (0, 14) else ROAD)
        for i in (4, 10):
            if j % 2 and np.linalg.norm(at(-700 + 100 * i, -820, -760 + 104 * j)) < 1090:
                w.part = "line"; w.plate(at(-700 + 100 * i, -806, -760 + 104 * j), Y, X, (34, 24, 110), W.BLUE)
    for q, (x, z, k) in enumerate(((-480, -420, 1.0), (0, -480, 1.0), (480, -430, 1.0), (-300, -700, 0.9), (300, -700, 0.9))):   # nine mile of it
        auto(w, x, -660, z, k, TRAFFIC)
    auto(w, 620, -640, 560, 1.15, TRAFFIC, True)
    for m in (-1, 1):                                                      # and a sign, with nothing about it on
        w.part = "gantry"; rd(w, [at(880 * m, -760 + 50 * k, -380) for k in range(25)], 50, 46, 48, ROAD)
    slab(w, "sign", at(0, 520, -720), X * 900, Y * 240, 14, 4, ANY, lambda i, j: W.BLUE if i in (0, 13) or j in (0, 3) else TRAFFIC if (i * 3 + j) % 5 else W.BLUE, 24)


def build(w):
    emu(w)
    road(w)
    B.first(w, "eye", "bill", "tuft", "head", "toe", "leg", "neck", "feather", "body", "headlamp", "car", "tyre", "line", "gantry", "sign", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 760, 1240).tolist(), "target": at(400, 600, 300).tolist(), "fov": 78},
    "queue": {"pos": at(520, 40, 1080).tolist(), "target": at(120, -520, -100).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Kestrel", "Time"), ("Hare", "Charge"), ("Beetle", "Space"))]
HIVES = []
