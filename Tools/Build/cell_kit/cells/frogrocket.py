"""A frog in the middle of the sky with all its arms and legs out, the core for its tummy, and a rocket going up behind it.

It was sitting by a puddle. It's not sure what it did.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "frogrocket"
SEED = 1599
NAME = "It Wanted to Know What the Noise Was"
DESCRIPTION = "There's a pool by the launch pad. It's for the noise, they tip it all over the bottom so it doesn't shake itself to bits. And it's a nice pool, it's warm, there's flies. And there's a frog who thinks so. Well, it's a Friday night, it's the sixth of September, it's all quiet, there's some people on a beach with blankets. They're sending a thing to the moon to see if it's got any air. And they've got a camera on a stick that takes a picture when it hears a bang. And it hears a bang. And in the morning there's a man going through them, there's fire, and there's fire, and there's more fire, and he stops. He gets his glasses. There's the rocket going up, all lit, it's beautiful. And there's a frog. It's as high as a house, it's got its arms out, it's looking straight at him. They put it out to the newspapers, they said the frog is real, they said its condition is uncertain. It'd only gone out for a sit down."
SUBJECT = "The frog photobombing the NASA LADEE Minotaur rocket launch at Wallops Island in 2013, thrown up spreadeagled."
PARTS = {"nucleus": "Onewilldoit", "membrane": "Nearlyhadit", "cytoplasm": ("Leapyear", "comets"), "sky": "Moonwalkers"}
ORIGIN = {
    "maker": "a living frog, and a rocket to the moon",
    "today": "somebody who'd found a nice pool",
    "needs": "a launch pad at Wallops Island, 6 September 2013",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKY, ROCKET, FROG = W.TEAMS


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


def frog(w):
    for i, d in enumerate(W.fibonacci(560)):                               # the core for its tummy
        x, y, z = d @ X, d @ Y, d @ Z
        if z < 0.42 and not (z > 0.05 and y < -0.75):
            w.part = "back"; w.plate(d * 500, d, Y, (50, 7, 50), W.BLUE if i % 9 == 0 or (0.30 < z) else FROG)
    c = at(0, 640, 170); f = W.unit(at(0, 0.10, 1)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (290, 140, 170), 400, (36, 10, 36), lambda i, d: W.BLUE if d[1] < -0.5 or i % 15 == 0 else FROG)
    w.part = "mouth"; w.rod([c + s * 27 * k + f * (174 - 0.55 * k * k) - u * (34 - 0.5 * k * k) for k in range(-9, 10)], 20, 24, 27, ROCKET, normal=f)
    for m in (-1, 1):
        e = c + s * m * 176 + u * 126 + f * 50; w.part = "eyeball"; ball(w, e, (s, u, f), (84, 84, 84), 90, (28, 14, 28), lambda i, d: W.BLUE if d[2] > 0.5 else FROG); eye_(w, e + f * 98, f, u, 62, ROCKET)
        A = curve([at(380 * m, 470, 60), at(640 * m, 480, 90), at(730 * m, 580, 110), at(770 * m, 640, 130)], 560, 1090, 22); tube_(w, A, [(0, 88), (0.5, 62), (1, 46)], "arm", 27, 8, lambda t, g, i, q: W.BLUE if i % 6 == 5 else FROG, Z)
        L = curve([at(300 * m, -500, 40), at(700 * m, -330, 80), at(880 * m, -130, 100), at(820 * m, -430, 130), at(640 * m, -760, 150)], 560, 1050, 23); tube_(w, L, [(0, 130), (0.35, 104), (0.55, 62), (1, 44)], "leg", 28, 8, lambda t, g, i, q: W.BLUE if i % 6 == 5 else FROG, Z)
        for V, n, k in ((A, 4, 21), (L, 5, 30)):                           # all its fingers out
            e = V[-1]; d = W.unit(V[-1] - V[-4]); g = np.cross(Z, d)
            for j in range(n):
                a = (j - (n - 1) / 2) * 0.46; o = d * math.cos(a) + g * math.sin(a); F = [e + o * (40 + k * i) for i in range(5)]; F = [p for p in F if np.linalg.norm(p) < 1105]; w.part = "toe"; rd(w, F, 24, 20, k, lambda i, *_: FROG)
                if len(F) > 1:
                    w.part = "tip"; ball(w, F[-1] + o * 24, (d, g, Z), (22, 22, 20), 10, (24, 15, 24), lambda i, q: W.BLUE)


def rocket(w):
    b = at(-900, 250, -140); d = W.unit(at(0.10, 0.99, -0.05)); g = W.unit(np.cross(d, Z)); h = np.cross(g, d); w.part = "rocket"
    for i in range(-8, 6):
        r = 70 if i < 2 else 70 - 15 * (i - 1)
        for j in range(12):
            a = j / 12 * math.tau; o = g * math.cos(a) + h * math.sin(a); p = b + d * 46 * i + o * r
            if 500 < np.linalg.norm(p) < 1130:
                w.plate(p, o, d, (math.tau * r / 12 * 0.88, 24, 43), W.BLUE if i in (-3, 1) else ROCKET)
    e = b - d * 400; w.part = "plume"
    for i in range(95):                                                   # there's fire, and there's more fire
        t = ((i * 0.7549) % 1) ** 0.6; a = i * W.GOLDEN; r = 40 + 230 * t * t; p = e - d * 760 * t + (g * math.cos(a) + h * math.sin(a)) * r; p = p - Z * 60
        if 560 < np.linalg.norm(p) < 1110 and p @ Z < 160:
            k = 34 + 40 * t; w.plate(p, W.unit(g * math.cos(a) + h * math.sin(a) + d * 0.3), d, (k, 34, k * 1.3), W.BLUE if i % 4 == 0 else ROCKET)
    for i in range(260):
        a = i * W.GOLDEN; r = 620 * math.sqrt((i + 0.5) / 260); p = at(r * math.cos(a), -900 + 0.04 * r + 10 * math.sin(0.03 * r), r * math.sin(a)); w.part = "pool"
        if np.linalg.norm(p) < 1096:
            w.plate(p, Y, X, (60, 14, 60), W.BLUE if i % 8 == 0 else SKY)
    for q in range(16):                                                    # some people on a beach, and the smoke
        a = math.radians(22.5 * q); c = at(760 * math.cos(a), -760, 700 * math.sin(a)); w.part = "smoke"
        if np.linalg.norm(c) < 1060:
            ball(w, c, (X, Y, Z), (90, 64, 90), 40, (44, 16, 44), lambda i, d: W.BLUE if d[1] > 0.6 else SKY)


def build(w):
    frog(w)
    rocket(w)
    B.first(w, "eye", "eyeball", "mouth", "head", "tip", "toe", "arm", "leg", "back", "rocket", "plume", "smoke", "pool")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 700, 1160).tolist(), "target": at(0, 620, 200).tolist(), "fov": 84},
    "rocket": {"pos": at(700, 300, 700).tolist(), "target": at(-560, 300, -420).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Mass"), ("Dragonfly", "Time"), ("Tern", "Charge"), ("Gull", "Space"))]
HIVES = []
