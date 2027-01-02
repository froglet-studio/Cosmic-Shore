"""He is going in a straight line, backwards, on his head, in the dark.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisonlyahat"
SEED = 2904
NAME = "They Gave Him a Little Hat"
DESCRIPTION = "There is a big heap of it, and everybody wants some. So he makes a ball, and he wants to get it away from there as quick as he can, before somebody else has it off him. And the quickest way is straight. But he pushes it with his back legs. So he is upside down, and he is going backwards, and he can only see the sky. And it is night. So he gets up on the top of the ball first, and he has a little dance, round and round, and he has a good look. And then he gets down and he goes, dead straight, and he does not ever look where he is going. Some people wondered what he had been looking at. So they made him a hat. It was a little cardboard one with a peak. And he went round and round and round in circles. And they made another one a hat that you could see through, to be fair, in case it was only that he did not like hats. And he was all right. So then they took him to a place where you can make the stars go on and off. And it is the Milky Way. He does not know what it is. But it is all he has got, and it is always there, and he has got some dinner."
SUBJECT = "Dung beetles navigate by the Milky Way, Marie Dacke 2013, cardboard caps experiment, planetarium, dung ball rolling"
ORIGIN = {
    "maker": "a very big heap, and all of the stars",
    "today": "he has got a hat on, and he is going round and round",
    "needs": "somebody to take it off him",
}
BEETLE, HAT, STAR = W.TEAMS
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


def shell(w, c, R3, f, u, n, dom, part, keep=lambda q: True, every=0):
    f = W.unit(f)
    u = W.unit(u - f * (u @ f))
    s = np.cross(u, f)
    side = 2 * math.sqrt(math.pi / n) * (R3[0] * R3[1] * R3[2]) ** (1 / 3) * 0.95
    for i, q in enumerate(W.fibonacci(n)):
        if not keep(q):
            continue
        p = c + f * q[0] * R3[0] + u * q[1] * R3[1] + s * q[2] * R3[2]
        m = W.unit(f * q[0] / R3[0] + u * q[1] / R3[1] + s * q[2] / R3[2])
        if fits(p, 440, 1172):
            w.part = part
            w.plate(p, m, np.cross(m, s) if abs(m @ s) < 0.95 else f, (side, 13, side), dom if not every or i % every else W.BLUE)


def beetle(w, c, ball, k, floor, dom, hat):
    """He is upside down, and he is going backwards. c is the middle of him and ball is the middle of what he is pushing."""
    away = W.unit((ball - c) * np.array([1, 0, 1]))
    f = W.unit(-away * 0.62 - UP * 0.78)                                     # that is the way that his head is
    u = W.unit(-away * 0.78 + UP * 0.62)
    s = np.cross(u, f)
    P = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    shell(w, P(-30, 0), (92 * k, 52 * k, 74 * k), f, u, 110 if k > 1.5 else 40, dom, "beetle", lambda q: True, 5)
    shell(w, P(66, 4), (42 * k, 44 * k, 68 * k), f, u, 54 if k > 1.5 else 24, dom, "beetle")
    shell(w, P(122, -4), (32 * k, 22 * k, 46 * k), f, u, 34 if k > 1.5 else 16, dom, "beetle head")
    for m in range(-3, 4):                                                   # a rake, on the front of his face
        w.part = "beetle head"
        w.plate(P(158 - 1.8 * m * m, -4, 12 * m), u, f + s * 0.14 * m, (9 * k, 7 * k, 24 * k), dom)
    for e in (-1, 1):
        for a, b, d in (((76, -18, 56), (112, 6, 112), (152, -26, 128)), ((-6, -30, 62), (-10, 30, 128), (16, -60, 150))):
            pts = [P(x, y, z * e) for x, y, z in (a, b, d)]
            w.part = "leg"
            T.limb(w, pts, 8 * k, dom, 26 * k)
        hip, knee = P(-56, -26, 58 * e), P(-124, 26, 118 * e)
        d = W.unit(knee + UP * 60 - ball)
        foot = ball + W.unit(d + s * 0.10 * e) * (np.linalg.norm(knee - ball) * 0.0 + BALL[k])
        w.part = "leg"
        T.limb(w, [hip, knee, foot], 8 * k, dom, 26 * k)
    if hat:                                                                  # it was a little cardboard one with a peak
        top = P(112, 34)
        for m in range(4):
            for i in range(16):
                g = math.tau * i / 16
                o = f * math.cos(g) + s * math.sin(g)
                q = top + (o * 50 + u * (4 + 21 * m)) * k
                if fits(q, 440, 1172):
                    w.part = "hat"
                    w.plate(q, o, u, (18.4 * k, 6 * k, 19 * k), hat if m in (0, 3) or i % 4 == 0 else W.BLUE)
        for i in range(-2, 3):
            for j in range(-2, 3):
                if i * i + j * j < 7:
                    w.part = "hat"
                    q = top + (f * 19 * i + s * 19 * j + u * 82) * k
                    if fits(q, 440, 1172):
                        w.plate(q, u, f, (17.5 * k, 6 * k, 17.5 * k), hat)
        for i in range(-4, 5):
            for m in range(3):
                g = 0.24 * i
                o = f * math.cos(g) + s * math.sin(g)
                q = top + (o * (66 + 19 * m) + u * (6 + 2 * m)) * k
                if fits(q, 440, 1172):
                    w.part = "hat"
                    w.plate(q, u, o, (0.23 * (66 + 19 * m) * k, 6 * k, 17 * k), hat)


BALL = {3.0: 455.0, 0.8: 92.0}
LOW = lambda x, z: -760.0 + 24 * math.sin(x / 170.0) * math.cos(z / 150.0)


def build(w):
    beetle(w, np.array([545.0, -165.0, -190.0]), np.zeros(3), 3.0, LOW, BEETLE, HAT)
    c = np.array([-560.0, -560.0, -520.0])                                   # and there is one with a hat that you can see through, to be fair
    for q in W.fibonacci(46):
        if fits(c + q * 80, 440, 1168):
            w.part = "other ball"
            w.plate(c + q * 80, q, W.tangent_pair(q)[0], (38, 13, 38), HAT if q[1] > 0.6 else W.BLUE)
    beetle(w, c + np.array([-150.0, 6.0, -70.0]), c, 0.8, LOW, BEETLE, None)
    for i in range(680):
        g = i * W.GOLDEN
        r = 870 * math.sqrt((i + 0.5) / 680)
        x, z = r * math.sin(g), -r * math.cos(g)
        p = np.array([x, LOW(x, z), z])
        ring = math.hypot(x - 80, z + 60)
        path = min(abs(ring - 560), abs(ring - 440), abs(ring - 670) if x > 0 else 99) < 24        # round and round and round
        line = abs(z + 520 + 0.30 * (x + 560)) < 26 and x < -120
        if fits(p, 480, 1168):
            w.part = "sand"
            w.plate(p - UP * (9 if path or line else 0), UP + np.array([-0.14 * math.cos(x / 170.0), 0, 0.12]), [math.cos(g), 0, math.sin(g)], (52, 15, 47), HAT if path else BEETLE if line else W.BLUE)
    axis = W.unit(np.array([0.50, 0.40, -0.77]))                             # it is all he has got, and it is always there
    a, b = W.tangent_pair(axis)
    for i in range(760):
        t = ((i * 0.6180) % 1)
        s = ((i * 0.7549) % 1) * 2 - 1
        g = math.tau * t
        s = s * abs(s) ** 0.6 * (0.30 + 0.12 * math.sin(3 * g))
        q = W.unit(a * math.cos(g) + b * math.sin(g) + axis * s)
        p = q * (1040 + 95 * ((i * 0.5698) % 1))
        if q[1] < -0.12 or not fits(p, 900, 1165):
            continue
        big = 11 + 17 * ((i * 0.3819) % 1) ** 3
        w.part = "star"
        w.plate(p, -q, W.tangent_pair(q)[i % 2], (big, big, big * (1.0 if i % 5 else 2.4)), STAR if i % 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hat", "beetle head", "beetle", "leg", "other ball", "sand", "star")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1175], [0, -40, 0], 122),
    "hat": eye([900, -60, -740], [560, -330, -240], 96),
    "other": eye([-300, -360, -1010], [-640, -560, -540], 84),
    "above": eye([-200, 900, -640], [100, -300, 0], 108),
}
PARTS = {"nucleus": "Nearlythere", "membrane": "Twisters", "cytoplasm": ("Spark", "even"), "sky": "Starfield"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
