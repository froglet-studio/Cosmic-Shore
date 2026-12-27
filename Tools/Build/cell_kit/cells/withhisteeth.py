"""It is still going up, and he can not feel his hands.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "withhisteeth"
SEED = 2895
NAME = "He Had to Do It With His Teeth"
DESCRIPTION = "One of them was for looking at the thermometer and one of them was for driving. They went up from the gasworks, in a basket, in their ordinary coats. They wanted to know what it is like up there. They had got some pigeons with them. They let one go at three miles, and it flew. They let one go at four, and it went round and round. And the one at five just dropped, like a stone. And then the one with the thermometer could not read it. And then he could not see his arm, and then he put his head down on the side of the basket and he went to sleep. And they were still going up. So the other one had to let some gas out, and the string had got caught up in the ring. So he climbed out of the basket and up on to it, seven miles up, and there was ice all over it. And his hands had gone black and they would not do anything. So he took hold of the string in his teeth, and he nodded, three times. And they began to come down. And the first one woke up, and he said, I have been asleep. And he picked up his pencil. They came down in a field, and there was nobody about, and they had to walk seven miles to get a cup of tea."
SUBJECT = "Glaisher and Coxwell balloon ascent 1862, high altitude hypoxia, frostbite, valve cord, coal gas balloon, Wolverhampton"
ORIGIN = {
    "maker": "a gasworks, a basket and two men in their ordinary coats",
    "today": "he has nodded once, and he has got two more to do",
    "needs": "somebody to stay awake",
}
SILK, ROPE, SKY = W.TEAMS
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


def bag(y):
    """How wide the balloon is at a height."""
    t = (y + 640) / 1740.0
    if t > 0.36:
        return 655 * math.sqrt(max(0.0, 1 - ((t - 0.60) / 0.40) ** 2 if t > 0.60 else 1 - ((0.60 - t) / 0.62) ** 2))
    return 75 + (655 * math.sqrt(1 - (0.24 / 0.62) ** 2) - 75) * (t / 0.36) ** 0.85


def build(w):
    gores = 24
    rows = 30
    for i in range(rows):
        y = -640 + 1740 * (i + 0.5) / rows
        r = bag(y)
        slope = (bag(y + 12) - bag(y - 12)) / 24
        dy = 1740 / rows * math.hypot(1, slope)
        for j in range(gores * 2):
            g = math.tau * (j + 0.5) / (gores * 2)
            o = np.array([math.sin(g), 0, -math.cos(g)])
            p = o * r + UP * y
            front = o[2] < -0.55 and -300 < y < 620 or o[2] > 0.80 and -200 < y < 420      # you can see in
            if front or r < 40 or not fits(p, 480, 1172):
                continue
            w.part = "silk"
            w.plate(p, o - UP * slope, UP + o * slope, (math.tau * r / (gores * 2) * 0.93, 13, min(dy, 90) * 0.92), SILK if (j // 2) % 4 == 0 else W.BLUE)
    for i in range(rows):                                                    # the net, that goes all over it
        y = -640 + 1740 * (i + 0.5) / rows
        for j in range(16):
            g = math.tau * (j + 0.5 * (i % 2)) / 16
            o = np.array([math.sin(g), 0, -math.cos(g)])
            r = bag(y) + 24
            if r > 110 and fits(o * r + UP * y, 480, 1172) and o[2] < -0.1:
                g2 = g + math.pi / 16 * (1 if j % 2 else -1)
                o2 = np.array([math.sin(g2), 0, -math.cos(g2)])
                q = o2 * (bag(y + 58) + 24) + UP * (y + 58)
                v = q - (o * r + UP * y)
                m = (q + o * r + UP * y) / 2
                if fits(m, 480, 1172):
                    w.part = "net"
                    w.plate(m, o, v, (9, 9, np.linalg.norm(v) * 0.86), ROPE)
    ring = -745.0
    for i in range(18):                                                      # the ring, and it was all over ice
        g = math.tau * i / 18
        o = np.array([math.sin(g), 0, -math.cos(g)])
        w.part = "ring"
        w.plate(o * 118 + UP * ring, o, np.cross(UP, o), (25, 25, 37), ROPE if i % 3 else SKY)
        if i % 3 == 0:
            for m in range(5):
                t = (m + 0.5) / 5
                w.part = "cord"
                w.plate(o * (118 + 10 * t) + UP * (ring - 20 - 165 * t), o, UP, (9, 9, 30), ROPE)
                q = o * (118 + 65 * t) + UP * (ring + 20 + 120 * t)
                if fits(q, 440, 1172):
                    w.plate(q, o, UP + o * 0.5, (9, 9, 25), ROPE)
        if i % 2:
            for m in range(2):
                w.part = "ice"
                w.plate(o * 122 + UP * (ring - 26 - 24 * m), o, UP, (13 - 5 * m, 11 - 4 * m, 23), SKY)
    base = -1050.0
    for m in range(4):                                                       # the basket
        for i in range(20):
            g = math.tau * i / 20
            o = np.array([math.sin(g), 0, -math.cos(g)])
            p = o * (125 - 3 * (3 - m)) + UP * (base + 28 * m)
            if fits(p, 440, 1174):
                w.part = "basket"
                w.plate(p, o, np.cross(UP, o), (25, 13, 37), ROPE if (i + m) % 2 or m == 3 else W.BLUE)
    man(w, np.array([-46.0, base + 24, -26.0]), W.unit(np.array([-0.55, 0.83, -0.1])), np.array([-0.4, -0.3, -0.9]), SKY, 1.05, ((0.1, -0.3), (0.2, -0.4)), part="asleep")
    man(w, np.array([86.0, ring + 18, -104.0]), UP, np.array([-0.8, 0.2, -0.3]), SILK, 1.15, ((0.1, -0.7), (0.1, -0.6)), stride=0.5, hat=SKY, part="man")
    m0 = np.array([54.0, ring + 146, -122.0])                                # and he has got it in his teeth
    top = np.array([0.0, -560.0, -30.0])
    for m in range(7):
        p = m0 + (top - m0) * (m + 0.5) / 7
        if fits(p, 440, 1172):
            w.part = "string"
            w.plate(p, Z, top - m0, (13, 13, np.linalg.norm(top - m0) / 7 * 0.85), SKY)
    for i, (x, y, z, open_) in enumerate(((-640.0, -640.0, -420.0, 1.0), (640.0, -560.0, -500.0, 0.75), (800.0, -90.0, -430.0, 0.55), (-800.0, 60.0, -420.0, 0.35), (-560.0, -330.0, -680.0, 0.12))):
        c = np.array([x, y, z])                                              # one flew, and one went round and round, and one just dropped
        f = W.unit(np.array([-x, 0, 100.0]) * open_ + np.array([0, -900.0 * (1 - open_), -100]))
        s = W.unit(np.cross(f, Z))
        u = np.cross(s, f)
        for m in range(-3, 4):
            r = 25 * math.sqrt(1 - (m / 4) ** 2)
            for k in range(6):
                a = math.tau * k / 6
                o = s * math.cos(a) + u * math.sin(a)
                w.part = "pigeon"
                w.plate(c + f * 25 * m + o * r, o, f, (r * 1.0, 11, 23), SKY if abs(m) < 3 else ROPE)
        for e in (-1, 1):
            for m in range(6):
                for k in range(2):
                    p = c + s * e * (42 + 37 * m) * (0.35 + 0.65 * open_) + u * (10 + 26 * m * (1.1 - open_)) - f * (30 * k + 5 * m)
                    if fits(p, 440, 1172):
                        w.part = "wing"
                        w.plate(p, u, f, (34, 9, 29 if k == 0 else 26), W.BLUE if m in (2, 3) and k == 0 else SKY)
    for i in range(520):                                                     # you can not see the ground any more
        g = i * W.GOLDEN
        r = 1130 * math.sqrt((i + 0.5) / 520)
        o = np.array([math.sin(g), 0, -math.cos(g)])
        puff = 46 * math.sin(o[0] * r / 130 + 1.1 * math.sin(o[2] * r / 170)) * math.cos(o[2] * r / 120)
        p = o * r + UP * (-800 + puff)
        if r < 210 or not fits(p, 600, 1165):
            continue
        for k, q in enumerate(W.fibonacci(5)):
            if q[1] > -0.5 and (puff > 6 or k == 0):
                w.part = "cloud"
                w.plate(p + q * 38, q, W.tangent_pair(q)[0], (52, 14, 52), SKY if puff > 32 and k == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "string", "man", "asleep", "ring", "ice", "cord", "basket", "pigeon", "wing", "net", "silk", "cloud")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -120, -1170], [0, -60, 0], 124),
    "teeth": eye([420, -640, -780], [0, -760, -60], 80),
    "pigeon": eye([-420, -200, -1080], [-640, -420, -420], 96),
    "side": eye([1020, 200, -540], [0, -60, 0], 112),
}
PARTS = {"nucleus": "Ropebridge", "membrane": "Swirl", "cytoplasm": ("Highfive", "even"), "sky": "Moonrise"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
