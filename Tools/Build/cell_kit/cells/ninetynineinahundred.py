"""An atom of gold being fired at: small fast things sent at a sheet of gold atoms, nearly all going straight through and one coming straight back, with the core for the tiny heavy middle.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "ninetynineinahundred"
SEED = 2630
NAME = "It Is Mostly Not There"
DESCRIPTION = "It was as if you had fired a cannon at a sheet of tissue paper and it had come back and hit you. That is what he said. They sat in the dark for half an hour first, so that their eyes would be good enough, and counted flashes. Nearly all of them went through as if there was nothing there. There is nothing there. But one in eight thousand came back."
ORIGIN = {
    "maker": "a man with a grant, his friend, and a student who needed something to do",
    "today": "the afternoon one of them came back",
    "needs": "a dark room, a sheet of gold thinner than anything, and somebody patient",
}
SCREEN, LEAD, SHOT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
RING = 985.0                                                                 # the screen goes all the way round, just in case


def flight(b, turn):
    """One small fast thing: fired from the left, b off the middle, and pushed aside by what is in there."""
    k = 400 * math.exp(-(b / 330) ** 2)
    p, v, out = np.array([-930.0, b]), np.array([1.0, 0.0]), []
    for _ in range(520):
        out.append(p.copy())
        r = np.linalg.norm(p)
        v = v + 5 * k * p / r ** 3
        p = p + 5 * v
        if np.linalg.norm(p) > 940 and len(out) > 30:
            break
    c, s = math.cos(turn), math.sin(turn)
    return [np.array([q[0], q[1] * c, q[1] * s]) for q in out]


def shots(w):
    """The paths: straight as string a long way out, bent near the middle, and one straight back."""
    ends = []
    for j, (b, n) in enumerate(((8, 1), (150, 5), (300, 8), (440, 11), (585, 14), (730, 16))):
        for i in range(n):
            turn = math.tau * (i + 0.37 * j) / n + 0.4
            path = flight(b, turn)
            keep = [q for q in path if 462 < np.linalg.norm(q)]
            if j == 0:
                keep = [q + np.array([0, 0.055 * t, 0]) for t, q in enumerate(keep)]
            pts = keep[:: 9 if j else 6]
            w.part = "the one that came back" if j == 0 else "shots"
            if j == 0:
                w.rod(pts, 40, 26, 44, SHOT, normal=[0, 0, 1])
            else:
                for t in range(len(pts) - 1):                                # a dotted line, closer together where it is slowed
                    if (t + i) % 3 == 2:
                        continue
                    d = pts[t + 1] - pts[t]
                    w.plate((pts[t] + pts[t + 1]) / 2, W.unit(pts[t]), d, (24 if j < 3 else 17, 11, np.linalg.norm(d) * 0.84), SHOT)
            ends.append((keep[-1], j))
    return ends


def screen(w, ends):
    """The glowing screen, a hoop on its edge all the way round, with a gap for the gun and a flash wherever one lands."""
    for i in range(84):
        a = math.tau * i / 84
        o = np.array([math.cos(a), 0, math.sin(a)])
        if o[0] < -0.955 or (o[2] < -0.80 and abs(o[0]) < 0.52):
            continue
        for h in range(-3, 4):
            w.part = "screen"
            p = o * (RING - 9 * h * h * 0.6) + UP * h * 62
            w.plate(p, o - UP * h * 0.09, UP, (71, 13, 58), SCREEN if (i + h) % 9 else W.BLUE)
        for h in (-1, 1):
            w.part = "hoops"
            w.plate(o * (RING - 30) + UP * h * 242, UP, np.cross(UP, o), (52, 18, 72), LEAD)
    for q, j in ends:                                                        # flashes
        o = W.unit([q[0], 0, q[2]]) if abs(q[1]) < 260 else W.unit(q)
        c = W.unit(q) * 955
        a, b = W.tangent_pair(W.unit(q))
        for m in range(7):
            f = math.tau * m / 7
            s = a * math.cos(f) + b * math.sin(f)
            w.part = "flashes"
            w.plate(c + s * (34 if j else 50), W.unit(q), s, (9, 9, 34 if j else 42), W.BLUE if m % 2 else SHOT)


def gun(w):
    """A lead box with a small hole in it, on the left, and the speck that does the firing."""
    c = np.array([-1010.0, 0, 0])
    for s in range(6):
        a = math.tau * s / 6
        o = np.array([0, math.cos(a), math.sin(a)])
        t = np.cross([1, 0, 0], o)
        for i in range(-1, 2):
            for x in (-62, 0, 62):
                w.part = "gun"
                w.plate(c + o * 172 + t * i * 60 + np.array([x, 0, 0]), o, [1, 0, 0], (56, 30, 58), LEAD)
        for r in (60, 112, 160):
            w.part = "gun"
            w.plate(c + np.array([92, 0, 0]) + o * r, [1, 0, 0], t, (46, 24, r * 1.06), LEAD if r != 112 else W.BLUE)


def microscope(w):
    """The little telescope that he looks through, pointed at one square of the screen, and the stool, which is where he has been since lunch."""
    o = W.unit([0.80, 0.0, -0.62])
    side = np.cross(UP, o)
    def tube(a, b, r0, r1, n, part, dom):
        d = W.unit(b - a)
        u, v = W.tangent_pair(d)
        rows = max(2, int(np.linalg.norm(b - a) / 46))
        for j in range(rows):
            t = (j + 0.5) / rows
            r = r0 + (r1 - r0) * t
            for i in range(n):
                f = math.tau * (i + 0.5 * (j % 2)) / n
                q = u * math.cos(f) + v * math.sin(f)
                w.part = part
                w.plate(a + (b - a) * t + q * r, q, d, (math.tau * r / n * 0.92, 14, np.linalg.norm(b - a) / rows * 0.9), dom)
    a = o * 700 + UP * 330
    tube(o * 890 + UP * 285, o * 640 + UP * 420, 34, 52, 8, "microscope", LEAD)
    tube(o * 630 + UP * 426, o * 540 + UP * 474, 66, 66, 9, "microscope", LEAD)
    for e in (-1, 1):
        w.part = "microscope"
        w.rod([o * 760 + UP * 330 + side * 30 * e, o * 880 + UP * 60 + side * 60 * e, o * 900 - UP * 260 + side * 90 * e], 30, 20, 60, LEAD, normal=o)


def foil(w):
    """The rest of the sheet: its other atoms, standing in rows a long way off, each a small hard thing in a great deal of nothing."""
    for y in range(-4, 5):
        for z in range(-4, 5):
            p = np.array([40 * ((y + z) % 2), 250.0 * y + 125 * (z % 2), 235.0 * z])
            r = np.linalg.norm(p)
            if not 530 < r < 1070 or (abs(p[1]) < 280 and r > 850):
                continue
            for q in W.fibonacci(10):
                w.part = "the other atoms"
                w.plate(p + q * 27, q, W.tangent_pair(q)[0], (28, 15, 28), W.BLUE if q[1] > 0.3 else LEAD)
            for i in range(14):                                              # and roughly where everything else might be
                a = math.tau * i / 14
                w.part = "the other atoms"
                w.plate(p + np.array([0, math.cos(a), math.sin(a)]) * 104, [1, 0, 0], [0, -math.sin(a), math.cos(a)], (7, 7, 22), W.BLUE)


def build(w):
    ends = shots(w)
    screen(w, ends)
    gun(w)
    microscope(w)
    foil(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the one that came back", "shots", "gun", "flashes", "microscope", "hoops", "the other atoms", "screen")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-150, 1060, -470], [0, 0, 20], 100),
    "gun": eye([-880, 420, -560], [80, -30, 40], 100),
    "level": eye([-240, 330, -1120], [0, 20, 0], 104),
    "bent": eye([640, 380, -640], [-160, 60, 60], 104),
}
PARTS = {"nucleus": "Teslacoil", "membrane": "Dragonhoard", "cytoplasm": ("Spark", "streams"), "sky": "Laboratory"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 6), ("Starling", "Time", 4), ("Tern", "Space", 3), ("Penguin", "Mass", 2))]
HIVES = []
