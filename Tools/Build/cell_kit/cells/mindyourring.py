"""It is only a hand, and it has got a ring on, and that is all that it has got on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "mindyourring"
SEED = 2910
NAME = "She Did Not Care for It at All"
DESCRIPTION = "He was in the cellar, and it was nearly Christmas, and he had not been up for his dinner. He had a glass thing that glowed, and he had put a black box over it, so there was not any light at all. And there was a bit of card on the other side of the room, and it was shining. So something was coming out through the box. He put a book in the way. It went through the book. He put a plank in the way, and it went through that. And then he put his own hand in the way. And he did not tell anybody. He did not even tell his wife, he only told her that he was busy. He thought that he had gone mad. And at last he fetched her down, and he said, put your hand there, and keep still. And it was a quarter of an hour. And then he showed her. And there were all her bones, right to the ends. And there was her ring, and it was not touching anything, it was only going round. And she said, I have seen my death. And she went back upstairs, and she did not ever come down there again. He did not know what they were. So he called them X. He was going to think of a proper name for them afterwards."
SUBJECT = "Wilhelm Rontgen discovers X-rays 1895, Hand mit Ringen, Anna Bertha Ludwig, first medical radiograph, hand bones and wedding ring"
ORIGIN = {
    "maker": "a man who had not been up for his dinner",
    "today": "she has kept still for a quarter of an hour",
    "needs": "a proper name",
}
BONE, FLESH, GOLD = W.TEAMS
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


def bone(w, a, b, r0, r1, waist=0.62):
    """A finger bone. It is thin in the middle, and it has got a knob at each end."""
    d = b - a
    L = np.linalg.norm(d)
    d = d / L
    n = max(4, round(L / 34))
    e1, e2 = W.tangent_pair(d)
    for m in range(n):
        t = (m + 0.5) / n
        r = (r0 * (1 - t) + r1 * t) * (waist + (1 - waist) * abs(2 * t - 1) ** 2.2)
        k = max(6, round(math.tau * r / 30))
        for i in range(k):
            g = math.tau * (i + 0.5 * (m % 2)) / k
            o = e1 * math.cos(g) + e2 * math.sin(g)
            p = a + d * L * t + o * r
            if fits(p, 440, 1168):
                w.part = "bone"
                w.plate(p, o, d, (math.tau * r / k * 0.9, 12, L / n * 0.92), BONE if m in (0, n - 1) else W.BLUE)
    for c, r, s in ((a, r0, -1), (b, r1, 1)):
        for q in W.fibonacci(9):
            if q @ d * s > 0.25 and fits(c + q * r, 440, 1168):
                w.plate(c + q * r, q, W.tangent_pair(q)[0], (r * 0.62, 11, r * 0.62), BONE)


def build(w):
    zz = 90.0                                                                # it is a left one, and the core is where the ring is
    fingers = [                                                              # where each one starts, at the wrist, and where the knuckles go
        [(-250, -640), (-520, -330), (-742, -60), (-890, 150)],              # the thumb
        [(-120, -610), (-250, -110), (-420, 330), (-500, 590), (-545, 760)],
        [(-20, -600), (-0, -470), (-150, 520), (-165, 800), (-172, 990)],
        [(80, -610), (150, -455), (250, 500), (292, 760), (318, 930)],
        [(180, -640), (330, -150), (600, 210), (720, 410), (795, 555)],
    ]
    for f, pts in enumerate(fingers):
        P = [np.array([x, y, zz + 0.0]) for x, y in pts]
        for j in range(len(P) - 1):
            r = 60 - 9 * j - (6 if f == 4 else 0)
            if f in (2, 3) and j == 1:                                       # these two go behind the core
                a, b = P[j], P[j + 1]
                mid = np.array([(-60.0 if f == 2 else 200.0), 0.0, 545.0])
                last = a
                for m in range(1, 9):
                    t = m / 8
                    p = a * (1 - t) ** 2 + (mid * 2 - (a + b) / 2) * 2 * t * (1 - t) + b * t * t
                    e = W.unit(p - last)
                    s = np.cross(e, Z)
                    k = 10
                    for i in range(k):
                        g = math.tau * i / k
                        o = W.unit(np.cross(s, e)) * math.cos(g) + W.unit(s) * math.sin(g)
                        rr = 36 + 20 * abs(2 * t - 1.1) ** 2
                        q = (p + last) / 2 + o * rr
                        if fits(q, 440, 1168):
                            w.part = "bone"
                            w.plate(q, o, e, (math.tau * rr / k * 0.9, 12, np.linalg.norm(p - last) * 0.45), BONE if m in (1, 8) else W.BLUE)
                    last = p
                continue
            gap = W.unit(P[j + 1] - P[j]) * 13
            bone(w, P[j] + gap, P[j + 1] - gap, r, r - 9)
        tip = P[-1]
        d = W.unit(P[-1] - P[-2])
        for i in range(7):                                                   # there is a bit at the end like a spade
            g = -1.3 + 2.6 * i / 6
            o = d * math.cos(g) + np.cross(Z, d) * math.sin(g)
            q = tip + o * 32
            if fits(q, 440, 1172):
                w.part = "bone"
                w.plate(q, Z, o, (15, 16, 22), BONE)
    for i, (x, y, r) in enumerate(((-150, -705, 42), (-70, -690, 44), (20, -685, 48), (110, -700, 42), (-105, -785, 46), (-10, -775, 50), (85, -790, 46), (165, -765, 32))):      # eight little ones that nobody can remember
        for q in W.fibonacci(26):
            p = np.array([x, y, zz]) + q * r
            if fits(p, 440, 1168):
                w.part = "wrist"
                w.plate(p, q, W.tangent_pair(q)[0], (r * 0.64, 11, r * 0.64), BONE if i % 3 == 0 else W.BLUE)
    for x, r in ((-85, 62), (110, 48)):
        bone(w, np.array([x * 1.0, -850.0, zz]), np.array([x * 0.9, -1090.0, zz]), r, r * 0.8, 0.8)
    for k in range(5):                                                       # and there was her ring, and it was not touching anything
        r = 505 + 27 * math.sin(math.pi * k / 4)
        n = 64
        tilt = W.unit(np.array([0.18, 1.0, -0.42]))
        a, b = W.tangent_pair(tilt)
        for i in range(n):
            g = math.tau * i / n
            o = a * math.cos(g) + b * math.sin(g)
            p = o * r + tilt * 27 * (k - 2)
            w.part = "ring"
            w.plate(p, o + tilt * 0.3 * (k - 2), np.cross(tilt, o), (25, 16, math.tau * r / n * 0.93), GOLD)
    def edge(x, y):
        """How far it is from the bones, so that you can see where the rest of her was."""
        best = 1e9
        for pts in fingers:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                dx, dy = x1 - x0, y1 - y0
                t = max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy)))
                best = min(best, math.hypot(x - x0 - dx * t, y - y0 - dy * t))
        t = max(0, min(1, (-600 - y) / 500))
        best = min(best, math.hypot(x, y + 600 + 500 * t) - 75)
        if -560 < y < 380:                                                   # the flat of it
            t = (y + 560) / 940
            left, right = -190 - 200 * t, 250 + 170 * t
            best = min(best, 60 if left < x < right else min(abs(x - left), abs(x - right)) + 60)
        return best
    for i in range(-24, 25):
        for j in range(-26, 27):
            x, y = 46.0 * (i + 0.5 * (j % 2)), 42.0 * j
            d = edge(x, y)
            p = np.array([x, y, zz + 60 + 0.00012 * (x * x + y * y)])
            if 92 < d < 135 and fits(p, 470, 1168):
                w.part = "flesh"
                w.plate(p, Z, X, (39, 10, 42), FLESH)
            elif d <= 92 and (i + j) % 3 == 0 and fits(p + Z * 90, 490, 1165):
                w.part = "flesh"
                w.plate(p + Z * 90, Z, X, (30, 8, 32), W.BLUE)
    for i in range(80):                                                      # something was coming out, through the box
        g = i * W.GOLDEN
        s = 0.14 + 0.62 * math.sqrt((i + 0.5) / 80)
        q = np.array([math.sin(s) * math.cos(g), math.sin(s) * math.sin(g), 0])
        for m in range(3):
            p = q * (560 + 230 * m) * 1.15 + Z * (1010 - 200 * m - 120 * ((i * 0.7549) % 1))
            if fits(p, 480, 1165):
                w.part = "ray"
                w.plate(p, W.tangent_pair(W.unit(q))[0], np.array([q[0], q[1], -0.55]), (9, 9, 58), GOLD if i % 4 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ring", "bone", "wrist", "flesh", "ray")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1175], [0, -20, 0], 122),
    "ring": eye([420, 520, -780], [0, 60, 0], 100),
    "fingers": eye([-460, 480, -860], [-300, 520, 80], 96),
    "behind": eye([260, 120, 1130], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Anyprizefromthetop", "membrane": "Inthepalm", "cytoplasm": ("Rod", "even"), "sky": "Coal"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
