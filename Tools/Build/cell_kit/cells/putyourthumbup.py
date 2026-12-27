"""It has not moved, and it is not where you left it.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "putyourthumbup"
SEED = 2845
NAME = "It Jumps When You Shut the Other Eye"
DESCRIPTION = "Put your thumb up, a long way out in front of you. Shut one eye. There is the thumb, and it is right in front of the church. Now shut the other one instead. It has jumped. It is in front of the post office. It has done nothing of the kind, it is your thumb, and you have been holding it. But you have got two eyes, and they are in two places. If you put it nearer then it jumps more. If somebody holds it for you across the street then it hardly jumps at all. So if you know how far apart your eyes are, you can say how far off the thumb is. And that is how they do the stars. They look at one in January. Then they wait until July, and by then we are all round on the other side of the sun. That is as far apart as we can get our eyes. And the near ones have jumped. It was by about as much as the width of a coin that somebody is holding up three miles away. He waited a year and a half to say so, in case."
SUBJECT = "Stellar parallax, Friedrich Bessel, 61 Cygni, distance to the stars measured from opposite sides of the Earth's orbit, thumb held at arm's length, triangulation, baseline, two eyes"
ORIGIN = {
    "maker": "somebody with one eye shut",
    "today": "it is the left one, and in a moment it is going to be the right one",
    "needs": "to go right round the sun and look again",
}
EYE, THUMB, TOWN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
LEFT, RIGHT = np.array([-600.0, 470.0, -500.0]), np.array([600.0, 470.0, -500.0])
TIP = np.array([0.0, -330.0, -760.0])


def ball_eye(w, c, look, shut):
    look = W.unit(look)
    a = W.unit(np.cross(UP, look))
    b = np.cross(look, a)
    r = 185.0
    for q in W.fibonacci(170):
        o = a * q[0] + b * q[1] + look * q[2]
        w.part = "eye"
        if shut:
            dom = W.BLUE if q[2] < 0.1 else EYE
        else:
            dom = W.BLUE if q[2] < 0.8 else EYE
        if not shut and q[2] > 0.93:
            continue                                                         # the hole in the middle, that the light goes in by
        w.plate(c + o * r, o, W.tangent_pair(o)[0], (45, 13, 45), dom)
    for i in range(26):                                                      # lashes, and the edge of the lid
        t = (i / 25 * 2 - 1) * 1.15
        for e in ((-1,) if shut else (1, -1)):
            low = -0.12 if shut else 0.62 * e
            o = W.unit(look * math.cos(t) + a * math.sin(t) + b * low * math.cos(t * 0.9))
            w.part = "lid"
            w.plate(c + o * (r + 25), o, np.cross(o, b), (22, 22, 24), EYE)
            if i % 2 == 0:
                for m in range(3):
                    w.part = "lash"
                    d = W.unit(o + b * (0.7 * e))
                    w.plate(c + o * (r + 48) + d * 27 * m, np.cross(d, a), d, (14 - 2 * m, 13, 25), EYE)


def build(w):
    ball_eye(w, LEFT, np.array([-200.0, 60.0, -1300.0]) - LEFT, True)
    ball_eye(w, RIGHT, np.array([200.0, 60.0, -1300.0]) - RIGHT, False)
    base = np.array([0.0, -640.0, -700.0])                                   # a thumb, and the hand that goes with it
    for m in range(11):
        r = 74 if m < 9 else (62, 36)[m - 9]
        y = -505 + 34 * m
        for i in range(12):
            g = math.tau * i / 12
            o = np.array([math.cos(g), 0, math.sin(g)])
            if m == 10 and i % 2:
                continue
            nail = o[2] > 0.5 and m > 5
            w.part = "nail" if nail else "thumb"
            w.plate(np.array([0.0, y, -735.0 + (20 if m > 6 else 0)]) + o * r * (1 + 0.10 * math.cos(m * 1.3)), o, UP, (r * 0.47, 15, 31), W.BLUE if nail or m == 4 else THUMB)
    for j in range(4):                                                       # four fingers, folded over
        y = -560 - 62 * j
        T.limb(w, [np.array([-150.0, y, -620.0]), np.array([-120.0, y, -740.0]), np.array([0.0, y, -790.0 + 14 * j]), np.array([120.0, y, -745.0 + 8 * j])], 32, THUMB, 31)
    for m in range(5):
        for i in range(12):
            g = math.tau * i / 12
            o = np.array([0, math.cos(g), math.sin(g)])
            w.part = "wrist"
            w.plate(np.array([-215.0 - 42 * m, -650.0, -640.0]) + o * 105, o, X, (50, 13, 39), W.BLUE if m > 2 else THUMB)
    for a, dom in ((RIGHT, EYE), (LEFT, TOWN)):                              # the way that each one sees it
        d = W.unit(TIP - a)
        for m in range(30):
            p = a + d * (235 + 47 * m)
            if fits(p, 440, 1165) and (p - TIP) @ (p - TIP) > 95 ** 2:
                w.part = "sight"
                w.plate(p, np.cross(d, UP), d, (15, 15, 28), dom if m % 3 else W.BLUE)
    c = np.array([520.0, -760.0, -330.0])                                    # the church
    for x in range(-2, 3):
        for m in range(5):
            for z in (-1, 1):
                w.part = "church"
                w.plate(c + X * 43 * x + UP * 41 * m + Z * 72 * z, Z, UP, (39, 13, 37), W.BLUE if m in (2, 3) and x % 2 else TOWN)
        for m in range(3):
            for e in (-1, 1):
                w.plate(c + X * 43 * x + UP * (205 + 28 * m) + Z * e * (72 - 27 * m), UP * 0.7 + Z * 0.7 * e, X, (36, 12, 40), TOWN)
    for m in range(12):
        for k in range(4):
            o = (X, Z, -X, -Z)[k]
            r = 44 if m < 8 else 44 - 10 * (m - 7)
            w.plate(c - X * 158 + UP * 41 * m + o * r, o, UP, (r * 1.6, 12, 37), TOWN if m >= 8 or (m + k) % 3 else W.BLUE)
    c = np.array([-560.0, -760.0, -330.0])                                   # the post office, and a box for the letters
    for x in range(-4, 5):
        for m in range(6):
            for z in (-1, 1):
                w.part = "post"
                w.plate(c + X * 41 * x + UP * 41 * m + Z * 72 * z, Z, UP, (37, 13, 37), W.BLUE if m % 2 and x % 2 else TOWN)
        w.plate(c + X * 41 * x + UP * 246, UP, X, (170, 14, 37), TOWN if x % 2 else W.BLUE)
    c = np.array([-250.0, -790.0, -480.0])
    for m in range(5):
        for i in range(8):
            g = math.tau * i / 8
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "box"
            w.plate(c + o * 40 + UP * 36 * m, o, UP, (29, 12, 33), W.BLUE if m == 3 and o[2] < -0.5 else THUMB)
    lean = W.unit(np.array([0.22, 0.88, 0.42]))                              # and the way round the sun, with us on it twice
    a = W.unit(np.cross(lean, Z))
    b = np.cross(lean, a)
    for i in range(150):
        g = math.tau * i / 150
        o = a * math.cos(g) + b * math.sin(g)
        p = o * 1050
        if p[2] > -420:
            w.part = "orbit"
            w.plate(p, lean, np.cross(lean, o), (15, 13, 30), W.BLUE if i % 3 else TOWN)
    for e in (-1, 1):
        for q in W.fibonacci(46):
            w.part = "world"
            w.plate(W.unit(a * e) * 1030 + q * 78, q, W.tangent_pair(q)[0], (36, 12, 36), W.BLUE if (q[0] * 3 + math.sin(4 * q[1])) % 1 < 0.5 else THUMB)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "thumb", "nail", "eye", "lid", "lash", "sight", "wrist", "church", "post", "box", "world", "orbit")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1168], [0, 0, 0], 118),
    "right": eye([500, 330, -1080], [-80, -420, -600], 96),
    "left": eye([-900, 260, -720], [-420, 330, -300], 96),
    "behind": eye([200, 760, 900], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Stegosaurus", "membrane": "Orbits", "cytoplasm": ("Star", "even"), "sky": "Controlroom"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
