"""They walked for five weeks to get an egg.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fiveweeksforanegg"
SEED = 2938
NAME = "It Was for an Egg"
DESCRIPTION = "They wanted an egg. It was a penguin's, and that sort of penguin only does it in the winter, in the dark, at the bottom of the world. So three of them went. It was so cold that their teeth broke. It was so cold that when he looked up his clothes froze, and he had to walk like that, looking up. And the tent blew away, and they lay down and they sang. And then they found the tent. They got three eggs, and he took them to the museum, all by himself, after, because the others were dead, and the man at the museum said, who are you, this is not an egg shop."
SUBJECT = "The Winter Journey to Cape Crozier, 1911: Cherry-Garrard, Wilson and Bowers hauling sledges through polar night to collect emperor penguin eggs, stone igloo and lost tent"
ORIGIN = {
    "maker": "three men, a tent, and a sledge that would not go",
    "today": "it is the middle of the winter, and he has got it in his mittens",
    "needs": "you not to drop it",
}
SKYLIGHT, MEN, WOOL = W.TEAMS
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


def fill(w, p, n, al, size, dom, part, near=455.0):
    if fits(p, near, 1160):
        w.part = part
        w.plate(p, n, al, size, dom)


def mitten(w, e):
    """One hand, coming up from underneath, and it goes round. e says which one."""
    for i in range(16):                                                      # the big part: it is a piece of a ball, a bit bigger than the egg
        la = -1.42 + 1.62 * i / 15
        m = max(3, int(2.35 * 520 * math.cos(la) / 58))
        for j in range(m):
            lo = -1.02 + 2.24 * (j + 0.5) / m
            o = np.array([e * math.cos(la) * math.cos(lo), math.sin(la), -math.cos(la) * math.sin(lo)])
            for k, r in enumerate((478.0, 548.0)):
                rr = r + (26 * math.sin(3 * la) if k else 0)
                edge = i == 15 or j in (0, m - 1)
                if k == 0 or not edge:
                    fill(w, o * rr, o, UP + 0.001 * X, (2.24 * rr * math.cos(la) / m * 0.9 + 4, 20, 52), WOOL if k or (i + j) % 6 else W.BLUE, "palm" if k else "lining", 440)
    for i in range(9):                                                       # the thumb goes over the front
        t = i / 8
        g = 0.55 + 0.95 * t
        o = np.array([e * math.cos(g), 0.10 + 0.32 * math.sin(math.pi * t * 0.8), -math.sin(g)])
        o = W.unit(o)
        c = o * 560
        d = W.unit(np.array([-e * math.sin(g), 0.16, -math.cos(g)]))
        up = np.cross(o, d)
        r = 74 * math.sqrt(max(0.05, 1 - max(0.0, t - 0.55) ** 2 / 0.23))
        for k in range(9):
            a = math.tau * k / 9
            q = o * math.cos(a) + up * math.sin(a)
            fill(w, c + q * r, q, d, (math.tau * r / 9 * 0.86, 15, 56), WOOL, "thumb", 440)
    for i in range(7):                                                       # the wrist, and the fur on it
        c = np.array([e * (330 + 46.0 * i), -560 - 52.0 * i, -130 - 14.0 * i])
        d = W.unit(np.array([e * 46.0, -52.0, -14.0]))
        x, y = W.tangent_pair(d)
        fur = i in (1, 2)
        for k in range(18):
            a = math.tau * k / 18
            q = x * math.cos(a) + y * math.sin(a)
            r = 172 + (34 if fur else 0) + (8 if k % 2 else 0)
            fill(w, c + q * r, q + (d * 0.4 * (-1) ** k if fur else 0), d, (52, 17, 58 if not fur else 66), W.BLUE if fur else MEN, "fur" if fur else "sleeve")


def build(w):
    mitten(w, -1)
    mitten(w, 1)
    for k in range(4):                                                       # the sky was doing curtains
        for i in range(46):
            t = -1 + 2 * i / 45
            g = 2.55 * t
            r = 1040 - 120 * k + 46 * math.sin(6 * t + k * 1.7)
            y0 = 240 + 120 * k + 90 * math.sin(3.1 * t + 1.3 * k)
            o = np.array([math.sin(g), 0, math.cos(g)])
            n = W.unit(o + np.array([math.cos(g), 0, -math.sin(g)]) * 0.9 * math.cos(6 * t + k * 1.7))
            for m in range(5 - (i * 7 + k) % 3):
                rr = min(r, math.sqrt(max(1.0, 1130.0 ** 2 - (y0 + 66 * m) ** 2)))
                fill(w, o * rr + UP * (y0 + 66 * m), n, UP, (44 - 5 * m, 12, 61), SKYLIGHT if m else W.BLUE, "curtain", 520)
    for i in range(-15, 16):                                                 # the ice, and it is all in ridges, and they had to go over every one
        for j in range(-17, 17):
            x, z = 62.0 * i, 62.0 * j
            y = -800 + 60 * abs(math.sin(z / 210 + 0.5 * math.sin(x / 300))) + 10 * math.sin(x / 90)
            s = math.cos(z / 210) * (1 if math.sin(z / 210) > 0 else -1)
            fill(w, np.array([x, y, z]), UP - Z * 0.29 * s, Z, (57, 15, 56), W.BLUE if (3 * i + j) % 7 == 0 else MEN if abs(math.sin(z / 210)) < 0.35 else SKYLIGHT, "ice", 600)
    for i in range(3):                                                       # them, and the sledge, and the string
        c = np.array([-470.0 + 150 * i, -742.0, -640 + 20.0 * i])
        man(w, c, W.unit(UP - X * 0.22), -X + Z * -0.15, MEN, 1.05, ((0.2, 0.0), (0.5, 0.1)), stride=0.5, part="man")
        T.limb(w, [c + UP * 86 + X * 14, c + UP * 58 + X * 90, np.array([110.0, -712, -590])], 6, W.BLUE, 60)
    for z in (-34, 34):
        T.limb(w, [np.array([100.0, -700, -590 + z]), np.array([130.0, -742, -590 + z]), np.array([420.0, -742, -590 + z])], 9, WOOL, 46)
    for i in range(6):
        for j in (-1, 0, 1):
            fill(w, np.array([150.0 + 48 * i, -716, -590 + 34.0 * j]), UP, X, (31, 11, 44), WOOL, "sledge")
        for m in range(1 + (i * 2) % 3):
            fill(w, np.array([150.0 + 48 * i, -690 + 34.0 * m, -590]), UP, X, (74, 29, 43), MEN if (i + m) % 2 else WOOL, "luggage")
    top = np.array([690.0, 520, -520])                                       # the tent. It went
    d = W.unit(np.array([0.35, 0.85, -0.25]))
    x, y = W.tangent_pair(d)
    for k in range(8):
        g = math.tau * k / 8
        for m in range(1, 7):
            r = 30.0 * m
            for e in range(max(1, m // 2)):
                h = g + (e + 0.5 - max(1, m // 2) / 2) * 0.785 / max(1, m // 2)
                q = x * math.cos(h) + y * math.sin(h)
                flap = 24 * math.sin(k * 2.2 + m)
                fill(w, top - d * 46 * m + q * (r + (flap if m > 4 else 0)), q + d * 0.62, d - q * 0.6, (r * 0.785 / max(1, m // 2) * 0.86, 12, 50), WOOL if k % 2 else MEN, "tent")
    for i in range(26):                                                      # and them, that it belonged to. They were all round one another, for the warm
        a, r = i * W.GOLDEN, 44 * math.sqrt(i + 0.5)
        c = np.array([-120.0 + r * math.cos(a) * 1.5, -735.0, 760 + r * math.sin(a)])
        if fits(c + UP * 60, 500, 1130):
            f = W.unit(np.array([120.0 - c[0], 0, 760 - c[2]]) + 0.1)
            for m in range(4):
                for k in range(6):
                    g = math.tau * k / 6
                    q = np.array([math.cos(g), 0, math.sin(g)])
                    rr = (24, 30, 26, 15)[m]
                    fill(w, c + UP * 28 * m + q * rr, q, UP, (rr * 0.92, 10, 25), W.BLUE if q @ f > 0.5 and m < 3 else SKYLIGHT, "penguin")
            fill(w, c + UP * 100 + f * 10, UP, f, (17, 15, 34), WOOL, "penguin")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "tent", "sledge", "luggage", "thumb", "lining", "palm", "fur", "sleeve", "penguin", "curtain", "ice")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1170], [0, -30, 0], 114),
    "sledge": eye([260, -500, -1020], [-220, -680, -560], 92),
    "tent": eye([300, 220, -1000], [700, 440, -460], 88),
    "penguins": eye([380, -380, 1040], [-160, -560, 520], 104),
}
PARTS = {"nucleus": "Henhouse", "membrane": "Ascent", "cytoplasm": ("Mitten", "even"), "sky": "Icebergs"}
FLORA = [
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("YetiCrab", "Space", 4), ("Mammuthus", "Mass", 2), ("Bear", "Mass", 2), ("Wolf", "Charge", 2), ("Smilodon", "Time", 2))]
HIVES = []
