"""The thymus, the school for white cells: five tall branching teachers standing round the core and holding hands, each putting out cards on the ends of its arms, a river of round pupils going in and out between them, most of them quietly falling apart, and a few going out by the one door in the middle.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nineteenfail"
SEED = 2531
NAME = "Most of You Will Not Pass"
DESCRIPTION = "This is a school. It is behind your breastbone and it was at its busiest when you were about eleven. Everybody starts at the outside and works in. The tall ones with all the arms are the teachers, and each of them is holding up a card with a small piece of you on it, a bit of eye, a bit of kidney, a bit of toe, and all they ever say is, who is this? If you cannot tell, you fail. If you know, but you want to fight it, you fail faster. Fly in and out of the arms with the class. Nineteen out of twenty do not pass, and they do not make a fuss, they come apart in tidy pieces and somebody sweeps up. The one that passes goes out by the door at the bottom and spends forty years walking round you, leaving you alone. That is the whole exam. Leaving you alone."
ORIGIN = {
    "maker": "a body that needed guards and had been bitten by some",
    "today": "the middle of the morning, two million pupils in, a hundred thousand out",
    "needs": "a teacher with a lot of hands, a card from every part of you, and a hard heart",
}
TEACH, PUPIL, CARD = (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1])
UP = np.array([0.0, 1.0, 0.0])
N = 5


def place(i):
    a = math.tau * i / N + 0.22
    return np.array([math.cos(a), 0, math.sin(a)]), a


def teachers(w):
    """Each a tall soft pillar bowed round the core, with arms that reach the next one and arms that hold up cards."""
    for i in range(N):
        o, a = place(i)
        side = np.array([-math.sin(a), 0, math.cos(a)])
        line = [o * (690 + 74 * math.sin(3 * u + i) * (1 - abs(u))) * math.cos(u * 0.98) + UP * 860 * math.sin(u * 0.98) + side * 46 * math.sin(2.4 * u + i * 2) for u in np.linspace(-0.93, 0.93, 34)]
        for j in range(1, 33):
            g = W.unit(line[j + 1] - line[j - 1])
            x = W.unit(o - g * (o @ g))
            y = np.cross(g, x)
            u = -0.93 + 1.86 * j / 33
            r = 40 + 52 * math.exp(-(u / 0.24) ** 2) + 14 * math.sin(j * 1.1 + i) ** 2
            m = max(6, int(math.tau * r / 42))
            for k in range(m):
                f = math.tau * (k + 0.5 * (j % 2)) / m
                d = x * math.cos(f) + y * math.sin(f)
                w.part = "teacher"
                w.plate(line[j] + d * r, d, g, (math.tau * r / m * 0.9, 8, np.linalg.norm(line[j + 1] - line[j]) * 0.92), TEACH if (j * 3 + k * 5) % 17 else W.BLUE)
        c = line[17] + o * 104                                               # a wide face on the outside: a nucleus
        for d in W.fibonacci(26):
            if d @ o > -0.2:
                w.part = "face"
                w.plate(c - o * 46 + d * 66, d, W.tangent_pair(d)[0], (34, 11, 34), W.BLUE)
        for u0, lift in ((-0.52, -0.10), (0.05, 0.16), (0.58, 0.05)):        # hands held with the next one
            o2, a2 = place(i + 1)
            pts = []
            for t in np.linspace(0, 1, 13):
                b = a + (a2 - a if a2 > a else a2 + math.tau - a) * t
                h = u0 + lift * math.sin(math.pi * t)
                pts.append((np.array([math.cos(b), 0, math.sin(b)]) * math.cos(h * 0.98) + UP * 1.18 * math.sin(h * 0.98)) * (706 + 20 * math.sin(math.pi * t)))
            for q in range(1, 12):
                thick = 13 + 20 * abs(q / 12 - 0.5) ** 1.4 * 2
                g = W.unit(pts[q + 1] - pts[q - 1])
                n = W.unit(pts[q])
                s = np.cross(g, n)
                far = np.linalg.norm(pts[q + 1] - pts[q])
                w.part = "held hand"
                for k in range(4):
                    f = math.tau * (k + 0.5) / 4
                    d = n * math.cos(f) + s * math.sin(f)
                    w.plate(pts[q] + d * thick, d, g, (thick * 1.5, 7, far * 0.93), TEACH)


def cards(w):
    """Every teacher holds up its cards: a stalk, a square frame, and a small different picture in each."""
    for i in range(N):
        o, a = place(i)
        side = np.array([-math.sin(a), 0, math.cos(a)])
        for k in range(6):
            u = (-0.66, -0.36, -0.12, 0.24, 0.42, 0.74)[k]
            s = 1 if (k + i) % 2 else -1
            root = o * 720 * math.cos(u) + UP * 850 * math.sin(u) + side * s * 40
            d = W.unit(o * 0.72 + side * s * 0.8 + UP * 0.25 * math.sin(k * 2 + i))
            p = root + d * (150 + 26 * math.sin(k * 3 + i))
            if np.linalg.norm(p) > 1080:
                p = p * 1080 / np.linalg.norm(p)
            w.part = "stalk"
            w.rod([root + (p - root) * t for t in (0.05, 0.4, 0.72, 0.9)], 13, 13, 44, TEACH)
            n = d
            x = W.unit(np.cross(UP, n))
            y = np.cross(n, x)
            for q in range(4):
                e, g = ((x, y), (y, x), (-x, y), (-y, x))[q]
                w.part = "card"
                w.plate(p + e * 51, n, g, (16, 20, 112 if q % 2 else 86), CARD)
            kind = (i * 6 + k) % 6
            for r in range(5):
                for c in range(5):
                    dx, dy = c - 2, r - 2
                    on = (abs(dx) + abs(dy) in (0, 2), dx * dx + dy * dy in (4, 5, 0), dy == round(1.4 * math.sin(dx * 1.6)), abs(dx) == abs(dy), dx % 2 == 0 and dy < 2, dy == 2 - abs(dx) or dy == -abs(dx))[kind]
                    if on:
                        w.part = "picture"
                        w.plate(p + x * dx * 17 + y * dy * 17 + n * 3, n, y, (15, 14, 15), W.BLUE)


def pupil(w, c, r, look, i):
    """A small round cell, with the short feelers it asks with."""
    for d in W.fibonacci(14):
        w.part = "pupil"
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * 0.80, 11, r * 0.80), PUPIL if d @ look < 0.72 else W.BLUE)
    a, b = W.tangent_pair(look)
    for k in (-1, 1):
        w.part = "feeler"
        q = look * r + a * k * r * 0.5
        w.rod([c + q, c + q * 1.25 + look * 12, c + q * 1.35 + look * 26 + a * k * 12], 8, 8, 20, W.BLUE)


def failed(w, c, r, i):
    """One that did not pass: round pieces drifting off in a tidy group."""
    for j, d in enumerate(W.fibonacci(8)):
        q = c + d * r * (1.05 + 0.4 * ((j * 0.7549) % 1))
        w.part = "failed"
        for e in (d, -d):
            w.plate(q + e * 9, e, W.tangent_pair(d)[0], (19 + 6 * (j % 3), 9, 19 + 6 * (j % 3)), PUPIL if j % 3 else W.BLUE)


def river(w):
    """The class: weaving in and out of the teachers from the top to the bottom, thinner all the way."""
    n = 112
    for i in range(n):
        t = i / (n - 1)
        a = 0.22 + math.tau * 2.1 * t + math.pi / N
        h = 0.86 - 1.62 * t
        r = 730 + 190 * math.cos(N * (a - 0.22) / 2)
        r = max(r, 545)
        p = (np.array([math.cos(a), 0, math.sin(a)]) * math.cos(h) + UP * math.sin(h)) * r
        p = p + np.array([26 * math.sin(i * 2.4), 30 * math.sin(i * 1.7), 26 * math.cos(i * 2.9)])
        if not 500 < np.linalg.norm(p) < 1090:
            continue
        if t > 0.30 and i % 5 in ((0, 2, 4) if t > 0.62 else (0, 3)):
            failed(w, p, 34, i)
            if i % 5 == 0:
                continue
            p = p * 1.0 + UP * 62
        if t > 0.62 and i % 5 == 4:
            continue
        near = int(round((a - 0.22) / (math.tau / N))) % N
        look = W.unit(place(near)[0] * 700 * math.cos(h) + UP * 850 * math.sin(h) - p + 1e-6)
        pupil(w, p, 35 + 4 * math.sin(i * 1.3), look, i)


def door(w):
    """The way out at the bottom: a round doorway, and the few who are through it."""
    c = np.array([0.0, -760.0, 0.0])
    for r, h, m, col in ((206, 0, 26, CARD), (240, 26, 30, W.BLUE), (274, 58, 34, CARD), (306, 98, 38, W.BLUE)):
        for j in range(m):
            f = math.tau * (j + 0.5 * (m % 4 == 2)) / m
            d = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "door"
            w.plate(c + d * r + UP * h * 0.8, UP - d * 0.5, d, (math.tau * r / m * 0.88, 22, 40), col)
    for k, p in enumerate(((0, -830, 20), (70, -930, -30), (-50, -1030, 40))):
        pupil(w, np.array(p, float), 42, W.unit([math.sin(k * 2), -1, math.cos(k * 2)]), k)


def build(w):
    teachers(w)
    cards(w)
    river(w)
    door(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "teacher", "card", "picture", "pupil", "face", "door", "held hand", "stalk", "feeler", "failed")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([230, 260, -1090], [0, -20, 0], 96),
    "cards": eye([-620, 160, -900], [-120, 20, -300], 92),
    "door": eye([420, -950, -380], [-30, -760, 20], 96),
    "above": eye([-330, 980, -430], [40, 120, 60], 100),
}
PARTS = {"nucleus": "Nowtherace", "membrane": "Elevenofthem", "cytoplasm": ("Immunity", "layers"), "sky": "Bounceandagain"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Penguin", "Mass", 4), ("Starling", "Charge", 5), ("Hare", "Time", 3), ("Firefly", "Space", 5))]
HIVES = []
