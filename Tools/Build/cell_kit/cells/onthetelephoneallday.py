"""It is two men in a ball, and they are sitting on each other's feet.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onthetelephoneallday"
SEED = 2892
NAME = "He Drew It and Nobody Believed Him"
DESCRIPTION = "They were bolted in. The door had ten bolts on, and each of them was as big as your fist, and they did them up with a hammer, and that was the worst part, they said, the noise. It was a steel ball, and it was not as tall as a man, and there were two of them in it, and it was cold. And they went over the side on the end of a rope. It went green, and it went blue, and then it was a blue that he had not got a word for, and he kept trying to. Then it was black. And there were lights in it, and they were swimming about. He had a telephone. There was a lady on the deck at the other end, and he told her everything, all day, and she wrote it down. There is one with five rows of buttons lit up along its side. There is one as long as the boat. They went down half a mile. Nobody had ever been so far and come up again to say. So he told a painter, and she painted them all, and they are lovely. And nobody has ever seen some of those again. So either he made them up, or they are still down there, and they saw him and they did not care for it."
SUBJECT = "Bathysphere, William Beebe and Otis Barton, Bermuda 1934, deep sea dive, half mile down, unidentified fish"
ORIGIN = {
    "maker": "two men, ten bolts, half a mile of rope and a telephone",
    "today": "there is one with five rows of buttons, he says, have you got that",
    "needs": "a blue that nobody has got a word for",
}
STEEL, FISH, BOAT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

R = 545.0
HOLES = [(W.unit(np.array(v)), r) for v, r in (([0.0, 0.05, -1.0], 0.44), ([-0.86, 0.08, -0.72], 0.30), ([0.86, 0.08, -0.72], 0.30), ([0.62, 0.02, 0.8], 0.42))]


def glowfish(w, c, f, long, tall, dom, rows, lure=False):
    """One that he drew. Nobody has seen it since."""
    f = W.unit(f)
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    n = max(6, int(long / 30))
    for i in range(n):
        t = (i + 0.5) / n
        h = tall * (math.sin(math.pi * min(1, 0.10 + 0.92 * t)) ** 0.7)
        p = c + f * long * (0.5 - t) + s * 26 * math.sin(5 * t)
        k = max(1, int(h / 26))
        for j in range(-k, k + 1):
            q = p + u * h * j / k
            if fits(q, 425, 1170):
                w.part = "fish"
                w.plate(q, s, f, (h / k * 0.88, 15, long / n * 0.9), dom if abs(j) == k or i % 5 == 0 else W.BLUE)
        for j in range(rows):                                                # buttons
            q = p + u * h * (0.8 * (j + 0.5) / rows * 2 - 0.8)
            for e in (-1, 1):
                if i % 2 and i < n - 2 and fits(q + s * e * 17, 425, 1172):
                    w.part = "buttons"
                    w.plate(q + s * e * 18, s, u, (15, 9, 15), BOAT if dom is FISH else FISH)
    e0 = c + f * long * 0.40 + u * tall * 0.2
    for e in (-1, 1):
        for g in range(6):
            a = math.tau * g / 6
            v = e0 + s * e * 24 + (f * math.cos(a) + u * math.sin(a)) * 19
            if fits(v, 425, 1172):
                w.part = "fish eye"
                w.plate(v, s, -f * math.sin(a) + u * math.cos(a), (13, 11, 19), BOAT)
    for e in (-1, 1):
        for m in range(3):
            v = c - f * (long * 0.5 + 20 + 27 * m) + u * e * (12 + 21 * m) + s * 26 * math.sin(5.0)
            if fits(v, 425, 1172):
                w.part = "fish"
                w.plate(v, s, -f + u * e * 0.7, (18 + 7 * m, 10, 28), dom)
    if lure:
        for m in range(9):
            a = 0.26 * m
            v = c + f * (long * 0.36 + 105 * math.sin(a)) + u * (tall + 100 * (1 - math.cos(a)))
            if fits(v, 425, 1172):
                w.part = "lure"
                w.plate(v, s, f * math.cos(a) + u * math.sin(a), (11 if m < 8 else 32, 10 if m < 8 else 30, 26), dom if m < 8 else BOAT)


def build(w):
    for q in W.fibonacci(560):                                               # a steel ball, and it was not as tall as a man
        if any(math.acos(max(-1, min(1, q @ h))) < r for h, r in HOLES) or q[1] > 0.985:
            continue
        p = q * R
        band = abs(q[1]) < 0.05 or abs(q @ W.unit(np.array([1.0, 0, 0.3]))) < 0.045
        w.part = "ball"
        w.plate(p, q, np.cross(UP, q), (63, 18, 63), STEEL if band else W.BLUE)
    for k, (h, r) in enumerate(HOLES):                                       # three little windows, and a door
        e1, e2 = W.tangent_pair(h)
        for lay in range(3 if k < 3 else 2):
            rr = R * math.sin(r) + 14 - 16 * lay * (k < 3)
            n = round(math.tau * rr / 46)
            for i in range(n):
                g = math.tau * i / n
                o = e1 * math.cos(g) + e2 * math.sin(g)
                p = h * (R * math.cos(r) + 22 + 40 * lay) + o * rr
                if fits(p, 425, 1170):
                    w.part = "window"
                    w.plate(p, o, np.cross(h, o), (37, 22, math.tau * rr / n * 0.92), STEEL if lay != 1 else W.BLUE)
    h, r = HOLES[3]
    e1, e2 = W.tangent_pair(h)
    for i in range(10):                                                      # ten bolts, as big as your fist
        g = math.tau * i / 10
        p = h * 660 + (e1 * math.cos(g) + e2 * math.sin(g)) * 178
        w.part = "bolt"
        w.plate(p, e1 * math.cos(g) + e2 * math.sin(g), h, (38, 38, 58), BOAT)
    for rr in (0, 58, 116):
        n = max(1, round(math.tau * rr / 58))
        for i in range(n):
            g = math.tau * i / n
            o = e1 * math.cos(g) + e2 * math.sin(g)
            w.part = "door"
            w.plate(h * 640 + o * rr, h, o, (54, 24, 52), STEEL if rr == 58 else W.BLUE)
    for e in (-1, 1):                                                        # it had feet
        for m in range(-5, 6):
            p = np.array([e * 300.0, -640.0 + 5 * m * m * 0.7, 74.0 * m])
            w.part = "foot"
            w.plate(p, UP, Z, (74, 34, 68), STEEL if m % 2 else W.BLUE)
        for z in (-160, 160):
            for m in range(3):
                w.part = "foot"
                w.plate(np.array([e * (286.0 - 12 * m), -592.0 + 38 * m, z]), X, UP, (34, 26, 34), STEEL)
    for m in range(9):                                                       # on the end of a rope
        w.part = "rope"
        w.plate(UP * (585 + 40 * m), X, UP + X * 0.12, (27, 27, 36), BOAT if m % 2 else W.BLUE)
        g = 1.1 * m
        w.plate(UP * (585 + 40 * m) + np.array([math.cos(g), 0, math.sin(g)]) * 42, [math.cos(g), 0, math.sin(g)], [-math.sin(g), 0.9, math.cos(g)], (11, 11, 40), STEEL)
    c = np.array([0.0, 985.0, 0.0])                                          # and the boat, a long way up
    for m in range(-7, 8):
        wide = 116 * math.sqrt(max(0.06, 1 - (m / 8.2) ** 2))
        for j in range(-3, 4):
            a = j / 3 * 1.4
            p = c + X * 56 * m + Z * wide * math.sin(a) - UP * (74 * math.cos(a) - 0.6 * m * m)
            if fits(p, 440, 1174):
                w.part = "boat"
                w.plate(p, Z * math.sin(a) - UP * math.cos(a), X, (wide * 0.42, 15, 52), BOAT if abs(j) == 3 else W.BLUE)
    man(w, c + np.array([-170.0, -20, -30]), UP, -Z, FISH, 0.95, ((0.6, 0.9), (0.6, 0.2)), part="lady")
    for m in range(30):                                                      # the light that they had, and what there was in it
        for i in range(3 + m // 3):
            g = math.tau * i / (3 + m // 3) + m * 0.4
            p = np.array([0.0, 20.0, -565.0 - 20 * m]) + np.array([math.cos(g), math.sin(g), 0]) * (120 + 11.5 * m)
            if fits(p, 440, 1165):
                w.part = "light"
                w.plate(p, [math.cos(g), math.sin(g), 0], [math.cos(g) * 0.4, math.sin(g) * 0.4, -1], (8, 8, 23), BOAT if (i + m) % 2 else W.BLUE)
    glowfish(w, np.array([-560.0, -440.0, -640.0]), np.array([0.9, 0.12, 0.3]), 520.0, 92.0, FISH, 5)
    glowfish(w, np.array([700.0, 420.0, -470.0]), np.array([-0.85, -0.18, -0.4]), 330.0, 105.0, FISH, 2, True)
    glowfish(w, np.array([680.0, -420.0, -560.0]), np.array([-0.5, 0.35, -0.6]), 240.0, 70.0, FISH, 3)
    glowfish(w, np.array([-760.0, 380.0, -380.0]), np.array([0.7, -0.1, -0.6]), 280.0, 48.0, FISH, 1)
    glowfish(w, np.array([-120.0, -400.0, 860.0]), np.array([1.0, 0.05, 0.1]), 980.0, 84.0, FISH, 1, True)       # there is one as long as the boat
    glowfish(w, np.array([720.0, 160.0, 600.0]), np.array([-0.3, 0.3, 0.9]), 260.0, 80.0, FISH, 2, True)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "fish eye", "buttons", "lure", "lady", "bolt", "window", "door", "foot", "rope", "ball", "fish", "boat", "light")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 30, -1175], [0, -10, 0], 122),
    "fish": eye([-420, -300, -1090], [-460, -430, -500], 92),
    "door": eye([620, 160, 1000], [260, 0, 420], 96),
    "below": eye([420, -960, -520], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Highdive", "cytoplasm": ("Krill", "even"), "sky": "Lunchbreak"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
