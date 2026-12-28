"""A sea cliff round the core with guillemots standing along it in rows, and the chicks stepping off.

They can't fly. That's not what they're for yet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "guillemotjump"
SEED = 1507
NAME = "Your Father Is Down There Somewhere"
DESCRIPTION = "It's three weeks old and it's about as big as an orange and it's lived all its life on a shelf. It's got no wings to speak of. It gets to about nine at night and there's a noise from the sea, it's four hundred feet down, and it's dark, and it's its father. He's shouting. There's a thousand fathers down there and they're all shouting. And it knows which one. It goes to the edge and has a look, and it goes back in. Then it goes to the edge. And then it's stepped off, it's got its feet out and its little arms out and it's coming down like something you'd drop. It bounces, sometimes. It gets up. And he's there, he comes over the water to it as fast as he can go, and they touch noses, and they turn round and swim to Norway. Its mother stays and tidies up."
SUBJECT = "Guillemot chicks jumping off a sea cliff to their fathers."
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Seacliff", "cytoplasm": ("Offthecliff", "even"), "sky": "Billfull"}
ORIGIN = {
    "maker": "living guillemots, and a long way down",
    "today": "somebody very small who's heard his father",
    "needs": "a cliff with a sea under it, at nine at night",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CHICK, CLIFF, BIRD = W.TEAMS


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


def bird(w, c, f, u, k, tag="bird", chest=True):
    s = np.cross(u, f); ok = lambda v: 484 < np.linalg.norm(v) < 1132
    if not (ok(c + u * k * 1.9) and ok(c - u * k)):
        return
    w.part = tag; ball(w, c, (s, u, f), (k * 0.50, k * 0.98, k * 0.50), 54, (k * 0.32, 30, k * 0.34), lambda i, d: CHICK if d[2] > 0.25 else BIRD)
    h = c + u * k * 1.28 + f * k * 0.10; w.part = tag + "head"; ball(w, h, (s, u, f), (k * 0.30, k * 0.30, k * 0.34), 26, (k * 0.24, 14, k * 0.24), lambda i, d: BIRD); w.rod([h + f * k * (0.36 + 0.15 * i) for i in range(4)], k * 0.18, k * 0.15, k * 0.15, lambda i, *_: W.BLUE if i == 3 else BIRD, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        w.part = tag + "eye"; w.plate(h + s * m * k * 0.30 + f * k * 0.10, s * m, u, (k * 0.13, 15, k * 0.13), W.BLUE)


def cliff(w):
    for k in range(5):                                                     # shelves
        y = 560 - 235 * k; r = 640 + 40 * abs(math.sin(1.7 * k)); n = 50
        for i in range(n):
            a = math.radians(152 + 236 * (i + 0.5) / n); q = 40 * math.sin(3 * a + 2 * k); o = at(math.cos(a), 0, math.sin(a)); R = math.sqrt(max(0, 1010 ** 2 - y * y)); r0 = min(r + q, R - 60)
            for j in range(3):
                p = o * (r0 + 62 * j) + Y * y; w.part = "shelf"
                if 500 < np.linalg.norm(p) < 1108:
                    w.plate(p, Y, o, (math.tau * (r0 + 62 * j) * 236 / 360 / n * 0.86, 5, 48), W.BLUE if j == 0 and i % 5 == 0 else CLIFF)
            for j in range(4):
                p = o * (r0 + 176 - 5 * j) + Y * (y - 40 - 50 * j); w.part = "rock"
                if 500 < np.linalg.norm(p) < 1108 and k < 4:
                    w.plate(p, W.unit(o + Y * 0.3 * math.sin(4 * i + j)), Y, (math.tau * r0 * 236 / 360 / n * 0.88, 4, 42), W.BLUE if (3 * i + j) % 13 == 0 else CLIFF)
            if i % 3 == 1 and 0 <= k < 4:                                  # standing along it
                turn = 0.5 * math.sin(2.7 * i + k); f = W.unit(-o + at(-math.sin(a), 0, math.cos(a)) * turn); bird(w, o * (r0 + 36) + Y * (y + 82), f, Y, 62 + 4 * math.sin(i))


def chick(w, c, f, u, k):
    s = np.cross(u, f)
    if not 500 < np.linalg.norm(c) < 1100:
        return
    w.part = "chick"; ball(w, c, (s, u, f), (k * 0.62, k * 0.72, k * 0.62), 56, (k * 0.34, 34, k * 0.34), lambda i, d: CHICK); h = c + u * k * 0.92 + f * k * 0.22; ball(w, h, (s, u, f), (k * 0.40, k * 0.38, k * 0.42), 26, (k * 0.28, 14, k * 0.28), lambda i, d: BIRD); w.part = "chickbit"; w.rod([h + f * k * (0.46 + 0.14 * i) for i in range(2)], k * 0.2, k * 0.17, k * 0.14, W.BLUE)
    for m in (-1, 1):                                                      # its little arms out
        w.part = "chickbit"; w.rod([c + s * m * k * (0.66 + 0.22 * i) + u * k * (0.22 + 0.13 * i) for i in range(4)], k * 0.36, 16, k * 0.22, lambda i, *_: W.BLUE if i == 3 else CHICK, normal=f); w.rod([c - u * k * (0.76 + 0.16 * i) + s * m * k * (0.26 + 0.10 * i) + f * k * 0.14 * i for i in range(3)], k * 0.2, k * 0.2, k * 0.17, BIRD)


def sea(w):
    for x, y, z, k, tip in ((470, 600, 430, 92, 0.3), (640, 250, 470, 104, -0.3), (-560, 470, 440, 88, 0.5), (-690, 60, 450, 100, 0.2), (560, -190, 560, 112, 0.6), (-470, -330, 600, 108, -0.5), (120, 700, 480, 84, 0.1)):
        u = W.unit(at(math.sin(tip), math.cos(tip), 0.25)); f = W.unit(at(-0.5 if x > 0 else 0.5, -0.4, 1)); f = W.unit(f - u * (f @ u)); chick(w, at(x, y, z), f, u, k)
    for i in range(-13, 14):
        for j in range(-11, 12):
            x, z = 78 * i + 39 * (j % 2), 78 * j; p = at(x, -760 + 20 * math.sin(0.014 * x + 0.02 * z), z); w.part = "sea"
            if np.linalg.norm(p) < 1098:
                w.plate(p, Y, X, (70, 4, 71), W.BLUE if (2 * i + 3 * j) % 7 in (0, 1) else CLIFF)
    for q in range(17):                                                    # and they're all shouting
        a = q * W.GOLDEN; r = 210 + 420 * math.sqrt((q + 0.5) / 17); c = at(r * math.cos(a), -690, 120 + r * math.sin(a)); f = W.unit(at(math.sin(q), 0, math.cos(1.3 * q))); u = Y; s = np.cross(u, f)
        if 560 < np.linalg.norm(c) < 1060:
            w.part = "father"; ball(w, c, (s, u, f), (34, 30, 66), 36, (24, 26, 24), lambda i, d: BIRD); h = c + f * 58 + Y * 56; ball(w, h, (s, u, f), (20, 20, 24), 14, (17, 13, 17), lambda i, d: BIRD); w.rod([h + W.unit(f + Y * 1.6) * (26 + 13 * i) for i in range(3)], 12, 12, 13, W.BLUE)


def build(w):
    sea(w)
    cliff(w)
    B.first(w, "chick", "chickbit", "birdeye", "birdhead", "bird", "father", "shelf", "rock", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "chick": {"pos": at(420, -60, 1130).tolist(), "target": at(560, -60, 480).tolist(), "fov": 66},
    "shelf": {"pos": at(-120, 340, 1060).tolist(), "target": at(-620, 420, -240).tolist(), "fov": 74},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Minnow", "Charge"), ("Fox", "Space"))]
HIVES = []
