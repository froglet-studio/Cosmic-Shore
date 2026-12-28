"""Nobody has wound it since the winter.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nobodyhaswoundit"
SEED = 2826
NAME = "It Knows How Long It Has Been"
DESCRIPTION = "There is a bone, and it wants to know how old it is. It has got a clock in it. Everything that eats has got one, and when you have your dinner it is being wound. There is an odd sort of carbon that comes down from the top of the sky, and gets in the leaves, and then it is in the cow, and it is in you. And one after another they go off. They go off all the time, but you have had your tea so it is made up again. Then one day you do not have any tea. And from then on nobody winds it. Half of them have gone in five thousand seven hundred and thirty years. Half of what is left goes in the next. You can sit beside a bone with a very good ear and hear one go. So this is a man who had bread and cheese on a Tuesday, and it was the last Tuesday but one of the winter, and there were wolves."
SUBJECT = "Radiocarbon dating, carbon-14 decay in bone, half life 5730 years, Willard Libby, cosmic rays make radiocarbon, archaeology, beta decay to nitrogen, dating a skeleton"
ORIGIN = {
    "maker": "a man who had bread and cheese on a Tuesday",
    "today": "five thousand seven hundred and thirty years, so half of them have gone",
    "needs": "somebody with a very good ear",
}
BONE, TURN, CLOCK = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
IN = W.unit(np.array([0.14, 0.22, -0.97]))        # you look down on him like this
A = W.unit(np.cross(IN, UP))
B = np.cross(A, IN)
R = 770.0


def at(r, g, y=0.0):
    """Round the core, by degrees. He was laid on his side with his knees up."""
    a = math.radians(g)
    return A * r * math.cos(a) + B * r * math.sin(a) + IN * (y + (150 if abs(r) > 60 else 0))


def bone(w, a, b, r, knob=1.5):
    """A long one, with a knuckle at each end."""
    w.part = "bone"
    d = W.unit(b - a)
    T.limb(w, [a, (a + b) / 2, b], r, CLOCK, 27)
    s = np.cross(d, IN)
    for p in (a, b):
        for e in (-1, 1):
            for q in W.fibonacci(12):
                c = p + s * r * 0.8 * e + q * r * knob
                if fits(c, 455, 1165):
                    w.plate(c, q, W.tangent_pair(q)[0], (r * 0.98, 10, r * 0.98), CLOCK if q @ d < 0.6 else W.BLUE)


def skull(w, c, f, k):
    u = np.cross(IN, f) * (1 if np.cross(IN, f) @ c > 0 else -1)
    s = np.cross(u, f)
    for q in W.fibonacci(150):
        a, b, z = q @ f, q @ u, q @ s
        if a > 0.55 and -0.28 < b < 0.24 and 0.13 < abs(z) < 0.66:           # eyes
            continue
        if a > 0.8 and abs(z) < 0.12 and -0.5 < b < -0.22:                   # nose
            continue
        p = c + (f * a * 112 + u * b * 100 + s * z * 92) * k
        w.part = "skull"
        w.plate(p, W.unit(f * a / 112 + u * b / 100 + s * z / 92), u, (25 * k, 11, 25 * k), BONE if b > -0.4 else W.BLUE)
    for row, y in ((0, -84), (1, -112)):                                     # teeth
        for i in range(-3, 4):
            w.part = "teeth"
            w.plate(c + (f * (92 - 5 * i * i * 0.9) + u * y + s * 18 * i) * k, f + s * 0.18 * i, u, (15 * k, 12, 21 * k), W.BLUE)
    for i in range(-5, 6):                                                   # and a jaw
        g = 0.32 * i
        w.part = "skull"
        w.plate(c + (f * (88 * math.cos(g) - 8) - u * (140 - 5 * abs(i)) + s * 88 * math.sin(g)) * k, f * math.cos(g) + s * math.sin(g), s * math.cos(g) - f * math.sin(g), (30 * k, 13, 25 * k), BONE)


def build(w):
    skull(w, at(830, 131, 40), W.unit(at(-0.55, 128) + at(0.9, 128 + 90) + IN * 0.95), 1.95)
    n = 25                                                                   # his back, all down one side
    for i in range(n):
        g = 102 - 158 * (i + 0.5) / n
        o, t = at(1, g), at(1, g - 90)
        for z in (0, 1, 2):
            w.part = "spine"
            w.plate(at(905 + 32 * z, g), o, t, (74 - 18 * z, 26, 45 - 9 * z), BONE if z < 2 else W.BLUE)
        for e in (-1, 1):
            w.part = "spine"
            w.plate(at(905, g, 66 * e), IN, o, (36, 17, 58), BONE)
        if 2 < i < 15:                                                       # ribs, both sides
            for e in (-1, 1):
                long = 1.0 - 0.07 * abs(i - 8)
                for m in range(9):
                    h = 0.20 + 2.15 * long * m / 8
                    p = at(905 - 190 * (1 - math.cos(h)) * long, g - 4.5 * m / 8, e * (30 + 190 * math.sin(h) * long))
                    if fits(p, 470, 1160):
                        w.part = "rib"
                        w.plate(p, IN * e * math.sin(h) - o * math.cos(h) * 0 + o * 0.4 * math.cos(h), -o * math.sin(h) + IN * e * math.cos(h), (29, 17, 50 * long), TURN if m % 4 else W.BLUE)
    hip = at(850, -68)
    for e in (-1, 1):
        for q in W.fibonacci(34):                                            # his hips
            p = hip + IN * 58 * e + A * q[0] * 86 + B * q[1] * 74 + IN * q[2] * 24
            if fits(p, 455, 1165):
                w.part = "hip"
                w.plate(p, W.unit(A * q[0] / 86 + B * q[1] / 74 + IN * q[2] / 24), W.tangent_pair(q)[0], (34, 14, 34), BONE)
        knee = at(740, -128 - 7 * e, 88 * e)
        heel = at(1010, -100 - 5 * e, 92 * e)
        bone(w, at(830, -80, 84 * e), knee, 32)
        bone(w, knee + at(38, -128), heel, 26)
        for m in range(5):
            w.part = "foot"
            w.plate(heel + at(1, -128 - 90) * -0 + W.unit(knee - hip) * (22 + 27 * m) + at(20, -110), IN, knee - hip, (40 - 3 * m, 15, 24), BONE if m % 2 == 0 else W.BLUE)
        shoulder = at(840, 88, 105 * e)
        elbow = at(660, 40 + 6 * e, 128 * e)
        hand = at(640, 112 + 5 * e, 150 * e)
        bone(w, shoulder, elbow, 26)
        bone(w, elbow, hand, 21)
    for i in range(5):                                                       # the key that nobody has turned
        w.part = "key"
        w.plate(at(1000 + 29 * i, 35), IN, at(1, 35), (22, 22, 27), TURN)
    for e in (-1, 1):
        for k in range(13):
            g = math.tau * k / 13
            p = at(1090, 35) + at(1, 125) * (47 * e + 40 * math.cos(g)) + at(1, 35) * 36 * math.sin(g)
            if fits(p, 455, 1168):
                w.part = "key"
                w.plate(p, IN, at(1, 125) * -math.sin(g) + at(1, 35) * math.cos(g), (21, 25, 21), TURN)
    rng = np.random.default_rng(5730)
    laid = []
    while len(laid) < 34:                                                    # the clocks. Half of them have gone off
        p = W.unit(rng.normal(size=3)) * rng.uniform(560, 1090)
        if any(np.linalg.norm(p - q) < 200 for q in laid):
            continue
        laid.append(p)
    for i, p in enumerate(laid):
        gone = i % 2
        k = 1.0
        for q in W.fibonacci(16):
            if gone and q[1] > 0.1:
                continue
            w.part = "gone" if gone else "clock"
            w.plate(p + q * 31, q, W.tangent_pair(q)[0], (22, 10, 22), W.BLUE if gone else CLOCK)
        if gone and i % 4 == 1:                                              # and one has only just
            o = W.unit(rng.normal(size=3))
            for m in range(5):
                if fits(p + o * (62 + 40 * m), 460, 1160):
                    w.part = "tick"
                    w.plate(p + o * (62 + 40 * m), W.tangent_pair(o)[0], o, (11, 11, 26), TURN)
        elif not gone:
            o = W.unit(np.cross(W.unit(p), rng.normal(size=3)))
            v = np.cross(W.unit(p), o)
            for m in range(12):
                g = math.tau * m / 12
                w.part = "clock"
                w.plate(p + (o * math.cos(g) + v * math.sin(g)) * 55, W.unit(p), v * math.cos(g) - o * math.sin(g), (10, 11, 25), TURN if m % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "skull", "teeth", "spine", "hip", "bone", "foot", "rib", "key", "clock", "gone", "tick")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 140, -1165], [0, 0, 0], 118),
    "skull": eye([-120, 420, -1070], [-420, 560, -100], 88),
    "ribs": eye([330, 220, -1080], [800, 120, 0], 92),
    "side": eye([-1060, 300, -260], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Midnightcoach", "membrane": "Stalactites", "cytoplasm": ("Bone", "even"), "sky": "Well"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
