"""It is running on a cup of tea.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onacupoftea"
SEED = 2756
NAME = "It Will Go Until the Tea Is Cold"
DESCRIPTION = "There is a wheel, and it is going round, and it is standing on a cup of tea. Nothing is plugged in. Underneath there is a warm plate and on the top there is a cool one, and between them there is a big loose lid that goes up and down and sends the air from one to the other. When it is by the tea it swells and pushes. When it is by the top it shrinks and pulls. A minister of the church thought of it, because steam engines kept blowing up and he had to bury people. This one has never hurt anybody. It will go on till the tea is cold and then it will be nobody's fault."
SUBJECT = "A Stirling engine, a flywheel driven by hot and cold air under a displacer, running on the heat of a mug."
ORIGIN = {
    "maker": "the Reverend Robert Stirling, of Kilmarnock",
    "today": "the tea is still quite warm",
    "needs": "milk, no sugar",
}
IRON, MUG, WARM = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
X = np.array([1.0, 0, 0])
Z = np.array([0.0, 0, 1.0])
SPIN = 0.5


def wheel(w):
    """The wheel, going round the core, with six spokes that stop short."""
    for z in (-74, 74):
        for r, thick in ((742, 24), (688, 15)):
            n = 78
            for i in range(n):
                g = math.tau * i / n
                o = np.array([math.cos(g), math.sin(g), 0])
                w.part = "wheel"
                w.plate(o * r + Z * z, Z if r < 700 else o, np.cross(Z, o), (46, thick, math.tau * r / n - 4), IRON if (i // 3) % 5 else W.BLUE)
    n = 78
    for i in range(n):
        g = math.tau * i / n
        o = np.array([math.cos(g), math.sin(g), 0])
        w.part = "tread"
        w.plate(o * 726, o, np.cross(Z, o), (94, 13, math.tau * 726 / n - 5), W.BLUE)
    for m in range(6):
        g = SPIN + math.tau * m / 6
        o = np.array([math.cos(g), math.sin(g), 0])
        t = np.cross(Z, o)
        for e in (-1, 1):
            for k in range(5):
                bend = 34 * math.sin(math.pi * k / 4)
                w.part = "spoke"
                w.plate(o * (474 + 45 * k) + t * bend + Z * 40 * e, Z, o, (34 - 3 * k, 18, 42), IRON)
    n = 48
    for i in range(n):                                                       # the boss of it, open in the middle for you
        g = math.tau * i / n
        o = np.array([math.cos(g), math.sin(g), 0])
        for z in (-50, 50):
            w.part = "boss"
            w.plate(o * 452 + Z * z, Z, np.cross(Z, o), (30, 18, math.tau * 452 / n - 4), W.BLUE if i % 4 else IRON)


def disc(w, y, r1, dom, part, thick=16, alt=5):
    for m in range(9):
        r = r1 * (m + 0.55) / 9
        n = max(6, int(math.tau * r / 58))
        for i in range(n):
            g = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = part
            w.plate(o * r + UP * y, UP, o, (math.tau * r / n - 5, thick, r1 / 9 - 5), W.BLUE if (i + 2 * m) % alt == 0 else dom)


def drum(w):
    """The warm plate, the cool plate, the loose lid between them, and the see-through wall of the drum."""
    disc(w, -958, 520, WARM, "hot", 17)
    disc(w, -768, 520, IRON, "cold", 17)
    disc(w, -880, 440, W.BLUE, "lid", 22, 99)
    for i in range(20):
        g = math.tau * i / 20
        o = np.array([math.cos(g), 0, math.sin(g)])
        for k in range(4):
            w.part = "bolt"
            w.plate(o * 512 + UP * (-934 + 47 * k), o, UP, (22, 14, 43), W.BLUE)


def rods(w):
    """What the wheel turns and what turns the wheel."""
    for z, g, foot, dom in ((-150, -0.9, np.array([-300.0, -750, -210]), WARM), (150, -2.4, np.array([300.0, -750, 210]), WARM)):
        crank = np.array([math.cos(g) * 640, math.sin(g) * 640, z])
        n = 9
        for k in range(n):
            p = foot + (crank - foot) * (k + 0.5) / n
            long = np.linalg.norm(crank - foot) / n
            for e in (-1, 1):
                w.part = "rod"
                w.plate(p + Z * 11 * e, Z, crank - foot, (27, 14, long - 3), dom)
        for q in W.fibonacci(18):
            w.part = "knob"
            w.plate(crank + q * 34, q, W.tangent_pair(q)[0], (23, 13, 23), W.BLUE)
        for m in range(3):
            for i in range(12):
                a = math.tau * i / 12
                o = np.array([math.cos(a), 0, math.sin(a)])
                w.part = "pot"
                w.plate(foot * [1, 0, 1] + UP * (-744 + 40 * m) + o * 62, o, UP, (29, 13, 37), WARM if m == 1 else W.BLUE)
    for e in (-1, 1):                                                        # and what holds it up
        for s in (-1, 1):
            a = np.array([330.0 * s, -745, 168.0 * e])
            b = np.array([455.0 * s, 20, 150.0 * e])
            for k in range(13):
                w.part = "stand"
                p = a + (b - a) * (k + 0.5) / 13
                w.plate(p, Z, b - a, (36, 17, 57), MUG)


def mug(w):
    """The mug, and it says something on it, and the steam that got away."""
    for m in range(4):
        r = 392 - 7 * m
        for i in range(40):
            g = math.tau * i / 40
            o = np.array([math.cos(g), 0, math.sin(g)])
            y = -985 - 41 * m
            if y * y + r * r < 1163 ** 2:
                w.part = "mug"
                w.plate(o * r + UP * y, o, UP, (math.tau * r / 40 - 4, 16, 38), MUG if m != 1 else W.BLUE)
    for s in range(10):
        g = math.tau * s / 10 + 0.2
        for k in range(26):
            t = k / 26
            r = 590 + 210 * t + 34 * math.sin(9 * t + s)
            a = g + 0.55 * t
            p = np.array([math.cos(a) * r, -880 + 1250 * t, math.sin(a) * r])
            q = np.array([math.cos(a + 0.02) * (r + 8 + 11 * math.cos(9 * t + s)), -880 + 1250 * t + 48, math.sin(a + 0.02) * (r + 8 + 11 * math.cos(9 * t + s))])
            if fits(p, 560, 1150) and abs(p[2]) > 215:
                w.part = "steam"
                w.plate(p, [math.cos(a), 0, math.sin(a)], q - p, (44 * math.sin(math.pi * (0.1 + 0.85 * t)), 9, 45), WARM if s % 3 else W.BLUE)


def spoon(w):
    """And a biscuit, because it has been a long afternoon."""
    c = np.array([690.0, -720.0, -330.0])
    n = W.unit([-0.35, 0.8, -0.6])
    a, b = W.tangent_pair(n)
    for m in range(4):
        r = 24 + 44 * m
        k = max(6, int(math.tau * r / 42))
        for i in range(k):
            g = math.tau * i / k
            o = a * math.cos(g) + b * math.sin(g)
            if m == 3 and 0.2 < g < 1.3 or not fits(c + o * r, far=1150):
                continue
            for e in (-1, 1):
                w.part = "biscuit"
                w.plate(c + o * r + n * 20 * e, n * e, o, (math.tau * r / k - 4, 15, 41), WARM if e > 0 else MUG)


def build(w):
    wheel(w)
    rods(w)
    drum(w)
    mug(w)
    spoon(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "knob", "rod", "spoke", "wheel", "boss", "tread", "biscuit", "pot", "stand", "lid", "hot", "cold", "bolt", "mug", "steam")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([420, 160, -1080], [0, -110, 0], 114),
    "drum": eye([-520, -480, -900], [0, -820, 0], 96),
    "wheel": eye([1050, 300, -300], [0, 0, 0], 106),
    "above": eye([-420, 960, -460], [0, -100, 0], 104),
}
PARTS = {"nucleus": "Onehumportwo", "membrane": "Teapots", "cytoplasm": ("Elevenses", "layers"), "sky": "Bothsides"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
