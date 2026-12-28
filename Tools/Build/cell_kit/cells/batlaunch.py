"""The big tank off a rocket, open at the front with the core in it, and a bat holding on to the outside with one good wing.

It was looking for somewhere quiet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "batlaunch"
SEED = 1600
NAME = "It Had Found Somewhere to Hang On"
DESCRIPTION = "It's got a bad wing. You can see from how it's holding it. So it wants something nice and big to get hold of, that isn't going anywhere. And there's a tank. It's a hundred and fifty foot, it's lovely and rough, it's cold on one side and it's out of the wind. And it gets hold of it and it shuts its eyes. Well, there's eleven million people watching. There's a man in a white shirt with a headset, and he says, there's a bat on it. And they say, it'll go when it gets warm. So they do the numbers. And it doesn't go. Everybody's looking at the bottom, there's all the fire, there's the noise, you can feel it in your teeth nine miles off, and there's one camera on the side of it, and there it is. It's still got hold. It goes up past the tower, it's got its feet in and its ears flat, it never let go. There were seven people on that who'd trained for years, and there was one that hadn't."
SUBJECT = "Free-tailed bat with a broken wing clinging to the space shuttle Discovery's external tank at launch in March 2009, boosters."
PARTS = {"nucleus": "Turbine", "membrane": "Goodevening", "cytoplasm": ("Spark", "streams"), "sky": "Justacheckup"}
ORIGIN = {
    "maker": "a living bat, and something very big that was about to leave",
    "today": "somebody in a white shirt with a headset",
    "needs": "a launch pad in Florida, on 15 March 2009",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TANK, ROCKET, BAT = W.TEAMS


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


def tank(w):
    for j in range(24):
        y = -760 + 74 * j; r = 500 if y < 260 else 500 * math.sqrt(max(0.0, 1 - ((y - 260) / 760) ** 2)); n = max(7, int(math.tau * r / 80))
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = o * r + Y * y
            if not 492 < np.linalg.norm(p) < 1120 or (o @ Z > 0.45 and y < 400):
                continue
            w.part = "tank"; w.plate(p, W.unit(o + Y * (0.0 if y < 260 else 0.0012 * (y - 260))), Y, (math.tau * r / n * 0.88, 9, 66), W.BLUE if j % 5 == 0 or (j < 14 and i % 7 == 0) else TANK)
    for m in (-1, 1):
        c = at(740 * m, 0, -20)
        for j in range(17):
            y = -640 + 70 * j; r = 104 if j < 13 else 104 - 25 * (j - 12)
            for i in range(11):
                a = i / 11 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = c + Y * y + o * r; w.part = "booster"
                if np.linalg.norm(p) < 1120:
                    w.plate(p, o, Y, (math.tau * r / 11 * 0.88, 14, 62), W.BLUE if j in (3, 8, 12) else ROCKET)
        for i in range(60):                                                # and all the fire
            t = ((i * 0.7549) % 1); a = i * W.GOLDEN; p = c + Y * (-700 - 240 * t) + at(math.cos(a), 0, math.sin(a)) * (40 + 130 * t); w.part = "fire"
            if np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(at(math.cos(a), 0.3, math.sin(a))), Y, (40, 18, 66), W.BLUE if i % 3 == 0 else ROCKET)


def bat(w):
    def skin_(a, y, out):                                                  # on the outside of the tank
        r = 500 if y < 260 else 500 * math.sqrt(max(0.0, 1 - ((y - 260) / 760) ** 2)); return at(math.sin(a), 0, math.cos(a)) * (r + out) + Y * y
    c = skin_(0, 480, 120); f = W.unit(at(0, 0.86, -0.20)); n = W.unit(at(0, 0.25, 0.97)); s = np.cross(f, n); w.part = "body"; ball(w, c, (s, n, f), (100, 90, 180), 220, (31, 15, 31), lambda i, d: W.BLUE if i % 11 == 0 else BAT)
    h = c + f * 200 + n * 70; g = W.unit(at(0, -0.42, 0.91)); k = np.cross(g, s); k = k if k @ Y > 0 else -k; w.part = "head"; ball(w, h, (s, k, g), (124, 110, 104), 220, (29, 14, 29), lambda i, d: W.BLUE if i % 12 == 0 else BAT); w.part = "snout"; w.rod([h + g * (96 + 19 * i) - k * 26 for i in range(3)], 58, 46, 19, W.BLUE); w.part = "nose"; w.plate(h + g * 160 - k * 18, g, s, (30, 18, 44), ROCKET)
    for m in (-1, 1):
        eye_(w, h + g * 98 + s * m * 60 + k * 26, W.unit(g + s * m * 0.5), k, 38, ROCKET); w.part = "ear"; rd(w, [hold(h + s * m * (70 + 13 * i) + k * (70 + 32 * i) - g * 10, 480, 1118) for i in range(8)], 124, 18, 30, lambda i, *_: W.BLUE if i > 5 else BAT, normal=g, taper=lambda t: 1.15 - 1.0 * t)
        sx = 1 if s @ X > 0 else -1; good = m * sx > 0; A = 1.95 if good else 1.0
        for i in range(21 if good else 10):                                 # one good wing, right round the tank
            t = i / (20 if good else 9); a = m * sx * (0.20 + (A - 0.20) * t); top = 640 - 150 * t * t - (0 if good else 170 * t); low = (400 if abs(a) < 1.12 else -120) + 70 * abs(math.sin(math.pi * 2 * t)) + (0 if good else 40)
            for j in range(17):
                y = top - 48 * j; p = skin_(a, y, 34)
                if y > low and 480 < np.linalg.norm(p) < 1120:
                    w.part = "arm" if j == 0 else "wing"; o = at(math.sin(a), 0, math.cos(a)); w.plate(p + o * (22 if j == 0 else 0), W.unit(o + Y * (0.0 if y < 260 else 0.0012 * (y - 260))), Y, (62 if good else 50, 30 if j == 0 else 18, 44), W.BLUE if i % 4 == 0 and j else BAT)
        for q in range(3):
            w.part = "foot"; rd(w, [c - f * (190 + 20 * i) + s * m * (50 + 16 * q) + n * -20 for i in range(4)], 14, 14, 20, W.BLUE)


def build(w):
    bat(w)
    tank(w)
    B.first(w, "nose", "eye", "snout", "ear", "head", "body", "foot", "arm", "wing", "tank", "booster", "fire")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bat": {"pos": at(60, 700, 1180).tolist(), "target": at(0, 620, 420).tolist(), "fov": 84},
    "side": {"pos": at(900, 460, 680).tolist(), "target": at(200, 420, 200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Moth", "Time"), ("Tern", "Charge"), ("Beetle", "Space"))]
HIVES = []
