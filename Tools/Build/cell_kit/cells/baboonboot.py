"""The back of a car with the boot open and three baboons in it, and the core's in with the shopping.

They'd only stopped to look at the baboons.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "baboonboot"
SEED = 1708
NAME = "They Have Left the Lettuce"
DESCRIPTION = "It says on the sign. It says keep your boot shut. And it's a nice day, they've done a big shop, they've got it all in the back, and they've pulled over because there's baboons. They're only sat on a wall. They're doing each other's hair. And he's said, I'll just get the camera, it's in the boot. Well. The big one's walked over. He didn't even run. He's walked over and he's got in. And the other two have come round the sides. And they know what they're doing, they've got a system, they've got one passing and one stacking. They've had the bread, they've had the bananas, they've had a dozen eggs and they did not break one. And there's a baby one sat on the roof with a yoghurt. And he's stood there with the camera. He's got some lovely pictures. And they've gone. And there's just a lettuce, in the middle of the boot, on its own. They'd smelled it and they'd put it back."
SUBJECT = "Chacma baboons raiding the open boot of a car for shopping, bread and bananas, one passing and one stacking"
PARTS = {"nucleus": "Itisdeceptivelyspacious", "membrane": "Roots", "cytoplasm": ("Orchard", "even"), "sky": "Itranatme"}
ORIGIN = {
    "maker": "three living baboons, and a big shop",
    "today": "a man with some lovely pictures",
    "needs": "a lay-by near Cape Point, on a Sunday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAR, SHOPPING, BABOON = W.TEAMS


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


def baboon(w, c, f, k, q, seat):
    """one of them, with a face like a dog and a coat like a cape"""
    f = W.unit(f); s, u = hd(w, c, f, (118 * k, 116 * k, 112 * k), int(190 * k), (34, 26, 34), lambda i, d: W.BLUE if i % 15 == q else BABOON); w.part = "muzzle"; w.rod([hold(c + f * (104 * k + 21 * i) - u * (18 + 3 * i), 500, 1114) for i in range(6 if k > 0.9 else 4)], 90 * k, 84 * k, 21, lambda i, *_: CAR if i == (5 if k > 0.9 else 3) else W.BLUE if i % 3 == 1 else SHOPPING, taper=lambda t: 1.15 - 0.35 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 46 * k + u * 40 * k + f * 100 * k, W.unit(f + s * m * 0.25), u, 40 * k, CAR); w.part = "mane"
        for g in range(6):
            o = W.unit(s * m * math.cos(0.42 * g - 0.7) + u * math.sin(0.42 * g - 0.7) - f * 0.35); rd(w, [c + o * (124 * k + 23 * i) for i in range(4)], 48, 28, 23, lambda i, *_: W.BLUE if i == 3 else BABOON, normal=f, taper=lambda t: 1.1 - 0.5 * t)
    P = curve(seat, 520, 1010, 22); tube_(w, P, [(0, 104 * k), (0.5, 146 * k), (1, 120 * k)], "baboon", 40, 20, lambda t, f1, i, v: W.BLUE if i % 6 == 5 else BABOON, Z)
    return s, u


def raid(w):                                                               # the big one's walked over, he didn't even run
    baboon(w, at(-20, 730, 230), at(-0.16, -0.16, 0.97), 1.15, 0, [at(-10, 640, 60), at(0, 540, -170), at(0, 380, -400)])
    baboon(w, at(-700, 320, 330), at(0.42, -0.10, 0.90), 1.0, 1, [at(-730, 190, 260), at(-770, -60, 210), at(-740, -330, 200)]); baboon(w, at(700, 300, 330), at(-0.42, -0.06, 0.90), 1.0, 2, [at(730, 180, 260), at(770, -70, 210), at(740, -330, 200)])
    for m in (-1, 1):                                                      # one passing and one stacking
        A = curve([at(180 * m, 580, 160), at(400 * m, 500, 330), at(430 * m, 300, 430)], 530, 900, 21); w.part = "arm"; w.rod(list(A), 72, 64, 21, lambda k, *_: W.BLUE if k % 5 == 4 else BABOON); A = curve([at(700 * m, 110, 330), at(640 * m, -60, 480), at(470 * m, -120, 540)], 560, 960, 21); w.rod(list(A), 66, 60, 21, lambda k, *_: W.BLUE if k % 5 == 4 else BABOON)
        w.part = "tail"; rd(w, list(curve([at(740 * m, -390, 160), at(900 * m, -420, 60), at(960 * m, -160, -40)], 600, 1100, 25)), 40, 40, 25, lambda k, *_: W.BLUE if k % 5 == 4 else BABOON)
    w.part = "bread"; rd(w, list(curve([at(-560, -20, 560), at(-420, 40, 600), at(-300, 250, 560)], 560, 1000, 24)), 78, 72, 24, lambda k, *_: W.BLUE if k % 3 == 1 else SHOPPING)
    for g in range(4):
        w.part = "banana"; rd(w, [at(380 + 46 * g + 14 * math.sin(0.5 * k), 260 - 24 * k, 520 + 14 * g + 26 * math.sin(0.5 * k)) for k in range(7)], 34, 36, 25, lambda k, *_: W.BLUE if k in (0, 6) else SHOPPING, taper=lambda t: 0.75 + 0.5 * math.sin(3 * t))


def car(w):
    for i in range(-9, 10):                                                # he'd only got it open for the camera
        for j in range(8):
            p = at(70 * i, 560 + 60 * j - 0.0002 * (70 * i) ** 2, -560 + 26 * j); w.part = "lid"
            if 540 < np.linalg.norm(p) < 1104:
                w.plate(p, W.unit(Z - Y * 0.4), Y, (65, 12, 56), W.BLUE if j == 0 or abs(i) == 9 else CAR)
        for j in range(4):
            p = at(74 * i, -470 - 62 * j, 420 + 14 * (j > 0)); w.part = "bumper"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Z, Y, (69, 34, 57), W.BLUE if j == 1 else SHOPPING if abs(i) > 7 and j == 0 else CAR)
        for j in range(9):
            p = at(74 * i, -470, 360 - 72 * j); w.part = "boot"
            if 505 < np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (69, 9, 67), W.BLUE if i % 6 == 0 else CAR)
    for m in (-1, 1):
        for j in range(6):
            for k in range(9):
                p = at(690 * m, -410 + 66 * j, 330 - 74 * k); w.part = "flank"
                if 540 < np.linalg.norm(p) < 1100 and (k > 2 or j < 1):
                    w.plate(p, X, Y, (69, 12, 61), W.BLUE if j == 5 else CAR)
        c = at(470 * m, -790, 300); w.part = "wheel"
        for j in range(4):
            for i in range(20):
                a = i / 20 * math.tau; o = Y * math.cos(a) + Z * math.sin(a); p = c + o * 116 + X * 34 * (j - 1.5); w.plate(p, o, X, (32, 34, 31), W.BLUE if i % 5 == 0 else CAR) if np.linalg.norm(p) < 1106 else None
    for q, (x, z, h) in enumerate(((-330, 200, 4), (-160, 480, 3), (260, 420, 4), (420, 130, 3), (60, 520, 2))):
        for j in range(h):
            for i in range(12):
                a = i / 12 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(x, -425 + 44 * j, z) + o * 62; w.part = "bag"; w.plate(p, o, Y, (28, 56, 40), W.BLUE if j == h - 1 else SHOPPING) if np.linalg.norm(p) > 505 else None
    man_(w, at(820, -700, 480) * 0.93, 330, W.unit(at(-0.6, 0.75, 0.2)), SHOPPING, BABOON, "man")


def build(w):
    raid(w)
    car(w)
    B.first(w, "eye", "muzzle", "head", "mane", "arm", "bread", "banana", "baboon", "tail", "bag", "lid", "bumper", "boot", "flank", "wheel", "manface", "man")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-240, 720, 1240).tolist(), "target": at(-20, 560, 160).tolist(), "fov": 80},
    "stack": {"pos": at(820, 220, 1120).tolist(), "target": at(420, 40, 260).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Protea", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
