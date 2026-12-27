"""It has been in, and it has come out, and the apple has not noticed yet.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "madetheappleexplode"
SEED = 2913
NAME = "It Has Not Heard the Bang Yet"
DESCRIPTION = "There is an apple, and it is on a stick. And there is a bullet, and it has just been through the apple, and it is over there. You can see the hole that it went in at. And you can see the hole that it came out of. And it is not a tidy hole, on this side or on that side, because some of the apple is coming out after it, and some of it is coming out at the front. That is the bit that nobody expected. It comes back out the way that the bullet came in. And the apple is still sitting there. It is still quite red. It is still very nearly an apple, for a very little bit longer. The bang has not got there. So it does not know. You could not see that, not ever, not if you looked all day with your eyes wide open. You would only see an apple, and then you would see a mess. But a man had a lamp that came on for a millionth of a second. He turned off all the lights, and it was quite dark, and he let the bang turn on the lamp. He did it with a banana as well, and a balloon, and a playing card. And they said to him, how do you make apple sauce at the college, and he said, well, like this."
SUBJECT = "Harold Edgerton Bullet Through Apple 1964, high speed flash photography, ballistic shock, microflash"
ORIGIN = {
    "maker": "a lamp that comes on for a millionth of a second",
    "today": "it is still quite red",
    "needs": "to be told",
}
SKIN, JUICE, BULLET = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def apple(q):
    """How far out the skin is, going that way. It goes in at the top, and a bit at the bottom."""
    y = q[1]
    r = 640 * (1 + 0.05 * y - 0.30 * max(0.0, y - 0.62) ** 1.2 * 2.4 - 0.26 * max(0.0, -y - 0.70) ** 1.2 * 2.0)
    g = math.atan2(q[2], q[0])
    return r * (1 + 0.022 * math.cos(5 * g) * (1 - 0.6 * y))


def build(w):
    for i, q in enumerate(W.fibonacci(1500)):
        side = 1 if q[0] > 0 else -1
        a = math.acos(min(1, abs(q[0])))                                     # how far it is from the hole
        g = math.atan2(q[1], q[2])
        rag = 0.24 + 0.07 * math.sin(5 * g + side) + 0.05 * math.sin(11 * g)
        front = q[2] < -0.80 and abs(q[1]) < 0.62                            # there is a bit out of the front so that you can see in
        if a < rag or front and (a > 1.05):
            continue
        r = apple(q)
        lift = 120 * math.exp(-(a - rag) / 0.10)                             # some of it is coming out after it
        n = W.unit(q - X * side * 1.6 * math.exp(-(a - rag) / 0.13))
        p = q * r + X * side * lift + UP * q[1] * lift * 0.3 + Z * q[2] * lift * 0.3
        if fits(p, 470, 1165):
            w.part = "skin"
            blush = math.sin(2.0 * g + 3 * q[0]) + 0.5 * q[1] > 0.25
            w.plate(p, n, np.cross(q, UP), (47, 15, 47) if not (blush or a < rag + 0.12) else (47, 13, 47), SKIN if blush or a < rag + 0.12 else W.BLUE)
    for side in (-1, 1):                                                     # and it is not a tidy hole, on this side or on that side
        for i in range(330 if side > 0 else 230):
            g = i * W.GOLDEN
            t = (i * 0.7549) % 1
            s = (i * 0.5698) % 1
            far = 40 + (330 if side > 0 else 250) * t
            wide = (165 + 260 * t ** 0.8) * (0.55 + 0.45 * s)
            o = np.array([0, math.cos(g), math.sin(g)])
            p = X * side * (640 + far) + o * wide
            if fits(p, 470, 1165):
                d = X * side * 1.0 + o * (0.5 + t)
                big = 1 - 0.6 * t
                w.part = "bits"
                w.plate(p, np.cross(d, o), d, (22 * big, 13 * big, 48 * big), JUICE if i % 3 else W.BLUE)
        for k in range(2):
            r = 215 + 70 * k
            for i in range(34 + 8 * k):
                g = math.tau * i / (34 + 8 * k)
                o = np.array([0, math.cos(g), math.sin(g)])
                long = 66 + 34 * math.sin(3.7 * i)
                p = X * side * (690 + 44 * k + long * 0.4) + o * (r + long * 0.25)
                if fits(p, 470, 1165):
                    w.part = "tear"
                    w.plate(p, o - X * side * 0.5, X * side + o * 0.6, (27, 10, long), SKIN if k == 0 else JUICE)
    c = np.array([1050.0, 30.0, -20.0])                                      # and it is over there
    prof = ((-74, 40), (-44, 46), (-14, 46), (16, 42), (46, 32), (74, 16))
    for x, r in prof:
        for i in range(12):
            g = math.tau * i / 12
            o = np.array([0, math.cos(g), math.sin(g)])
            p = c + X * x + o * r
            if fits(p, 440, 1174):
                w.part = "bullet"
                w.plate(p, o + X * (0.0 if x < 10 else 0.6), X, (math.tau * r / 12 * 0.92, 13, 29), BULLET)
    for m in range(9):                                                       # that is the way that it went
        x = -1130 + 33.0 * m
        p = np.array([x, -10.0, 10.0])
        if fits(p, 440, 1170):
            w.part = "way"
            w.plate(p, UP, X, (13, 13, 25), BULLET)
    for k in range(4):                                                       # and the bang is only just coming
        r = 250 + 105 * k
        n = 22 + 8 * k
        for i in range(n):
            g = math.tau * i / n
            o = np.array([0, math.cos(g), math.sin(g)])
            p = X * (-930 + 0.00035 * r * r + 12 * k) + o * r
            if fits(p, 480, 1168):
                w.part = "bang"
                w.plate(p, X, np.cross(X, o), (13, 12, math.tau * r / n * 0.5), BULLET if k % 2 == 0 else W.BLUE)
    for m in range(6):                                                       # a stalk, and a leaf
        t = m / 5
        p = np.array([28 * t * t * 2, 505 + 47.0 * m, 0])
        if fits(p, 440, 1165):
            w.part = "stalk"
            w.plate(p, Z, UP + X * 0.35 * t, (30, 30, 42), JUICE)
    for m in range(9):
        t = (m + 0.5) / 9
        half = 92 * math.sin(math.pi * t) ** 0.8
        for e in (-1, 1):
            p = np.array([70 + 330 * t, 690 + 190 * math.sin(1.9 * t), 0]) + Z * e * half * 0.55 + UP * half * 0.2
            if fits(p, 440, 1168):
                w.part = "leaf"
                w.plate(p, UP - X * 0.4 + Z * e * 0.35, Z, (35, 12, half * 0.98 + 4), JUICE if m % 3 else W.BLUE)
    for m in range(9):                                                       # it is on a stick
        for i in range(6):
            g = math.tau * i / 6
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = UP * (-655 - 47 * m) + o * 40
            if fits(p, 440, 1165):
                w.part = "stick"
                w.plate(p, o, UP, (37, 14, 43), BULLET if m % 4 == 0 else W.BLUE)
    for k in range(5):
        r = 90 + 62 * k
        n = round(math.tau * r / 60)
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = UP * -1040 + o * r
            if fits(p, 440, 1168):
                w.part = "stick"
                w.plate(p, UP, np.cross(UP, o), (56, 15, math.tau * r / n * 0.9), BULLET if k == 4 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bullet", "way", "tear", "skin", "stalk", "leaf", "bits", "bang", "stick")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, 0, 0], 122),
    "out": eye([520, 200, -1000], [860, 20, -40], 96),
    "in": eye([-720, 260, -860], [-600, 0, 0], 100),
    "above": eye([-200, 1100, -300], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Segments", "membrane": "Swirl", "cytoplasm": ("Windfalls", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
