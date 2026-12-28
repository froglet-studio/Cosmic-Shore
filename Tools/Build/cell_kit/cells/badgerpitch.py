"""A badger digging up a football pitch, stood over the core, and the core's the ball.

It isn't after the ball. It's after what's under it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "badgerpitch"
SEED = 1810
NAME = "The Match Has Been Put Back to Never"
DESCRIPTION = "There's a village in Shropshire and they've got a football pitch, and they've got a feller who does the grass. He's done it thirty year. You could've played snooker on it. And he's come down of a Saturday morning with his flask, and he's opened the gate. And it's like the moon. There's turf rolled back, there's holes you could stand a bucket in. And it's all been done very carefully. It's done the one end first and then it's changed round. It was after the leatherjackets, a badger will do that. And you can't touch them, they've got more rights than you have. So he sat up, in his car. And it came out at ten past eleven. And it's gone straight to the penalty spot. And he watched it. And he said, do you know, he said, it's got a better touch than our number nine."
SUBJECT = "a badger digging up a football pitch for grubs"
PARTS = {"nucleus": "Hemeanttodothat", "membrane": "Itgoesonlikethat", "cytoplasm": ("Leaf", "even"), "sky": "Theyallwenthome"}
ORIGIN = {
    "maker": "a living badger who starts at one end and then changes round",
    "today": "a feller who has done the grass for thirty years",
    "needs": "a village in Shropshire",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PITCH, GOAL, BADGER = W.TEAMS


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


def badger(w):
    P = curve([at(-600, 500, 30), at(-380, 620, 50), at(-40, 680, 80), at(280, 620, 130)], 590, 900, 21); tube_(w, P, [(0, 132), (0.4, 214), (0.8, 186), (1, 150)], "body", 40, 18, lambda t, f, i, q: W.BLUE if math.cos(f) > 0.5 and (i + q) % 3 == 0 else BADGER, Z)
    c = at(470, 640, 370); f = W.unit(at(0.42, -0.42, 0.80)); s, u = hd(w, c, f, (178, 160, 176), 300, (35, 28, 35), lambda i, d: W.BLUE if abs(d[0]) < 0.24 and d[1] > -0.3 or abs(d[0]) > 0.78 else GOAL if 0.36 < abs(d[0]) < 0.66 and d[1] > -0.35 and d[2] > -0.3 else BADGER)
    for g in range(5):
        R = 84 - 10 * g
        for i in range(9):
            a = i / 9 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "snout"; w.plate(c + f * (164 + 27 * g) - u * 24 + o * R, o, f, (math.tau * R / 9 * 0.87, 26, 26), W.BLUE)
    lump(w, c + f * 300 - u * 20, s, u, f, (44, 34, 26), 12, 24, lambda i, d: GOAL, "nose")
    for m in (-1, 1):
        w.part = "eye"; w.plate(c + s * m * 92 + u * 48 + f * 146, W.unit(f + s * m * 0.5 + u * 0.2), u, (44, 40, 44), W.BLUE)
        for i in range(8):
            a = i / 8 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(c + s * m * 156 + u * 150 - f * 10 + o * 34, f, o, (27, 40, 34), W.BLUE if i % 2 else BADGER)
    for K in ((at(260, 540, 230), at(560, 330, 400), at(690, 60, 460), at(600, -260, 480)), (at(220, 520, 40), at(620, 380, 60), at(850, 200, 120), at(960, -20, 160)), (at(-500, 440, 150), at(-680, 200, 230), at(-700, -160, 260), at(-660, -560, 270)), (at(-560, 420, -60), at(-760, 160, -140), at(-740, -220, -170), at(-700, -580, -170))):
        L = curve(list(K), 540, 1010, 20); tube_(w, L, [(0, 128), (0.5, 90), (1, 66)], "leg", 33, 18, lambda t, f1, i, q: GOAL if t > 0.55 else BADGER, Z); d = W.unit(L[-1] - L[-3])
        for g in range(5):                                                 # they've got a shovel on each corner
            w.part = "claw"; rd(w, [L[-1] + d * (20 + 23 * k) + W.unit(np.cross(d, Z)) * 28 * (g - 2) + Z * (14 * k - 2 * k * k) for k in range(4)], 19, 30, 22, W.BLUE, taper=lambda t: 1.2 - 0.5 * t)
    w.part = "tail"; rd(w, [at(-720 - 26 * k, 470 - 10 * k, 20) for k in range(6)], 84, 70, 27, lambda k, *_: W.BLUE if k % 2 else BADGER, taper=lambda t: 1.1 - 0.5 * t)


def pitch(w):                                                              # you could've played snooker on it
    H = ((330, 300), (-240, 420), (-420, -120), (520, -200), (60, -420), (680, 60))
    for j in range(17):
        for i in range(21):
            x, z = -780 + 78 * i, -700 + 84 * j; p = at(x, -760, z); near = min(math.hypot(x - a, z - b) for a, b in H)
            if np.linalg.norm(p) < 1100 and near > 92:
                w.part = "grass"; w.plate(p, Y, X, (72, 20, 78), W.BLUE if i == 10 or abs(math.hypot(x, z) - 420) < 40 and near > 120 else PITCH)
    for q, (a, b) in enumerate(H):                                         # holes you could stand a bucket in
        for i in range(12):
            t = i / 12 * math.tau; o = X * math.cos(t) + Z * math.sin(t); w.part = "hole"; w.plate(at(a, -790, b) + o * 84, o, Y, (40, 28, 74), W.BLUE if i % 4 == 0 else PITCH)
        for i in range(7):                                                 # turf rolled back
            t = i / 7 * math.pi * 1.7; w.part = "turf"; v = X * math.cos(q) + Z * math.sin(q); w.plate(at(a, -700, b) + v * (150 - 40 * math.cos(t)) + Y * 42 * math.sin(t), W.unit(v * -math.cos(t) + Y * math.sin(t)), W.unit(np.cross(v, Y)), (33, 20, 130), W.BLUE if i == 6 else PITCH)
    for q in range(20):                                                    # and it's all got to go somewhere
        t = q * W.GOLDEN; v = W.unit(at(0.7 * math.cos(t) - 0.2, 1.0, 0.45 * math.sin(t))); p = at(400, -640, 470) + v * (90 + 250 * ((q * 0.7549) % 1)); w.part = "soil"; w.plate(p, v, W.unit(np.cross(v, Z)), (44, 34, 44), PITCH) if 560 < np.linalg.norm(p) < 1110 else None


def goal(w):
    for m in (-1, 1):
        w.part = "post"; rd(w, [at(700 * m, -720 + 56 * k, -560) for k in range(19)], 56, 56, 54, lambda k, *_: W.BLUE if k % 6 == 0 else GOAL)
    w.part = "post"; rd(w, [at(-670 + 56 * k, 330, -560) for k in range(25)], 56, 56, 54, lambda k, *_: W.BLUE if k % 6 == 0 else GOAL)
    for i in range(14):
        w.part = "net"; rd(w, [at(-624 + 96 * i, 290 - 68 * k, -690 - 40 * math.sin(k * 0.3)) for k in range(15)], 17, 20, 60, GOAL)
    for j in range(8):
        w.part = "net"; rd(w, [at(-576 + 96 * i, 240 - 112 * j, -700) for i in range(13)], 17, 20, 72, GOAL)
    h, s = man_(w, at(-930, -520, 420), 330, W.unit(at(0.85, 0.35, -0.1)), GOAL, GOAL, "man")
    w.part = "flag"; rd(w, [at(930, -640 + 44 * k, -280) for k in range(13)], 26, 26, 42, GOAL)
    slab(w, "flag", at(860, -110, -280), X * 130, Y * 100, 3, 3, ANY, lambda i, j: W.BLUE if (i + j) % 2 else GOAL, 40)


def build(w):
    badger(w)
    goal(w)
    pitch(w)
    B.first(w, "eye", "nose", "snout", "ear", "head", "claw", "leg", "tail", "body", "manface", "man", "flag", "post", "soil", "turf", "hole", "net", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 560, 1240).tolist(), "target": at(320, 440, 280).tolist(), "fov": 80},
    "holes": {"pos": at(-520, 300, 1080).tolist(), "target": at(-120, -420, 200).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
