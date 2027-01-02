"""They found her in the street, and she was very good at sitting still.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasawindow"
SEED = 2851
NAME = "She Could See Out of It"
DESCRIPTION = "She was a little brown and white dog, and she had not got anybody. They liked her because she did not mind small places. They gave her a coat with wires in it and something to eat that was like jelly. One of them took her home the night before to play with his children. He said that he wanted to do something nice for her. They put her in at the top. It was cold, so they had a pipe with warm air for her to lie against. And somebody asked if there could be a window. They had to argue for that one, it was more weight, and nobody needed it. But there was a window. And then she went up, and she was the first one of anybody. She was the first one to go round it. Her heart went very fast, and then it was all right again, and she had some of her jelly. They had not made a way to come down. They were sorry for the rest of their lives, and they said so. There she is, she is looking out of it. It is all blue."
SUBJECT = "Laika, the first animal in orbit, Sputnik 2, Moscow street dog, November 1957, space capsule porthole, Soviet space dogs"
ORIGIN = {
    "maker": "a dog out of the street, and somebody who asked if there could be a window",
    "today": "she is having a look out of it",
    "needs": "a way to come down, which nobody made",
}
DOG, SHIP, KIND = W.TEAMS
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


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)

SEAT = np.array([0.0, -760.0, -560.0])
AIM = W.unit(np.array([0.0, 0.88, 0.47]))        # the nose of the thing is up, and the core is what she can see
P = np.array([1.0, 0, 0])
Q = np.cross(AIM, P)


def build(w):
    f = W.unit(np.array([0.42, 0, 0.90]))
    f = W.unit(np.array([0.93, 0, -0.30]))
    beast(w, SEAT + np.array([-40.0, 42.0, -70.0]), W.unit(np.array([-0.34, 0.94, 0.0])), f, DOG, 1.75, legs=50, neck=(26, 74), ears=44, nose=34, tail=((-24, 18), (-14, 56)), part="dog", head_turn=0.75)
    for i in range(20):                                                      # her coat, with wires in it
        a = math.tau * i / 20
        for m in range(2):
            o = np.array([0, math.cos(a), math.sin(a)])
            u = W.unit(np.array([-0.34, 0.94, 0.0]))
            s = np.cross(u, f)
            q = u * math.cos(a) + s * math.sin(a)
            w.part = "coat"
            w.plate(SEAT + np.array([-40.0, 42.0, -70.0]) + (u * 82 + f * (-14 + 25 * m)) * 1.75 + q * 78, q, f, (23, 11, 38), KIND if i % 4 else W.BLUE)
    for j in range(13):                                                      # the ship. This side of it has been left off
        t = j / 12
        r = 330 * (1 - 0.62 * t ** 1.5)
        c = SEAT + AIM * (-60 + 47 * j)
        n = max(10, round(math.tau * r / 56))
        for i in range(n):
            a = math.tau * i / n
            q = P * math.cos(a) + Q * math.sin(a)
            p = c + q * r
            if q[2] < -0.05 and j < 11:
                continue
            if not fits(p, 440, 1165):
                continue
            w.part = "ship"
            w.plate(p, W.unit(q + AIM * 0.35 * t), AIM - q * 0.35 * t, (math.tau * r / n * 0.95, 12, 45), SHIP if j in (0, 4, 8, 12) or i % 4 == 0 else W.BLUE)
    c = SEAT + AIM * 300 + np.array([0, 0, -30.0])                           # and there is the window
    c = np.array([215.0, -400.0, -500.0])
    n = W.unit(-c + np.array([0, 60.0, 0]))
    a, b = W.tangent_pair(n)
    for k, r in enumerate((104, 136)):
        for i in range(20):
            g = math.tau * i / 20
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "window"
            w.plate(c + o * r + n * 15 * (1 - k), n, np.cross(n, o), (30, 24 if k == 0 else 15, math.tau * r / 20 * 0.95), KIND if k == 0 else W.BLUE)
            if k and i % 2 == 0:
                w.plate(c + o * r - n * 20, n, o, (13, 14, 13), SHIP)
    for i in range(12):                                                      # her jelly
        g = math.tau * i / 12
        o = np.array([math.cos(g), 0, math.sin(g)])
        w.part = "bowl"
        w.plate(SEAT + np.array([235.0, 6.0, -170.0]) + o * 48, o + UP * -0.4, UP + o * 0.4, (25, 11, 34), KIND)
        w.plate(SEAT + np.array([235.0, 20.0, -170.0]) + o * 22, UP, o, (19, 17, 19), W.BLUE)
    T.limb(w, [SEAT + np.array([-300.0, -30.0, -60.0]), SEAT + np.array([-230.0, 60.0, -170.0]), SEAT + np.array([-90.0, 20.0, -200.0]), SEAT + np.array([60.0, 6.0, -190.0])], 21, W.BLUE, 24)
    lean = W.unit(np.array([0.24, 0.90, -0.36]))                             # the way that she went round
    A = W.unit(np.cross(lean, Z))
    B = np.cross(lean, A)
    for i in range(170):
        g = math.tau * i / 170
        o = A * math.cos(g) + B * math.sin(g)
        for r, wide in ((790, 1), (830, 0)):
            if i % 5 == 4 and not wide:
                continue
            p = o * r
            if np.linalg.norm(p - SEAT - AIM * 200) < 430:
                continue
            w.part = "path"
            w.plate(p, lean, np.cross(lean, o), (20, 13, 27), KIND if wide and i % 2 else SHIP if wide else W.BLUE)
    for k in range(9):                                                       # and the ones who were sorry, looking up
        g = 1.35 + (math.tau - 2.70) * (k + 0.5) / 9
        o = np.array([math.sin(g), 0, -math.cos(g)])
        c = o * 760 - UP * 760
        man(w, c, UP, -o, SHIP if k % 2 else KIND, (1.5, 1.35, 1.6)[k % 3], ((0.3, 1.1), (0.2, -0.5)) if k % 3 else ((0.5, 0.45), (0.5, 0.45)), hat=DOG if k % 2 else SHIP, part="man")
    for i in range(210):                                                     # snow, in Moscow
        g = 1.2 + (math.tau - 2.40) * ((i * W.GOLDEN / math.tau) % 1)
        r = 560 + 300 * ((i * 0.7549) % 1)
        p = np.array([r * math.sin(g), -778.0, -r * math.cos(g)])
        if fits(p, 480, 1160):
            w.part = "snow"
            w.plate(p, UP, X, (44, 11, 44), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "dog", "window", "coat", "bowl", "ship", "man", "path", "snow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1168], [0, -120, 0], 118),
    "dog": eye([260, -420, -1070], [-10, -560, -560], 92),
    "sorry": eye([-760, -420, 820], [100, -400, 300], 104),
    "above": eye([200, 1060, -420], [0, -160, -60], 108),
}
PARTS = {"nucleus": "Balconyscene", "membrane": "Youmissedthecorner", "cytoplasm": ("Pappus", "even"), "sky": "Edge"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
