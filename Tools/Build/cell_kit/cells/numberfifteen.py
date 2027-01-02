"""It is the one at the back, that looks small.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "numberfifteen"
SEED = 2927
NAME = "It Is the One at the Back"
DESCRIPTION = "They wanted to know how big India was. So they measured it, with a chain, and with a brass thing so heavy that it took twelve people to carry it, and they went up on towers and temples and looked at each other through it. It took them seventy years, and tigers got some of them. And at the very top they could see the snow. They were not allowed in there. So they stood in the fields and they looked at the mountains from a hundred miles off, and wrote down how high each one stuck up. They gave them numbers, because they did not know what anybody called them. Then it all went to a room, in the town, and there was a man in it who was very good at sums. He had never seen a mountain. He had to do the bit where the light goes bendy, and the bit where the world is round. It took him years. And there was one, number fifteen. It is at the back, it does not look like anything, the ones in front look much bigger. And he got up, and he went along to the boss and he knocked. And he said, sir, I have found the highest one in the world. It was twenty nine thousand feet exactly. So they put two more on, because they thought nobody would believe it. And they called it after the boss before. He had told them not to."
SUBJECT = "Great Trigonometrical Survey of India, Radhanath Sikdar computes Mount Everest Peak XV 1852, theodolite, triangulation, Himalaya, George Everest, Andrew Waugh"
ORIGIN = {
    "maker": "a chain, twelve men with a brass thing, and one who was good at sums",
    "today": "the sun is coming up behind the front ones, and number fifteen has got it already",
    "needs": "somebody to go along and knock on the door",
}
NEAR, FIELD, FAR = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def ridge(w, z, dom, part, peaks, snow, step=54.0):
    """A row of mountains, one behind another. peaks are (x, how high, how wide); snow is how far down it comes."""
    high = lambda x: max(h - abs(x - a) * h2 for a, h, h2 in peaks) + 26 * math.sin(x * 0.041) + 15 * math.sin(x * 0.097 + 1)
    for i in range(-24, 25):
        x = i * step
        top = high(x)
        lean = W.unit(np.array([0.55 * math.sin(i * 1.9), 0.42, -1.0]))
        for j in range(26):
            y = top - step * (j + 0.45)
            p = np.array([x, y, z - 0.34 * (top - y) * (1 if z > 0 else 0.25)])
            if fits(p, 455, 1140):
                w.part = part
                cap = j < snow + (1 if i % 3 == 0 else 0)
                w.plate(p, lean if (i + j) % 2 else W.unit(lean * np.array([-1.0, 1, 1])), UP, (step * 0.93, 15, step * 0.93), W.BLUE if cap and True else dom)


def tower(w, at, dom):
    """You stand on the top of it, and you look for the next one."""
    for m in range(5):
        for e in range(4):
            g = math.tau * e / 4 + 0.785
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "tower"
            w.plate(at + UP * (24 + 46 * m) + o * (40 - 5 * m), o, UP, (48 - 6 * m, 12, 41), dom)
    w.plate(at + UP * 262, UP, X, (74, 13, 74), dom)


def build(w):
    ridge(w, 640.0, FAR, "fifteen", ((600.0, 760.0, 1.25), (-250.0, 560.0, 1.9)), 1, 46.0)
    ridge(w, 470.0, FIELD, "second", ((-640.0, 600.0, 1.7), (-380.0, 330.0, 1.5), (420.0, 260.0, 1.5), (760.0, 330.0, 1.5)), 1, 46.0)
    ridge(w, -500.0, NEAR, "front", ((-640.0, 250.0, 1.6), (-330.0, 60.0, 1.5), (-40.0, -90.0, 1.4), (290.0, 130.0, 1.6), (640.0, 40.0, 1.5)), 1, 46.0)
    for i in range(-15, 16):                                                 # fields, right up to where they were not let in
        for j in range(-15, -1):
            p = np.array([62.0 * i, -690.0 + 22 * math.sin(i * 0.7) * math.cos(j * 0.6), 62.0 * j - 20])
            if fits(p, 470, 1150):
                w.part = "field"
                w.plate(p, UP, Z, (57, 13, 57), FIELD if (i // 3 + j // 2) % 3 else W.BLUE)
    at = [np.array([-560.0, -676, -600]), np.array([20.0, -676, -800]), np.array([560.0, -676, -560])]
    for p in at:
        tower(w, p, FAR)
    for a, b in ((0, 1), (1, 2), (0, 2)):                                    # a triangle, and you do not have to walk
        p, q = at[a] + UP * 300, at[b] + UP * 300
        n = int(np.linalg.norm(q - p) / 46)
        for i in range(1, n):
            w.part = "line"
            w.plate(p + (q - p) * i / n, UP, q - p, (11, 11, 32), FAR)
    top = np.array([610.0, 700.0, 640.0])
    for q in at:                                                             # and three long looks, all at the same one
        p = q + UP * 300
        d = top - p
        n = int(np.linalg.norm(d) / 60)
        for i in range(1, n):
            c = p + d * i / n
            if fits(c, 470, 1150):
                w.part = "look"
                w.plate(c, np.cross(d, X), d, (10, 10, 36), FAR)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "line", "look", "tower", "front", "second", "fifteen", "field")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -40, -1175], [0, 60, 0], 104),
    "towers": eye([-700, -380, -880], [260, -300, -100], 96),
    "fifteen": eye([-60, 620, -960], [520, 480, 640], 84),
    "between": eye([-1040, 330, 380], [700, 220, 740], 92),
}
PARTS = {"nucleus": "Shoptill", "membrane": "Cranes", "cytoplasm": ("Envelope", "even"), "sky": "Hearth"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Acacia", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Swift", "Space", 3), ("Stag", "Time", 3), ("Butterfly", "Space", 3), ("Crab", "Mass", 2))]
HIVES = []
