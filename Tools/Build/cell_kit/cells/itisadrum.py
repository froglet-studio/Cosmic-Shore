"""They have all put their arms in the air, and the picture is being taken with a drum.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itisadrum"
SEED = 2722
NAME = "Lie Still, It Is Only a Big Magnet With a Drum in It"
DESCRIPTION = "You are mostly water, and each bit of the water is a small spinning top, and as a rule they point wherever they like. Slide into the tube, and they all turn and stand in line. Then there is a knock, and they all fall over, and one by one they get up again, and the ones in fat get up quicker than the ones in water. Each of them hums while it does it. All that the machine does is knock and listen, knock and listen, one slice after another. That is what the noise is. Somebody will ask what music you would like, and you will not hear it."
SUBJECT = "An MRI scanner that shows which part of the brain is working, its coils banging, and the person inside it."
ORIGIN = {
    "maker": "a very big cold magnet, and somebody knocking",
    "today": "slice nine of thirty",
    "needs": "you to lie still",
}
RING, TABLE, YOU = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def ring(w):
    """The magnet: a drum with a hole through it for a person, wound with miles of wire in a bath of helium."""
    for a in range(-6, 7):
        z = 62.0 * a
        for r, name, dom, thick, step in ((652, "bore", W.BLUE, 9, 66), (890, "case", RING, 11, 88)):
            n = int(math.tau * r / step)
            for i in range(n):
                f = math.tau * (i + 0.5 * (a % 2)) / n
                o = np.array([math.cos(f), math.sin(f), 0])
                if name == "case" and 0.55 < f < 1.35 and abs(a) < 6:
                    continue                                                 # a piece of the case off, to see the winding
                p = o * r + np.array([0, 0, z])
                if fits(p, far=1135):
                    w.part = name
                    w.plate(p, o if name == "case" else -o, [0, 0, 1], (step - 6, thick, 56), dom if (i + a) % 7 else W.BLUE)
    for s in (-1, 1):                                                        # its two faces
        for r in (700, 768, 836):
            n = int(math.tau * r / 70)
            for i in range(n):
                f = math.tau * i / n
                o = np.array([math.cos(f), math.sin(f), 0])
                w.part = "face"
                w.plate(o * r + np.array([0, 0, 412.0 * s]), [0, 0, s], o, (math.tau * r / n - 6, 9, 61), RING if r != 768 else W.BLUE)
    for a in range(-10, 11):                                                 # the winding
        for m in range(2):
            r = 752 + 58 * m
            n = int(math.tau * r / 66)
            for i in range(n):
                f = math.tau * i / n
                if not 0.42 < f < 1.48:
                    continue
                o = np.array([math.cos(f), math.sin(f), 0])
                w.part = "winding"
                w.plate(o * r + np.array([0, 0, 34.0 * a]), o, [-o[1], o[0], 0], (24, 24, 60), YOU if a % 5 else W.BLUE)


def person(w):
    """You, lying still, with your toes this way."""
    y = -566.0
    z = lambda t: np.array([0, y, t])
    p = lambda a, b, c: np.array([a, y + b, c])
    w.part = "you"
    for s in (-1, 1):
        T.limb(w, [p(62 * s, 8, -340), p(56 * s, 16, -610), p(50 * s, 0, -850)], 44, YOU, 34, lambda t: 1.15 - 0.45 * t)
        T.limb(w, [p(54 * s, 0, -856), p(66 * s, 74, -880)], 30, W.BLUE, 28)
        T.limb(w, [p(138 * s, 28, 40), p(170 * s, -6, -170), p(140 * s, 6, -390)], 28, YOU, 32)
    T.limb(w, [p(0, 14, -330), p(0, 30, -130), p(0, 28, 70)], 104, YOU, 36)
    T.limb(w, [p(0, 24, 84), p(0, 24, 140)], 42, YOU, 28)
    T.ball(w, p(0, 26, 226), 82, UP, lambda o: YOU, 32, 12, None, 1.0)


def table(w):
    for i in range(-4, 5):
        for j in range(-19, 11):
            x = 52.0 * i
            p = np.array([x, -690 + 0.0011 * x * x, 52.0 * j])
            if fits(p, 480, 1130):
                w.part = "table"
                w.plate(p, W.unit([-0.0022 * x, 1, 0]), [0, 0, 1], (46, 13, 46), TABLE if abs(i) < 4 else W.BLUE)
    for i in range(5):
        for j in range(4):
            for s in (-1, 1):
                p = np.array([110.0 * s, -760 - 42.0 * i, -600 - 48.0 * j])
                if fits(p, far=1130):
                    w.part = "foot"
                    w.plate(p, [s, 0, 0], UP, (42, 13, 38), TABLE)


def tops(w):
    """The small tops in the water in you, all standing in line, and one slice of them knocked over."""
    for i in range(-5, 6):
        for j in range(-4, 7):
            for k in range(-4, 5):
                c = np.array([96.0 * i, 92.0 * j - 40, 96.0 * k])
                r = np.linalg.norm(c)
                if not (478 < r < 600 and math.hypot(c[0], c[1]) < 590) or c[1] < -430:
                    continue
                if (i + j + k) % 2:
                    continue
                hit = k in (-2, -1)
                f = 0.9 * i + 0.7 * j
                d = W.unit([0.10 * math.sin(i), 0.10 * math.cos(j), 1.0]) if not hit else W.unit([math.cos(f), math.sin(f), 0.25])
                u, v = W.tangent_pair(d)
                w.part = "top"
                w.plate(c, u, d, (10, 10, 54), YOU if hit else TABLE)
                for e in range(5):
                    g = math.tau * e / 5
                    o = u * math.cos(g) + v * math.sin(g)
                    w.plate(c + o * 15 + d * 4, W.unit(o - 0.5 * d), np.cross(d, o), (17, 7, 17), YOU if hit else TABLE)


def knock(w):
    """Knock, and listen."""
    for m in range(4):
        r = 612 - 0.0 * m
        for i in range(54):
            f = math.tau * i / 54
            o = np.array([math.cos(f), math.sin(f), 0])
            z = -500 - 74.0 * m + 26 * math.sin(6 * f)
            p = o * (r + 30 * m) + np.array([0, 0, z])
            if (i // 3 + m) % 3 and fits(p, far=1110) and (o[1] > -0.75):
                w.part = "knock"
                w.plate(p, o, [-o[1], o[0], 0], (17, 9, 50), YOU if m % 2 else W.BLUE)


def slices(w):
    """The pictures so far: you, a slice at a time."""
    for q in range(6):
        f = math.pi * (0.10 + 0.16 * q)
        c = np.array([930 * math.cos(f), 60 + 90 * math.sin(3 * f), 930 * math.sin(f) * 0.62 + 420])
        c = c * min(1.0, 1010 / np.linalg.norm(c))
        n = W.unit(-c)
        x = W.unit(np.cross(UP, n))
        y = np.cross(n, x)
        big = 74 + 18 * math.sin(math.pi * (q + 0.5) / 6)
        for a in range(-5, 6):
            for b in range(-5, 6):
                u, v = 24.0 * a, 24.0 * b
                r = math.hypot(u / 0.86, v)
                fold = math.sin(0.085 * u + 2.0 * math.sin(0.06 * v + q)) * math.sin(0.08 * v + q)
                on = r < big * 1.25
                p = c + x * u + y * v
                if fits(p, 640, 1135):
                    w.part = "picture"
                    w.plate(p, n, x, (21, 9 + 9 * on, 21), (YOU if fold > 0.05 and abs(u) > 11 and r < big else W.BLUE) if on else TABLE)


def build(w):
    person(w)
    tops(w)
    knock(w)
    ring(w)
    table(w)
    slices(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "you", "top", "winding", "table", "bore", "face", "case", "knock", "picture", "foot")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 200, -1060], [0, -60, 0], 110),
    "feet": eye([200, -330, -1080], [0, -470, 0], 100),
    "slice": eye([-120, 60, -760], [120, 60, 0], 110),
    "pictures": eye([-200, 330, 480], [120, 60, 960], 112),
}
PARTS = {"nucleus": "Marchingband", "membrane": "Symphony", "cytoplasm": ("Marchpast", "rings"), "sky": "Gauze"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("Kitten", "Mass", 3), ("Hare", "Time", 3), ("Moth", "Space", 3))]
HIVES = []
