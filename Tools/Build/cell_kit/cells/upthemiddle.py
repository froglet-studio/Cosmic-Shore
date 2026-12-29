"""A pan of something hot that has sorted itself out: all round the core the liquid rises in a column, spreads at the top, goes down at the edges and comes back along the bottom, and every column has pushed its neighbours until they are all six sided; on one side the pan is still only simmering, and on the near side one has been cut away to look in.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "upthemiddle"
SEED = 2617
NAME = "Up the Middle and Down the Sides"
DESCRIPTION = "Nobody told it to do this. Put a thin layer of oil in a pan and warm it, slowly, from underneath. The hot part wants to come up. The cold part wants to go down. They cannot both go through the same place at once, and for a bit there is a great deal of pushing. Then they work it out. Up the middle and down the sides. And because everybody has worked it out at once, they are all the same size, and all leaning on each other, so they come out with six corners, like bees. The sun does it. Porridge does it. Go up with the hot, over the top, and down with the cold, and you will be back where you started with your hair warm."
ORIGIN = {
    "maker": "a warm plate, a cold ceiling, and nobody in charge",
    "today": "just after it stopped being a muddle",
    "needs": "the heat turned up very slowly",
}
DOWN, LOW, HOT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
IN, OUT = 474.0, 930.0
DOOR = W.unit([0.10, 0.22, -1.0])


def football():
    """The twelve fives and twenty sixes of a football: each as its middle and its corners."""
    g = (1 + math.sqrt(5)) / 2
    v = [W.unit(p) for a in (-1, 1) for b in (-g, g) for p in ((0, a, b), (a, b, 0), (b, 0, a))]
    near = min(np.linalg.norm(v[0] - q) for q in v[1:]) * 1.05
    faces = [(i, j, k) for i in range(12) for j in range(i) for k in range(j) if max(np.linalg.norm(v[i] - v[j]), np.linalg.norm(v[i] - v[k]), np.linalg.norm(v[j] - v[k])) < near]
    out = []
    for i in range(12):
        out.append((v[i], [W.unit(2 * v[i] + v[j]) for j in range(12) if j != i and np.linalg.norm(v[i] - v[j]) < near]))
    for f in faces:
        out.append((W.unit(sum(v[i] for i in f)), [W.unit(2 * v[i] + v[j]) for i in f for j in f if i != j]))
    c, s = math.cos(0.5), math.sin(0.5)
    turn = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]) @ np.array([[1, 0, 0], [0, math.cos(0.33), -math.sin(0.33)], [0, math.sin(0.33), math.cos(0.33)]])
    done = []
    for m, cs in out:
        m, cs = turn @ m, [turn @ q for q in cs]
        a, b = W.tangent_pair(m)
        cs.sort(key=lambda q: math.atan2(q @ b, q @ a))
        done.append((m, cs))
    return done


def flow(m, e, t, tall):
    """One line of the flow, as a loop: up beside the middle m, over, down beside the edge e, and back. t goes 0 to 1."""
    f = math.tau * t
    x = 0.5 - 0.5 * math.cos(f)                                              # 0 at the middle, 1 at the edge
    x = 0.17 + 0.70 * (0.35 * x + 0.65 * (x * x * (3 - 2 * x)))
    y = 0.5 + 0.5 * math.copysign(abs(math.sin(f)) ** 0.62, math.sin(f))
    return W.unit(m * (1 - x) + e * x) * (IN + 24 + (tall - IN - 24) * y)


def build(w):
    for c, (m, cs) in enumerate(football()):
        if m @ DOOR > 0.80:
            continue
        cool = max(0.0, float(m @ W.unit([0.75, -0.55, 0.35])))              # the side that is only simmering
        tall = OUT - 270 * cool
        cut = 0.42 < m @ DOOR <= 0.80                                        # these are opened towards the door
        k = len(cs)
        for i in range(k):
            for half in (0,):
                e = cs[i] if half == 0 else W.unit(cs[i] + cs[(i + 1) % k])
                if cut and (e - m) @ DOOR > 0.12:
                    continue
                loop = [flow(m, e, t, tall - 34 * half) for t in np.linspace(0.02, 0.98, 41)]
                side = np.cross(m, W.unit(e - m))
                for a, b, name, dom in ((-6, 9, "rising", HOT), (8, 18, "top", W.BLUE), (17, 32, "falling", DOWN), (31, 36, "bottom", LOW)):
                    pts = [loop[j % 41] for j in range(a, b)]
                    pts = [p for p in pts if 452 < np.linalg.norm(p) < 1130]
                    w.part = name
                    w.rod(pts, {"rising": 50, "falling": 58}.get(name, 44), 12, 50, dom, normal=side if name in ("rising", "falling") else None)
        for i in range(k):                                                   # the seam on the top, where two of them go down together
            a, b = cs[i], cs[(i + 1) % k]
            w.part = "seam"
            w.rod([W.unit(a * (1 - t) + b * t) * (tall + 50) for t in np.linspace(0.03, 0.97, 6)], 26, 16, 64, LOW)
        for j in range(3):                                                  # and what it is made of: a little of it coming off the top as steam
            q = W.unit(m + 0.10 * W.fibonacci(10)[j])
            h = tall + 60 + 95 * ((j * 0.7549 + c * 0.31) % 1) * (1 - cool)
            if h < 1110 and cool < 0.5:
                w.part = "steam"
                w.plate(q * h, W.fibonacci(10)[j], m, (17, 11, 24), HOT if j % 3 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(420)):                                 # the pan, under it all
        if d @ DOOR > 0.70:
            continue
        w.part = "pan"
        w.plate(d * 452, d, W.tangent_pair(d)[0], (56, 9, 56), LOW if i % 3 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (470 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "rising", "falling", "top", "seam", "bottom", "pan", "steam")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(DOOR * 1150 + np.array([-90, 30, 0]), [0, 0, 0], 102),
    "between": eye(DOOR * 760 + np.array([-430, 60, 160]), np.array([-820, 120, 300]), 100),
    "side": eye([-1110, 260, -260], [0, 0, 0], 102),
    "simmering": eye([860, -560, -420], [120, -90, 60], 102),
}
PARTS = {"nucleus": "Cone", "membrane": "Bakehouse", "cytoplasm": ("Fryup", "funnel"), "sky": "Upwelling"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Koi", "Space", 4), ("Firefly", "Charge", 4), ("Hippo", "Mass", 2), ("Tern", "Time", 4))]
HIVES = []
