"""It has been ten years getting there, and it has bounced.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "ithasbounced"
SEED = 2880
NAME = "It Is Round the Back Somewhere"
DESCRIPTION = "They threw it at a comet. It went round and round the sun to get a run up, and they had to put it to sleep for two years, and then ring it up and see. And there was the comet, and it was not round at all, it was a duck. So they had this little box with three legs, about as big as a washing machine, and they let go of it. It had two harpoons to hold on with, and it had got a sort of a rocket on its head to push it down. It fell for seven hours. It is only a very little comet, there is hardly any down there. And they said, it has landed, and everybody hugged everybody. And then somebody said, it has landed again. The harpoons had not gone off. The rocket had not gone off. It had hit it, and gone up for two hours, as slow as a feather, and it bumped on the edge of something, and it came down round the back, on its side, in a hole, in the shade. It had got one leg in the air. It did all of its jobs, one after another, with what was left in the battery. It told them everything. And it said that it was feeling a bit tired. They did not find out where it was for two years. There it was."
SUBJECT = "Philae lander, Rosetta mission, comet 67P Churyumov-Gerasimenko, bounced landing 2014, harpoons failed, duck shaped nucleus, Abydos shadow"
ORIGIN = {
    "maker": "a comet like a duck, and a box with three legs",
    "today": "everybody has hugged everybody, and it has gone up again",
    "needs": "a harpoon that goes off",
}
COMET, BOX, SHIP = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

BODY, BR = np.array([-90.0, -690.0, 40.0]), np.array([620.0, 250.0, 520.0])
HEAD, HR = np.array([760.0, -90.0, 20.0]), np.array([290.0, 300.0, 330.0])


def lump(p, seed):
    return 0.10 * math.sin(p[0] / 90 + seed) * math.cos(p[2] / 110) + 0.07 * math.sin(p[1] / 55 + 2 * seed) + 0.05 * math.sin((p[0] + p[2]) / 37.0)


def lobe(w, c, r, n, seed, part):
    for i, q in enumerate(W.fibonacci(n)):
        k = 1 + lump(q * r, seed)
        pits = min(np.linalg.norm(q - s) for s in PITS)
        deep = 0.10 * max(0, 1 - pits / 0.26)
        p = c + q * r * (k - deep)
        nn = W.unit(q / r)
        if fits(p, 430, 1172):
            size = math.sqrt(4 * math.pi / n * (r[0] * r[2] * abs(q[1]) + r[0] * r[1] * abs(q[2]) + r[1] * r[2] * abs(q[0])) / 1.5) * 0.98
            size = min(74, size)
            w.part = part
            a = W.unit(nn + 0.30 * np.array([math.sin(3.1 * i), math.sin(1.7 * i), math.cos(2.3 * i)]))
            w.plate(p, a, W.tangent_pair(a)[0], (size, 17, size * 0.92), COMET if pits < 0.27 and pits > 0.17 or i % 80 == 0 else W.BLUE)


PITS = [W.unit(np.array(v, float)) for v in ((0.2, 0.9, -0.5), (-0.6, 0.6, -0.5), (0.6, 0.3, -0.8), (-0.2, 0.2, -1), (-0.9, 0.2, 0.3), (0.3, 0.8, 0.6), (0, 1, 0.1))]


def lander(w, c, up, k, dom, legs=1.0):
    """As big as a washing machine, with three legs."""
    up = W.unit(up)
    a, b = W.tangent_pair(up)
    for i in range(6):
        g = math.tau * i / 6
        o = a * math.cos(g) + b * math.sin(g)
        for m in range(3):
            for e in (-1, 1):
                t = np.cross(up, o)
                w.part = "lander"
                w.plate(c + o * 58 * k + t * 17 * e * k + up * (28 * m - 28) * k, o, up, (30 * k, 12 * k, 25 * k), dom if (m + (e > 0)) % 2 else W.BLUE)
        w.plate(c + o * 32 * k + up * 48 * k, up, o, (31 * k, 11 * k, 46 * k), dom if i % 2 else W.BLUE)
    for i in range(3):
        g = math.tau * i / 3 + 0.4
        o = a * math.cos(g) + b * math.sin(g)
        for m in range(5):
            t = (m + 0.5) / 5
            p = c + (o * (40 + 150 * t) - up * (50 + 74 * t ** 0.7 * legs)) * k
            w.part = "leg"
            w.plate(p, np.cross(up, o), o * 150 - up * 45, (12 * k, 12 * k, 30 * k), dom)
        for e in (-1, 1):
            w.plate(c + (o * 196 - up * 128 * legs + np.cross(up, o) * 20 * e) * k, up, o, (31 * k, 12 * k, 31 * k), dom)


def build(w):
    lobe(w, BODY, BR, 620, 0.4, "body")
    lobe(w, HEAD, HR, 330, 2.1, "head")
    for i in range(110):                                                     # its neck
        g = i * W.GOLDEN
        t = (i + 0.5) / 110
        c = np.array([470.0, -560, 20]) * (1 - t) + np.array([700.0, -330, 20]) * t
        d = W.unit(np.array([230.0, 230.0, 0]))
        o = Z * math.cos(g) + np.cross(d, Z) * math.sin(g)
        p = c + o * (200 + 30 * math.sin(5 * t + g))
        if fits(p, 430, 1172):
            w.part = "neck"
            w.plate(p, o + 0.3 * d * math.sin(i), d, (62, 20, 56), COMET if i % 30 == 0 else W.BLUE)
    first = np.array([-470.0, -415.0, -330.0])                               # it landed there
    for r in (90, 128):
        n = round(math.tau * r / 40)
        for i in range(n):
            g = math.tau * i / n
            p = first + np.array([r * math.cos(g), 6, r * math.sin(g)])
            if fits(p, 430, 1172):
                w.part = "mark"
                w.plate(p, UP + 0.6 * np.array([math.cos(g), 0, math.sin(g)]), [-math.sin(g), 0, math.cos(g)], (17, 13, 34), BOX)
    end = np.array([960.0, 260.0, 260.0])                                    # and then it landed there, on its side, in the shade
    top = 0
    for i in range(46):                                                      # it went up for two hours, as slow as a feather
        t = (i + 0.5) / 46
        p = first * (1 - t) + end * t + UP * (4 * t * (1 - t)) * 790 + Z * -220 * math.sin(math.pi * t)
        q = first * (1 - t - 0.01) + end * (t + 0.01) + UP * (4 * (t + 0.01) * (0.99 - t)) * 790 + Z * -220 * math.sin(math.pi * (t + 0.01))
        if fits(p, 440, 1165) and abs(t - 0.36) > 0.11:
            w.part = "bounce"
            w.plate(p, Z, q - p, (15, 15, 31), BOX if i % 2 else W.BLUE)
    t = 0.36
    p = first * (1 - t) + end * t + UP * (4 * t * (1 - t)) * 790 + Z * -220 * math.sin(math.pi * t)
    lander(w, p, np.array([0.35, 1.0, -0.25]), 1.15, BOX)
    lander(w, np.array([900.0, 330.0, 170.0]), np.array([0.75, 0.25, -0.75]), 0.62, BOX)
    c = np.array([-760.0, 560.0, -80.0])                                     # the one that brought it. It has got very long arms
    d = W.unit(np.array([0.86, 0.46, -0.28]))
    n = W.unit(np.cross(d, np.array([0.2, 0.3, 1.0])))
    s = np.cross(n, d)
    for e in (-1, 1):
        for m in range(11):
            for x in (-1, 0, 1):
                p = c + d * e * (118 + 36 * m) + s * 35 * x
                if fits(p, 430, 1168):
                    w.part = "panel"
                    w.plate(p, n, d, (32, 11, 32), SHIP if (m + x) % 2 else W.BLUE)
        w.part = "panel"
        w.plate(c + d * e * 84, n, d, (15, 15, 32), SHIP)
    for a0, b0, c0 in ((d, s, n), (s, n, d), (n, d, s)):
        for e in (-1, 1):
            for x in (-1, 1):
                for y in (-1, 1):
                    w.part = "ship"
                    w.plate(c + a0 * e * 62 + b0 * 29 * x + c0 * 29 * y, a0, b0, (53, 13, 53), SHIP if x * y > 0 else W.BLUE)
    dish = c + s * 150
    for m in range(4):
        r = 16 + 26 * m
        k = max(5, round(math.tau * r / 36))
        for i in range(k):
            g = math.tau * i / k
            o = d * math.cos(g) + n * math.sin(g)
            p = dish + o * r + s * 0.004 * r * r
            if fits(p, 430, 1168):
                w.part = "dish"
                w.plate(p, s - o * 0.5, o, (math.tau * r / k * 0.9, 10, 27), SHIP if m % 2 else W.BLUE)
    for j, (b, d) in enumerate((([-300.0, -470, 330], [-0.30, 0.9, 0.40]), ([180.0, -470, 420], [0.10, 0.75, 0.70]), ([-640.0, -560, 160], [-0.85, 0.45, 0.2]), ([860.0, 120, -120], [0.45, 0.7, -0.55]), ([330.0, -640, -440], [0.15, -0.25, -1.0]))):
        d = W.unit(np.array(d))                                              # and it is smoking, because it is getting near the sun
        e1, e2 = W.tangent_pair(d)
        for i in range(54):
            t = (i + 0.5) / 54
            g = i * W.GOLDEN
            p = np.array(b) + d * 620 * t + (e1 * math.cos(g) + e2 * math.sin(g)) * (14 + 120 * t) * ((i * 0.7549) % 1) ** 0.5
            if fits(p, 440, 1165):
                w.part = "gas"
                w.plate(p, e1, d + 0.2 * e2 * math.sin(i), (15, 11, 46), COMET if i % 3 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "lander", "leg", "mark", "bounce", "ship", "dish", "panel", "head", "neck", "body", "gas")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [60, -60, 0], 122),
    "it": eye([-420, 520, -1000], [-120, 330, -300], 84),
    "ship": eye([-1080, 260, -420], [-560, 420, 0], 100),
    "round": eye([700, 700, 840], [420, 0, 0], 106),
}
PARTS = {"nucleus": "Bessiewentfirst", "membrane": "Moonvillage", "cytoplasm": ("Meteors", "streams"), "sky": "Lowpass"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
