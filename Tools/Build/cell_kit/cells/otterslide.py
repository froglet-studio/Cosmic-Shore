"""Five otters on their tummies going down a slide in the snow that winds round the core, one after the other with their arms back.

They live at the bottom. They go up again on purpose.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "otterslide"
SEED = 1591
NAME = "They Could Have Walked"
DESCRIPTION = "You find the marks first. You're coming along the river in the snow, and there's feet, feet, feet, and then there's a long smooth line like somebody's been past with a tray. Feet, feet, feet, and a line. And people who know about it say it's the best way to get along, it saves the legs. Well, maybe. But there's a bank by the bridge, and there's a line down that, and it's gone to ice, it's been polished. And there's feet going up the side. There's a lot of feet going up the side. They've been at it since it got light. They run three steps and they put their arms back and down they go, on their tummies, with their chins up, and there's one goes over at the bend every time and does the last bit backwards. Straight in the water. And you'd think, well, that's them off fishing. And there's a head, and it looks at the bank. It gets out. It has a shake, and it joins the back of the queue."
SUBJECT = "Otters sliding down a snowy or muddy bank on their bellies into the water for fun."
PARTS = {"nucleus": "Pleasedonotgetup", "membrane": "Waterpark", "cytoplasm": ("Freshpowder", "even"), "sky": "Anglers"}
ORIGIN = {
    "maker": "living otters, and a bank by a bridge",
    "today": "somebody who joined the back of the queue",
    "needs": "a river in Wyoming, in January",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, BANK, OTTER = W.TEAMS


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


def track(t):
    """the slide: t from the top to the water"""
    a = math.radians(125 - 330 * t); r = 760 - 60 * t; z = 260 - 470 * t; return ring(a, r, z)


def frame_(t):
    p = track(t); f = W.unit(track(min(1.02, t + 0.01)) - track(t - 0.01)); o = W.unit(ring(math.radians(125 - 330 * t), 1)); n = W.unit(Z * 0.88 - o * 0.48); n = W.unit(n - f * (n @ f)); return p, f, n, np.cross(n, f)


def slide(w):
    N = 74
    for i in range(N):
        t = i / (N - 1); p, f, n, s = frame_(t)
        for j in range(-2, 3):
            v = j / 2; w.part = "slide"; q = p + s * v * 126 + n * (62 * v * v - 60); w.plate(q, W.unit(n - s * v * 0.75), f, (58, 17, 50), W.BLUE if j == 0 else SNOW)
        if i % 2 == 0:                                                     # a lot of feet going up the side
            o = W.unit(track(t)); q = p + W.unit(ring(math.radians(125 - 330 * t), 1)) * (205 + 14 * (i % 4 == 0)) - Z * 50; w.part = "print"
            if np.linalg.norm(q) < 1110:
                w.plate(q, Z, f, (22, 18, 30), W.BLUE)
    for k in range(4):
        for i in range(70):
            a = (i + 0.5 * (k % 2)) / 70 * math.tau; r = 790 + 78 * k; p = ring(a, r, -330 + 24 * math.sin(3 * a + k)); w.part = "bank"
            if np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(Z + ring(2.1 * i, 0.3)), ring(a, 1), (math.tau * r / 70 * 0.86, 18, 70), W.BLUE if (i + 3 * k) % 9 == 0 else BANK)


def otter(w, t, k, back=False):
    p, f, n, s = frame_(t); f1 = -f if back else f; s1 = np.cross(n, f1); c = p + n * k * 0.12; V = []
    for x in (-0.44, -0.1, 0.2, 0.44):
        q = track(min(1.0, max(0.0, t + (x if not back else -x) * k / 4300))) + n * (k * 0.12 + (k * 0.10 if x > 0.4 else 0)); V.append(q)
    P = curve(V, 500, 1090, k * 0.075); tube_(w, P, [(0, k * 0.10), (0.35, k * 0.165), (0.75, k * 0.145), (1, k * 0.10)], "otter", k * 0.085, 13, lambda a, g, i, q: W.BLUE if i % 5 == 4 else OTTER, n)
    d = W.unit(P[-1] - P[-3]); h = P[-1] + d * k * 0.12 + n * k * 0.07; w.part = "head"; ball(w, h, (s1, n, d), (k * 0.125, k * 0.105, k * 0.14), 34, (k * 0.085, 14, k * 0.085), lambda i, e: W.BLUE if e[1] < -0.55 else OTTER); w.part = "nose"; w.plate(h + d * k * 0.155, d, s1, (k * 0.05, 20, k * 0.08), BANK)
    for m in (-1, 1):
        w.part = "eye"; o = W.unit(s1 * m * 0.7 + n * 0.5 + d * 0.5); w.plate(h + o * k * 0.13, o, n, (k * 0.05, 18, k * 0.05), W.BLUE); w.part = "whisker"; rd(w, [h + d * k * 0.12 + s1 * m * k * (0.08 + 0.06 * i) for i in range(4)], 10, 10, k * 0.05, W.BLUE)
        w.part = "arm"; rd(w, [P[int(len(P) * 0.74)] + s1 * m * k * (0.13 + 0.045 * i) - d * k * 0.07 * i for i in range(5)], k * 0.075, 20, k * 0.07, lambda i, *_: W.BLUE if i == 4 else OTTER, normal=n); w.part = "leg"; rd(w, [P[2] + s1 * m * k * (0.11 + 0.035 * i) - d * k * 0.07 * i for i in range(5)], k * 0.08, 20, k * 0.07, lambda i, *_: W.BLUE if i == 4 else OTTER, normal=n)
    e = W.unit(P[0] - P[2]); w.part = "tail"; rd(w, [P[0] + e * k * (0.06 + 0.075 * i) + n * 3 * i for i in range(7)], k * 0.11, k * 0.07, k * 0.07, lambda i, *_: W.BLUE if i > 4 else OTTER, taper=lambda a: 1.2 - 0.8 * a)


def build(w):
    for t, b in ((0.05, False), (0.25, False), (0.46, False), (0.67, True), (0.88, False)):
        otter(w, t, 470, b)
    slide(w)
    B.first(w, "nose", "eye", "whisker", "head", "arm", "leg", "otter", "tail", "print", "slide", "bank")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "top": {"pos": at(-640, 700, 900).tolist(), "target": at(-300, 560, 120).tolist(), "fov": 88},
    "side": {"pos": at(980, -120, 520).tolist(), "target": at(600, 60, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Tern", "Time"), ("Kestrel", "Charge"), ("Crayfish", "Space"))]
HIVES = []
