"""The back of a penguin going up the road with a rucksack on, and the core's the rucksack.

They know her in there. She doesn't have to say.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "penguinpack"
SEED = 1670
NAME = "She Is Allowed One Fish on the Way Home"
DESCRIPTION = "She got caught in a net, and a fisherman's brought her home, and he's got a wife, and they've put her in the spare room with the air conditioning on. And she got better. So they took her down to the sea and she had a look at it and she walked back. So that's that then. And she goes to the shop. It's at the end of the road, it's a fish shop. She's got a little rucksack, it's in the shape of a penguin. And she's off, she doesn't look round, she's got that walk like somebody carrying two suitcases. The cars stop. There's a lady comes out with a hose and gives her a spray, because it's Japan and it's July. And she goes in and she stands there. And he gives her one, that's for now, down it goes, and he puts the other ones in the bag and he does the zip. And she sets off home. And there's a dog, he's come out to have a word with her, and she just looked at him. She was called Lala."
SUBJECT = "Lala, the pet king penguin who walked to the fishmonger in Japan with a rucksack on its back"
PARTS = {"nucleus": "Heathasgonein", "membrane": "Abitoverdressed", "cytoplasm": ("Minnow", "even"), "sky": "Shallows"}
ORIGIN = {
    "maker": "a living king penguin, and a fish shop",
    "today": "the man who does the zip",
    "needs": "a street by the sea in Japan, in July, at about eleven",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STREET, STRAPS, PENGUIN = W.TEAMS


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


def penguin(w):
    c = at(0, -60, -200); R = np.array([880, 880, 420])                    # she doesn't look round
    for i, d in enumerate(W.fibonacci(2100)):
        g = np.array([d @ X, d @ Y, d @ Z]); p = c + at(*(g * R)) * (1 - 0.0) - at(g[0] * 360 * max(0, g[1]), 0, 0); w.part = "back"
        if 520 < np.linalg.norm(p) < 1106 and g[2] > -0.45:
            w.plate(p, W.unit(at(*(g / R))), Y, (46, 20, 50), W.BLUE if i % 19 == 0 else PENGUIN)
    N = curve([at(0, 560, -300), at(0, 700, -190), at(-20, 800, -90)], 640, 1000, 20); tube_(w, N, [(0, 300), (1, 190)], "neck", 40, 18, lambda t, f, i, q: STRAPS if i % 4 == 3 else PENGUIN, X)
    h = at(-20, 850, 60); f = W.unit(at(-0.93, 0.10, 0.36)); s, u = hd(w, h, f, (186, 168, 196), 400, (35, 18, 35), lambda i, d: W.BLUE if i % 17 == 0 else PENGUIN); w.part = "beak"; w.rod([hold(h + f * (190 + 22 * i) - u * (4 * i + 2 * (i > 6) * (i - 6) ** 2), 500, 1125) for i in range(12)], 74, 60, 22, lambda i, *_: W.BLUE if i < 3 else STRAPS if i % 3 else PENGUIN, taper=lambda t: 1.25 - 0.85 * t)
    for m in (-1, 1):                                                      # like somebody carrying two suitcases
        eye_(w, h + s * m * 150 + f * 78 + u * 48, W.unit(s * m + f * 0.5), u, 64, STREET); w.part = "patch"
        for i in range(12):
            a = i / 12 * math.tau; p = h + s * m * 166 - f * 50 - u * 20 + f * 56 * math.cos(a) + u * 72 * math.sin(a); w.plate(p, W.unit(s * m), u, (24, 28, 34), STRAPS)
        F = curve([at(m * 720, 420, 60), at(m * 880, 180, 200), at(m * 940, -120, 300), at(m * 900, -400, 330)], 620, 1100, 24); w.part = "flipper"; w.rod(list(F), 196, 40, 24, lambda i, *_: W.BLUE if i % 6 == 5 else PENGUIN, normal=W.unit(Z + X * m * 0.45), taper=lambda t: 1.15 - 0.75 * t)
        w.part = "foot"
        for g in range(-1, 2):
            rd(w, [at(m * 230 + g * (26 + 14 * k) - 40 * (m > 0), -800 - 12 * k, 20 + 34 * k + 130 * (m < 0)) for k in range(7)], 46, 34, 34, lambda k, *_: W.BLUE if k == 6 else STRAPS)
    for g in range(-2, 3):
        w.part = "tail"; rd(w, [at(44 * g, -640 - 40 * k, 40 + 26 * k) for k in range(5)], 40, 26, 42, lambda k, *_: W.BLUE if k == 2 else PENGUIN)


def pack(w):
    for m in (-1, 1):                                                      # she's got a little rucksack
        for x0 in (240,):
            z = lambda a: math.sqrt(max(0, 540 ** 2 - x0 ** 2)); L = [at(m * x0, z(0) * math.sin(math.radians(a)), z(0) * math.cos(math.radians(a))) for a in range(-78, 104, 3)]; w.part = "strap"; rd(w, L, 62, 26, 27, lambda i, *_: W.BLUE if i % 6 == 0 else STRAPS, normal=None) if False else [w.plate(p, W.unit(p), W.unit(np.cross(X, p)), (62, 46, 25), W.BLUE if i % 6 == 0 else STRAPS) for i, p in enumerate(L)]
        S = curve([at(m * 330, 440, 130), at(m * 360, 640, -60), at(m * 380, 560, -260)], 530, 900, 24); w.part = "strap"; w.rod(list(S), 66, 28, 24, lambda i, *_: W.BLUE if i % 4 == 0 else STRAPS)
    for i in range(48):                                                    # and he does the zip
        a = i / 48 * math.tau; o = ring(a, 1); p = o * 505 + Z * 210; w.part = "zip"; w.plate(p, W.unit(p), W.unit(np.cross(Z, o)), (32, 30, 50), W.BLUE if i % 2 else STRAPS) if math.sin(a) < 0.72 else None
    for q, x in enumerate((-190, 0, 200)):                                 # the other ones
        t = at(x * 0.7, 500, 240); d = W.unit(at(x * 0.0016, 1, 0.45)); w.part = "fish"; rd(w, [t + d * 24 * k for k in range(8)], 74, 34, 24, lambda k, *_: W.BLUE if k % 3 == 0 else STREET, normal=Z, taper=lambda t: 0.7 + 0.6 * math.sin(math.pi * min(1, t * 1.25)))
        for m in (-1, 1):
            rd(w, [t + d * (200 + 16 * k) + X * m * (16 + 22 * k) for k in range(3)], 34, 24, 25, STREET)


def street(w):
    for i in range(-10, 11):
        for j in range(-6, 13):
            p = at(84 * i, -905, 84 * j - 40)
            if np.linalg.norm(p) < 1104:
                w.part = "road"; w.plate(p, Y, X, (79, 18, 79), W.BLUE if i in (-5, 5) or (i == 0 and j % 2) else STREET)
    for m in (-1, 1):                                                      # it's at the end of the road
        for j in range(8):
            for k in range(7):
                p = at(m * 980, -700 + 92 * j, -520 + 92 * k + 0.0); w.part = "house"
                if 700 < np.linalg.norm(p) < 1100:
                    w.plate(p, X, Y, (86, 26, 86), W.BLUE if j % 3 == 1 and k % 2 else STREET)
        for j in range(5):
            w.part = "awning"; p0 = at(m * (900 - 34 * j), -120 - 22 * j, 330)
            for k in range(-3, 4):
                p = p0 + Z * 56 * k; w.plate(p, W.unit(at(-m * 0.5, 1, 0)), Z, (52, 24, 40), W.BLUE if k % 2 else STRAPS) if 560 < np.linalg.norm(p) < 1104 else None


def build(w):
    penguin(w)
    pack(w)
    street(w)
    B.first(w, "eye", "beak", "patch", "zip", "strap", "fish", "head", "neck", "flipper", "foot", "tail", "back", "awning", "house", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(-560, 860, 1080).tolist(), "target": at(-80, 760, -20).tolist(), "fov": 82},
    "side": {"pos": at(900, 160, 1000).tolist(), "target": at(160, 60, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Gull", "Time"), ("Crab", "Charge"), ("Tern", "Space"))]
HIVES = []
