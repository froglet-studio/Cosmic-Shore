"""He pushed it in, and the needle moved. He pulled it out, and the needle moved.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlywhileitismoving"
SEED = 2859
NAME = "It Only Works While You Are Moving It"
DESCRIPTION = "He had been a boy who stuck the covers on books, and he used to read them. He could not do sums. He had got a coil of wire, he had wound it himself with a bit of his wife's petticoat to go in between, and it had taken him ten days. And there was a little needle at the end of the wire. He put a magnet in the coil. Nothing. He left it there. He had tried it for ten years, off and on, and there was nothing, and he had kept a magnet in his pocket to remind him. But that day he happened to be looking. He pushed it in, and the needle gave a jump. It stopped. He pulled it out, and the needle jumped the other way. It was only when it was moving. Nobody had thought of that. So in and out, in and out he went, and there was a very small wind in the wire. A gentleman came to see it, and he said, that is all very well, but what is the use of it. And he said that one day you will put a tax on it. Somebody is doing it now, down by the river. That is why the light is on."
SUBJECT = "Michael Faraday, electromagnetic induction 1831, magnet and coil, galvanometer, Royal Institution, generator, iron ring transformer, lines of force"
ORIGIN = {
    "maker": "a bit of wire, a petticoat, and a man who could not do sums",
    "today": "he is pushing it in",
    "needs": "somebody to put a tax on it",
}
WIRE, NORTH, WIND = W.TEAMS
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
AX = W.unit(np.array([0.94, 0.10, -0.33]))        # the way that the magnet goes in
P = W.unit(np.cross(UP, AX))
Q = np.cross(AX, P)


def build(w):
    turns, per = 8, 40
    for i in range(turns * per):                                             # ten days of winding
        g = math.tau * i / per
        x = (i / (turns * per) - 0.5) * 830
        r = 590.0
        o = P * math.cos(g) + Q * math.sin(g)
        t = np.cross(AX, o)
        p = AX * x + o * r
        w.part = "coil"
        w.plate(p, o, t + AX * 0.028, (46, 13, math.tau * r / per * 0.94), WIRE if i // 4 % 5 else W.BLUE)
        if i % 2 == 0 and o[2] > 0.1:
            w.part = "petticoat"
            w.plate(p + AX * 52, o, t, (27, 10, 74), W.BLUE)
    for m in range(13):                                                      # the magnet. Half of it is one thing and half is the other
        x = 475 + 47 * m
        if x > 1085:
            break
        for i in range(4):
            for j in range(3):
                o = (P, Q, -P, -Q)[i]
                s = np.cross(AX, o)
                p = AX * x + o * 78 + s * 52 * (j - 1)
                if fits(p, 440, 1168):
                    w.part = "magnet"
                    w.plate(p, o, AX, (49, 14, 44), NORTH if m < 7 else WIND if m < 13 and (m + j) % 2 else W.BLUE)
    for i in range(3):
        for j in range(3):
            w.part = "magnet"
            w.plate(AX * 455 + P * 50 * (i - 1) + Q * 50 * (j - 1), AX, P, (46, 13, 46), NORTH)
    for k in range(10):                                                      # the lines that come out of the end of it. Nobody had thought of those either
        g = math.tau * k / 10
        o = P * math.cos(g) + Q * math.sin(g)
        for r0, n in ((150, 13), (285, 17)):
            for m in range(n):
                a = math.pi * (m + 0.5) / n
                p = AX * (770 - 330 * math.cos(a) * (1 if r0 < 200 else 1.12)) + o * (82 + r0 * math.sin(a))
                q = AX * (330 * math.sin(a)) + o * (r0 * math.cos(a))
                if (k % 2 and r0 > 200) or not fits(p, 445, 1160) or np.linalg.norm(p - AX * (AX @ p)) > 520:
                    continue
                w.part = "line"
                w.plate(p, np.cross(q, o), q, (12, 12, 30), NORTH if m % 3 else W.BLUE)
    low = -790.0
    f = -W.unit(AX * np.array([1, 0, 1]))                                    # there he is, pushing
    man(w, AX * 960 + np.array([-20.0, 0, -130.0]) - UP * (AX @ UP * 960) + UP * -330, UP, f, WIND, 1.6, ((0.9, 0.75), (0.9, 0.6)), stride=0.7, part="man")
    c = np.array([-250.0, low + 130, -640.0])                                # the needle
    n = W.unit(np.array([0.15, 0.35, -0.92]))
    a = W.unit(np.cross(UP, n))
    b = np.cross(n, a)
    for i in range(34):
        g = math.tau * i / 34
        o = a * math.cos(g) + b * math.sin(g)
        for r, dom in ((190, WIND), (164, W.BLUE)):
            w.part = "dial"
            w.plate(c + o * r - n * (0 if r > 180 else 13), n, np.cross(n, o), (24, 30 if r > 180 else 13, math.tau * r / 34 * 0.93), dom)
        if i % 2 == 0 and o @ b > -0.2:
            w.plate(c + o * 136, n, o, (11, 13, 26), WIND)
    d = b * math.cos(0.75) + a * math.sin(0.75)
    for m in range(-2, 7):
        w.part = "needle"
        w.plate(c + n * 22 + d * 23 * m, n, d, (30 - 3 * max(0, m), 15, 21), NORTH if m > -1 else W.BLUE)
    for e, start in ((-1, AX * -425 - UP * 0), (1, AX * -380)):              # two ends of the wire, that go down to it
        s0 = AX * (-430 if e < 0 else -330) - Q * 610 * (1 if Q[1] > 0 else -1)
        T.limb(w, [s0, (s0 + c) / 2 - UP * 70 + a * 60 * e, c + a * 205 * e - b * 40], 13, WIRE, 30)
    for i in range(8):                                                       # the people who came to see it, and the one who asked what use it was
        g = 1.05 + (math.tau - 2.6) * (i + 0.5) / 8
        o = np.array([math.sin(g), 0, -math.cos(g)])
        if o @ AX > 0.8:
            continue
        man(w, o * 800 + UP * low, UP, -o, (NORTH, WIND, WIND)[i % 3], (1.35, 1.5, 1.25)[i % 3], ((0.3, -0.5), (0.4, 0.3)), hat=WIND if i % 2 else NORTH, part="man")
    for i in range(290):
        g = i * W.GOLDEN
        r = 880 * math.sqrt((i + 0.5) / 290)
        p = np.array([r * math.cos(g), low - 14, r * math.sin(g)])
        if fits(p, 480, 1168):
            w.part = "floor"
            w.plate(p, UP, X, (40, 12, 84), WIND if i % 5 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "needle", "dial", "magnet", "man", "coil", "line", "petticoat", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1165], [0, -90, 0], 118),
    "push": eye([420, 160, -1080], [640, -20, -240], 96),
    "needle": eye([-420, -420, -1040], [-240, -640, -600], 92),
    "end": eye([-1080, 260, 260], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Sewingmachine", "membrane": "Filings", "cytoplasm": ("Rod", "even"), "sky": "Phonographs"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
