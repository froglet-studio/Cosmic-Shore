"""An open car with the core in it and three people sitting very still, and a cheetah on the roof, looking in upside down.

It only wanted to see over the grass.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cheetahjeep"
SEED = 1603
NAME = "Has It Gone"
DESCRIPTION = "It's flat, there's nothing to get up on. There used to be a termite hill. So there's a car stops, and it's green, and it's got a nice flat roof, and it's warm. And it just gets up. It doesn't ask. It has a good look round, there's some gazelles over there, there's one with a limp. And underneath there's three people from Leicester. Nobody's breathing. She's got a sandwich halfway. He's been saving up for eleven years, he's got a camera round his neck with a lens like a drainpipe and he can't use it, it's too close, it's all just spots. And the driver says, very quiet, don't anybody touch the tail. Because it's hanging down. It's in the car. It's tapping him on the hat. And then there's a face comes over the edge, the wrong way up. It looks at her. It looks at the sandwich. And you could hear it purr, they do purr, it comes right down through the roof. It was up there forty minutes. She's still got the sandwich."
SUBJECT = "Cheetah lying on the roof of a safari jeep looking in at tourists in the Maasai Mara."
PARTS = {"nucleus": "Racingcar", "membrane": "Motorworks", "cytoplasm": ("Grain", "even"), "sky": "Hearth"}
ORIGIN = {
    "maker": "a living cheetah, and three people from Leicester",
    "today": "somebody who'd parked",
    "needs": "the Maasai Mara, just after lunch",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
JEEP, PEOPLE, CHEETAH = W.TEAMS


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


def cheetah(w):
    look = lambda t, f, i, q: W.BLUE if (2 * i + 3 * q) % 7 == 0 else CHEETAH
    P = curve([at(-520, 770, 110), at(-220, 800, 130), at(120, 780, 150), at(390, 770, 250), at(470, 690, 420), at(480, 560, 520)], 700, 920, 20); tube_(w, P, [(0, 128), (0.3, 116), (0.62, 132), (0.8, 96), (1, 74)], "cheetah", 34, 12, look, Y)
    c = at(480, 440, 560); f = W.unit(at(-0.12, 0.08, 0.99)); u = W.unit(-Y - f * (-Y @ f)); s = np.cross(u, f); w.part = "head"; ball(w, c, (s, u, f), (128, 118, 112), 280, (29, 14, 29), lambda i, d: W.BLUE if i % 9 == 0 else CHEETAH)
    w.part = "muzzle"; w.rod([c + f * (92 + 19 * i) - u * 34 for i in range(3)], 96, 68, 19, W.BLUE); w.part = "nose"; w.plate(c + f * 156 - u * 20, f, s, (40, 18, 30), PEOPLE)
    for m in (-1, 1):
        o = W.unit(f * 0.84 + s * m * 0.46 + u * 0.18); eye_(w, c + o * 124, o, u, 44, PEOPLE); w.part = "tear"; rd(w, [c + s * m * (44 + 5 * i) + f * (128 - 5 * i) - u * (4 + 20 * i) for i in range(5)], 14, 18, 20, PEOPLE); w.part = "ear"; rd(w, [c + s * m * (92 + 8 * i) + u * (92 + 19 * i) for i in range(3)], 60, 22, 21, lambda i, *_: W.BLUE if i == 1 else CHEETAH, normal=f, taper=lambda t: 1.1 - 0.5 * t)
        A = curve([at(300 + 190 * m, 740, 300), at(330 + 190 * m, 660, 440), at(330 + 200 * m, 520, 490)], 690, 990, 21)
        w.part = "paw"; w.rod(list(A), 62, 56, 21, lambda i, *_: W.BLUE if i > len(A) - 3 or i % 4 == 3 else CHEETAH)
    H = curve([at(-560, 760, 200), at(-330, 740, 330), at(-520, 700, 390)], 780, 990, 21); w.part = "haunch"; tube_(w, H, [(0, 96), (0.5, 82), (1, 44)], "haunch", 31, 12, look, Y)
    T = curve([at(-630, 740, 130), at(-800, 640, 160), at(-840, 400, 200), at(-790, 190, 260), at(-700, 110, 330)], 700, 1050, 24); w.part = "tail"; w.rod(list(T), 58, 54, 24, lambda i, *_: W.BLUE if i % 4 > 1 and i > len(T) * 0.5 else CHEETAH)


def jeep(w):
    for i in range(-9, 10):                                                # a nice flat roof
        for j in range(8):
            p = at(76 * i, 610 - 0.00008 * (76 * i) ** 2, -250 + 78 * j); w.part = "roof"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (72, 8, 72), W.BLUE if j in (0, 7) or i in (-9, 9) else JEEP)
    for x in (-700, 700):
        for z in (-240, 290):
            w.part = "post"; rd(w, [at(x + (20 if x < 0 else -20) * math.sin(math.pi * i / 15), 560 - 58 * i, z) for i in range(16)], 44, 44, 55, lambda i, *_: W.BLUE if i % 6 == 0 else JEEP)
    for i in range(-10, 11):
        for j in range(5):
            p = at(82 * i, -350 - 60 * j, 420 + 4 * j); w.part = "door"
            if np.linalg.norm(p) < 1105 and not any(math.hypot(82 * i - q, -350 - 60 * j + 640) < 196 for q in (-560, 560)):
                w.plate(p, Z, Y, (78, 10, 55), W.BLUE if j == 0 or i % 5 == 0 else JEEP)
    for q in (-560, 560):
        for i in range(20):
            a = i / 20 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "tyre"; p = at(q, -640, 420) + o * 148
            if np.linalg.norm(p) < 1110:
                w.plate(p, o, Z, (42, 38, 90), W.BLUE if i % 5 == 0 else PEOPLE)
        disc_(w, at(q, -640, 450), Z, 96, W.BLUE, "hub", 11, 22)
    for i in range(330):                                                   # a lot of grass
        a = i * W.GOLDEN; r = 800 * math.sqrt((i + 0.5) / 330); b1 = 2.3 * i; p = at(r * math.cos(a), -800 + 10 * math.sin(i), r * math.sin(a)); w.part = "grass"
        if np.linalg.norm(p) < 1090:
            w.plate(p, W.unit(at(math.cos(b1), 0.3, math.sin(b1))), W.unit(Y + at(math.cos(b1), 0, math.sin(b1)) * -0.3), (26, 11, 78), W.BLUE if i % 8 == 0 else JEEP)


def people(w):
    for q, (x, z, k) in enumerate(((610, 130, 270), (-590, 60, 270), (-440, 380, 230))):
        b = at(x, -330, z); f = W.unit(at(-x * 0.0008, 0.10, 1)); h, s = man_(w, b, k, f, PEOPLE, PEOPLE, "man%d" % q); w.part = "hat"
        for r, y in ((k * 0.30, 0.13), (k * 0.17, 0.19), (k * 0.15, 0.27)):
            n = 14
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + f * math.sin(a); p = h + Y * k * y + o * r * 0.8
                if 484 < np.linalg.norm(p) < 1120:
                    w.plate(p, Y if r > k * 0.2 else o, o if r > k * 0.2 else Y, (math.tau * r / n * 0.8, 14, k * 0.17 if r > k * 0.2 else k * 0.09), JEEP)
        for m in (-1, 1):
            w.part = "eyes"; w.plate(h + f * k * 0.175 + s * m * k * 0.062 + Y * k * 0.02, f, Y, (k * 0.075, 16, k * 0.09), W.BLUE)
    p = at(505, -150, 330); w.part = "sandwich"; w.plate(p, W.unit(Z + Y * 0.3), X, (84, 18, 60), W.BLUE); w.plate(p + Z * 26, W.unit(Z + Y * 0.3), X, (84, 18, 60), CHEETAH)


def build(w):
    cheetah(w)
    people(w)
    jeep(w)
    B.first(w, "nose", "eye", "tear", "muzzle", "ear", "head", "paw", "tail", "haunch", "cheetah", "eyes", "sandwich", "hat", "man0face", "man1face", "man2face", "man0", "man1", "man2", "post", "tyre", "hub", "door", "roof", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(440, 440, 1200).tolist(), "target": at(440, 500, 400).tolist(), "fov": 76},
    "people": {"pos": at(-300, -60, 1140).tolist(), "target": at(-420, -100, 200).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
