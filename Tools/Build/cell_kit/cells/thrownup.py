"""They throw it in the air and time how long it takes to come down.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thrownup"
SEED = 2697
NAME = "One Second Out Since the Dinosaurs"
DESCRIPTION = "They cool a ball of atoms until it can hardly be bothered to move, and throw it up in the air, about as high as a door. It goes up through a box where it is asked a question, and slows, and stops, and comes back down through the same box and is asked again. If the tuning is right, all of it gives the same answer. That is what a second is now. If somebody had started it when the dinosaurs went it would be out by less than one, and all of the clocks there are are only guessing at this one."
SUBJECT = "An atomic clock, a fountain of caesium atoms thrown up through a microwave box."
ORIGIN = {
    "maker": "a ball of atoms, thrown up in the air",
    "today": "the top of it, where it stops",
    "needs": "for somebody to ask it the same question twice",
}
TOWER, BEAM, ATOM = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def tower(w):
    """The tall quiet pipe they throw it up, cut open down the front, and the box half way where it is asked."""
    for j in range(-16, 17):
        y = 62 * j
        r = 520 if abs(y) < 780 else 520 - (abs(y) - 780) * 0.72
        n = int(math.tau * r / 66)
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            c = np.array([math.cos(f) * r, y, math.sin(f) * r])
            if math.sin(f) < -0.42 or not fits(c, 470, 1120):
                continue
            w.part = "pipe"
            w.plate(c, W.unit([math.cos(f), 0, math.sin(f)]), UP, (52, 9, 51), W.BLUE if j % 5 == 0 else TOWER)
    for j in (-9, -4, 4, 9):                                                 # the hoops that hold it up
        for i in range(60):
            f = math.tau * i / 60
            c = np.array([math.cos(f) * 590, 62.0 * j, math.sin(f) * 590])
            if fits(c):
                w.part = "hoop"
                w.plate(c, W.unit([math.cos(f), 0, math.sin(f)]), [-math.sin(f), 0, math.cos(f)], (30, 32, 50), TOWER if i % 6 else W.BLUE)


def cold(w):
    """Six lights that hold it still, and make it so cold that it can hardly be bothered to move."""
    c = np.array([0.0, -760.0, -60.0])
    ways = [W.unit(v) for v in ([1, 0.25, 0.75], [-1, 0.25, 0.75], [1, 0.25, -0.75], [-1, 0.25, -0.75], [0, -1, 0.1], [0.25, 0.1, -1.0])]
    for k, d in enumerate(ways):
        p, q = W.tangent_pair(d)
        for m in range(4):
            f = math.tau * m / 4
            pts = [c + d * t + (p * math.cos(f + t / 90) + q * math.sin(f + t / 90)) * 34 for t in np.linspace(96, 660, 60)]
            w.part = "light"
            w.rod([x for x in pts if fits(x)], 17, 12, 44, BEAM)
        for t in (150, 260, 370, 480, 590):                                  # each pushing inward
            x = c + d * t
            if fits(x, 480, 1110):
                for i in range(9):
                    f = math.tau * i / 9
                    o = p * math.cos(f) + q * math.sin(f)
                    w.part = "push"
                    w.plate(x + o * 70, W.unit(d + o * 0.7), np.cross(d, o), (40, 12, 36), BEAM if i % 3 else W.BLUE)


def thrown(w):
    """The same ball of atoms at each moment, on its way up on the one side and down on the other. It gets a little bigger."""
    n = 11
    for s in (-1, 1):
        for i in range(n):
            t = i / (n - 1)                                                  # 0 at the bottom, 1 at the very top
            y = -640 + 1530 * (1 - (1 - t) ** 2)
            size = 34 + 30 * (t if s < 0 else 2 - t) / 2 + 10
            x = s * (500 * math.sin(math.pi * min(1, 0.16 + 0.74 * (y + 640) / 1530)) ** 0.7)
            c = np.array([x, y, -150.0 - 60 * math.sin(math.pi * t)])
            if s > 0 and i == n - 1:
                continue
            if not fits(c, 440 + size, 1080):
                continue
            for j, o in enumerate(W.fibonacci(20)):
                w.part = "atoms"
                w.plate(c + o * size, o, W.tangent_pair(o)[0], (size * 0.52, 15, size * 0.52), W.BLUE if j % 7 == 0 else ATOM)
            for j in range(4):                                               # the way it is going
                f = math.tau * j / 4 + 0.6
                o = np.array([math.cos(f), 0, math.sin(f)])
                q = c + o * (size + 24) + UP * s * 34
                if fits(q):
                    w.part = "going"
                    w.plate(q, o, UP, (11, 10, 46 * (1.1 - 0.8 * t)), ATOM)
    for k in range(60):                                                      # the loose ones that wandered off
        o = W.fibonacci(60)[k]
        c = np.array([0, 850, -100.0]) + o * (130 + 60 * math.sin(k * 2.4))
        if fits(c):
            w.part = "wandered off"
            w.plate(c, o, W.tangent_pair(o)[0], (15, 15, 15), ATOM)


def question(w):
    """The box where it is asked, going up and again coming down, and the waves standing in it."""
    for s in (-1, 1):
        c = np.array([s * 575.0, -110.0, -300.0])
        for k in range(12):
            f = math.tau * k / 12
            o = np.array([math.cos(f), 0, math.sin(f)])
            for j in (-1, 0, 1):
                x = c + o * 128 + UP * 62 * j
                if fits(x):
                    w.part = "box"
                    w.plate(x, o, UP, (54, 17, 52), W.BLUE if j == 0 and k % 2 else BEAM)
        for m in range(3):
            pts = []
            for t in np.linspace(0, math.tau, 90, endpoint=False):
                pts.append(c + np.array([math.cos(t), 0, math.sin(t)]) * 172 + UP * (62 * (m - 1) + 22 * math.sin(8 * t)))
            w.part = "asking"
            w.rod([x for x in pts if fits(x)], 14, 11, 32, BEAM)


def tick(w):
    """And the answer, a curve with one tall tooth in the very middle, which is where a second is."""
    for i in range(-46, 47):
        x = i / 46
        h = 0.5 + 0.5 * math.cos(26 * x) * math.exp(-(x / 0.42) ** 2)
        f = 1.05 * x + math.pi / 2
        for m in range(1 + int(8 * h)):
            c = np.array([math.cos(f) * 1010, -300 + 38 * m, math.sin(f) * 1010])
            if fits(c, far=1140):
                w.part = "answer"
                w.plate(c, -W.unit(c * [1, 0, 1]), UP, (17, 11, 30), ATOM if i else W.BLUE)


def build(w):
    thrown(w)
    question(w)
    cold(w)
    tick(w)
    tower(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "atoms", "box", "asking", "light", "push", "going", "answer", "hoop", "pipe", "wandered off")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 160, -1130], [0, 0, 0], 114),
    "bottom": eye([-520, -330, -900], [0, -560, -60], 104),
    "top": eye([330, 960, -560], [0, 200, 0], 108),
    "side": eye([1010, 60, -500], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Chinashop", "membrane": "Cupfinal", "cytoplasm": ("Cordial", "streams"), "sky": "Jugglers"}
FLORA = [
    {"species": "Horsetail", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Triceratops", "Mass", 2), ("Kingfisher", "Time", 3), ("Pterosaur", "Space", 2), ("Trilobite", "Charge", 4))]
HIVES = []
