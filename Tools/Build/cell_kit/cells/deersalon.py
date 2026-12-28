"""A deer going right over the core through the front window of a hairdresser's, with the glass still in the air, and two ladies under the dryers.

Neither of them's looked up.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "deersalon"
SEED = 1739
NAME = "Just a Tidy Up Round the Ears"
DESCRIPTION = "It's a hairdresser's, on Long Island, and there's a lady on the settee looking at a magazine. And the window's come in. The whole window. And there's a deer. It's come through it like it's a hedge. It's gone over the lady, it's clipped her on the head, and it's landed on the lino. And there's hair on the floor so it's skidding. It's going like that. It's gone past the basins, it's gone past the dryers, and it's had a look at itself in every mirror, and it doesn't like it. And there's a girl holding a pair of scissors, she's not moved. And it's gone all the way to the back, where the towels are, and it's come all the way back again. And out through the same hole. And the lady's sat up. And she's said, how long's the wait."
SUBJECT = "A deer that leapt through the plate glass window of a hair salon on Long Island, over a customer"
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Topfloorfront", "cytoplasm": ("Sherd", "even"), "sky": "Hush"}
ORIGIN = {
    "maker": "a living deer who has gone in the wrong door",
    "today": "two ladies under the dryers",
    "needs": "a hairdresser's on Long Island, in October 2021",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GLASS, SALON, DEER = W.TEAMS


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

def deer(w):
    P = curve([at(-560, 470, 130), at(-380, 610, 160), at(-60, 680, 180), at(250, 660, 200), at(400, 640, 210)], 560, 900, 21); tube_(w, P, [(0, 92), (0.3, 124), (0.75, 122), (1, 96)], "deer", 38, 24, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 13 == 0 else DEER, Z)
    N = curve([at(400, 650, 210), at(510, 740, 240), at(560, 830, 260)], 600, 1060, 21); tube_(w, N, [(0, 92), (1, 62)], "neck", 34, 24, lambda t, f, i, q: W.BLUE if i % 6 == 5 else DEER, Z); c = at(580, 840, 290) * 0.975; f = W.unit(at(0.50, -0.16, 0.84)); s, u = hd(w, c, f, (96, 94, 104), 180, (30, 26, 30), lambda i, d: DEER); w.part = "snout"; w.rod([hold(c + f * (90 + 20 * k) - u * (14 + 3 * k), 500, 1114) for k in range(5)], 86, 74, 20, lambda k, *_: GLASS if k == 4 else W.BLUE if k == 2 else DEER, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 80 + u * 24 + f * 50, W.unit(s * m + f * 0.8), u, 50, GLASS); w.part = "ear"; rd(w, [c + s * m * (84 + 26 * k) + u * (66 + 14 * k) - f * 16 for k in range(5)], 62, 26, 27, DEER, normal=f, taper=lambda t: 0.7 + 0.7 * math.sin(3 * t))
        F = curve([at(370, 560, 210 + 60 * m), at(560, 470 + 60 * m, 230 + 76 * m), at(760, 380 + 80 * m, 240 + 80 * m), at(890, 230 + 100 * m, 240 + 84 * m)], 520, 1080, 22); w.part = "leg"; rd(w, list(F), 56, 54, 22, lambda k, *_: SALON if k > len(F) - 4 else W.BLUE if k % 8 == 7 else DEER, taper=lambda t: 1.4 - 0.7 * t)
        H = curve([at(-530, 440, 130 + 60 * m), at(-690, 330 + 40 * m, 130 + 74 * m), at(-740, 130 + 60 * m, 130 + 80 * m), at(-920, 10 + 70 * m, 130 + 84 * m)], 520, 1085, 22); rd(w, list(H), 60, 58, 22, lambda k, *_: SALON if k > len(H) - 4 else W.BLUE if k % 8 == 7 else DEER, taper=lambda t: 1.5 - 0.8 * t)
    w.part = "scut"; rd(w, [at(-590 - 14 * k, 540 + 24 * k, 130) for k in range(5)], 62, 44, 24, lambda k, *_: W.BLUE if k > 2 else DEER, normal=Z)


def window(w):                                                             # the whole window
    J = lambda a: min((abs(math.cos(a)) ** 8 / 800 ** 8 + abs(math.sin(a)) ** 8 / 720 ** 8) ** (-1 / 8), 1050)
    for j, z in enumerate((-210, -150)):
        for i in range(84):
            a = i / 84 * math.tau; p = ring(a, J(a), z); w.part = "frame"; w.plate(p, W.unit(ring(a, 1)), Z, (J(a) * math.tau / 84 * 0.92, 44, 55), W.BLUE if i % 21 == 0 else SALON) if np.linalg.norm(p) < 1104 else None
    for i in range(38):                                                    # what's left in it
        a = (i + 0.5) / 38 * math.tau; L = 3 + (i * 7) % 5; r1 = J(a) - 40; w.part = "pane"; rd(w, [ring(a + 0.03 * math.sin(i), r1 - 33 * k, -180) for k in range(L)], 92, 22, 32, lambda k, *_: W.BLUE if k == L - 1 else GLASS, normal=Z, taper=lambda t: 1.15 - 0.85 * t)
    for i in range(88):                                                    # and what isn't
        a = i * W.GOLDEN; r = 540 + 470 * ((i * 0.7549) % 1); z = -60 + 620 * ((i * 0.5698) % 1); p = ring(a, r, z); w.part = "shard"; d = W.unit(ring(a + 0.6 * math.sin(3 * i), 1) + Z * 0.5 * math.cos(i)); w.plate(p, W.unit(np.cross(d, W.unit(Z + X * math.sin(2.0 * i)))), d, (30 + 5 * (i % 6), 12, 74), W.BLUE if i % 4 == 0 else GLASS) if 510 < np.linalg.norm(p) < 1100 and p[1] > -560 else None


def salon(w):
    slab(w, "lino", at(0, -850, 100), X * 1250, Z * 1200, 13, 13, ANY, lambda i, j: W.BLUE if (i + j) % 2 else GLASS, 26)
    for m in (-1, 1):
        b = at(520 * m, -760, 400); f = W.unit(at(-0.35 * m, 0, 0.93)); h, s = man_(w, b + Y * 60, 300, f, DEER if m > 0 else GLASS, SALON, "lady")
        for j in range(4):                                                 # the dryer
            r = 128 * math.cos(j * 0.36); y = 24 + 128 * math.sin(j * 0.36); n = max(6, int(math.tau * r / 40))
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + f * math.sin(a); w.part = "dryer"; w.plate(h + Y * y + o * r, W.unit(o + Y * 0.5 * j), W.unit(np.cross(np.cross(o, Y), o)), (math.tau * r / n * 0.88, 26, 42), W.BLUE if j == 0 else SALON)
        w.part = "stand"; rd(w, [b + s * 170 * m - f * 60 + Y * 30 * k for k in range(17)], 36, 36, 30, lambda k, *_: W.BLUE if k % 6 == 5 else SALON)
        slab(w, "chair", b - f * 130 + Y * 120, s * 250, Y * 330, 5, 7, ANY, lambda i, j: W.BLUE if j == 6 else SALON, 34)
        slab(w, "magazine", b + f * 150 + Y * 190, s * 130, Y * 80 + f * 40, 2, 2, ANY, lambda i, j: W.BLUE if i else GLASS, 16)
    man_(w, at(0, -800, 560), 210, W.unit(at(0, 0.8, 0.6)), SALON, DEER, "lady")


def build(w):
    deer(w)
    salon(w)
    window(w)
    B.first(w, "eye", "snout", "ear", "head", "neck", "deer", "leg", "scut", "ladyface", "dryer", "magazine", "lady", "stand", "chair", "frame", "pane", "shard", "lino")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 900, 1120).tolist(), "target": at(440, 740, 200).tolist(), "fov": 78},
    "ladies": {"pos": at(80, -300, 1200).tolist(), "target": at(180, -520, 380).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fuchsia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Mouse", "Charge"), ("Stag", "Space"))]
HIVES = []
