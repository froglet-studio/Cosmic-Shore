"""He folded it up very small so that it would fit.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "whenitunfolds"
SEED = 2935
NAME = "You Pull Here and Here"
DESCRIPTION = "It has got to go up in a rocket, and it is as big as a tennis court, and the rocket is only as big as a cupboard. So you have got to fold it. But nobody is going to be there. There is nobody to do the corners. So it has got to be a sort of folding that comes undone all at once, when you pull it, in one go, and never gets stuck. And there was a man who was a star scientist, and he liked folding paper. And he folded one in a lot of little slanty squares, all leaning, one row this way and one row that way. And you take hold of two corners. You pull, and it all opens. And you push, and it all shuts. There is not one bit that you have to do first. It is not possible to do it wrong. He said that it was not his, it was how a leaf does it, when it comes out of the bud. And it is how a wing does it, on a beetle. And when they sent it up it was folded as small as a pillow, and it went round the world, and they told it. And it opened, like that. It was there in the sun. They do it with maps now as well. You can have a whole town, and shut it with one hand in the rain. I have got one. I have opened it four hundred times and it has not got a hole in."
SUBJECT = "Miura fold, Koryo Miura origami, solar array Space Flyer Unit 1995, deployable structure, rigid folding map, hornbeam leaf"
ORIGIN = {
    "maker": "a man who did stars all day, and folded paper on the train",
    "today": "somebody has got hold of two corners",
    "needs": "you to pull, and all of it comes at once",
}
VALLEY, HILL, WINGS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


def miura(w, at, ex, ey, ez, cols, rows, a, b, open_, dom, part, grid=2):
    """The fold itself. a and b are the sides of one square, and open_ goes from 0, shut, to 1, flat."""
    th = (1 - open_) * 1.36                                                  # how steeply each one stands
    sl = 0.98                                                                # the slant of the slanty squares
    h = a * math.sin(th) * math.sin(sl)
    den = math.sqrt(1 + (math.cos(th) * math.tan(sl)) ** 2)
    s = b * math.cos(th) * math.tan(sl) / den
    v = b / den
    l = a * math.sqrt(max(1e-6, 1 - (math.sin(th) * math.sin(sl)) ** 2))
    pt = lambda i, j: ex * (s * i) + ey * (l * j + v * (i % 2)) + ez * (h * (j % 2) - h / 2)
    mid = (pt(0, 0) + pt(cols, rows)) / 2
    for i in range(cols):
        for j in range(rows):
            p, q, r, t = (at(pt(*c) - mid) for c in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))
            n = np.cross(q - p, t - p)
            if np.linalg.norm(n) < 1:
                continue
            n = W.unit(n)
            for x in range(grid):
                for y in range(grid):
                    f, g = (x + 0.5) / grid, (y + 0.5) / grid
                    c = p * (1 - f) * (1 - g) + q * f * (1 - g) + r * f * g + t * (1 - f) * g
                    if not fits(c, 455, 1160):
                        continue
                    al = W.unit((q - p))
                    wide = np.linalg.norm((t - p) - al * ((t - p) @ al)) / grid
                    w.part = part
                    w.plate(c, n, al, (wide * 0.88, 11, np.linalg.norm(q - p) / grid * 0.86), dom[(i + j) % 2] if (i * 5 + j * 3) % 17 else W.BLUE)


def build(w):
    def roof(p):                                                             # the big one, and it stands up behind everything, and it goes right over
        g, h = 1.42 + p[1] / 1000.0, p[0] / 1000.0
        r = 1000 + p[2]
        return np.array([r * math.sin(h), r * math.cos(h) * math.cos(g), r * math.cos(h) * math.sin(g)])
    miura(w, roof, X, UP, Z, 20, 17, 196.0, 204.0, 0.6, (WINGS, HILL), "roof", 3)
    row = ((-760.0, -330.0, 0.05), (-560.0, -400.0, 0.22), (-250.0, -480.0, 0.42), (190.0, -500.0, 0.62), (660.0, -400.0, 0.84))
    for k, (x, y, op) in enumerate(row):                                     # shut, and not so shut, and open
        c = np.array([x, y, -640.0 + 0.00055 * x * x])
        f = W.unit(np.array([-x * 0.35, 260.0, -900.0]))
        ex = W.unit(np.cross(UP, f)) * -1
        ey = np.cross(f, ex) * (1 if np.cross(f, ex)[1] > 0 else -1)
        miura(w, lambda p, c=c: c + p, ex, ey, f, 8, 8, 60.0, 64.0, op, (VALLEY, VALLEY if k % 2 else HILL), "paper", 1)
    for k in range(4):                                                       # it is how a leaf does it: these are just out of the bud
        g = -2.2 + 1.45 * k
        o = np.array([math.sin(g), 0, math.cos(g)])
        c = o * 640 - UP * 560
        t = np.cross(o, UP)
        out = W.unit(o * 0.55 + UP)
        for i in range(12):
            wide = 168 * math.sin(math.pi * (0.10 + 0.86 * i / 11)) ** 0.8
            for e in (-1, 1):
                n = max(1, int(wide / 44))
                for m in range(n):
                    p = c + out * 44 * i + t * e * (22 + 44 * m) + np.cross(t, out) * 24 * ((i + m) % 2)
                    if fits(p, 455, 1150):
                        w.part = "leaf"
                        w.plate(p, np.cross(t, out) + 0.5 * out * (1 if (i + m) % 2 else -1), t, (42, 12, 40), VALLEY)
            p = c + out * 44 * i
            if fits(p, 455, 1150):
                w.part = "stalk"
                w.plate(p + np.cross(t, out) * -14, np.cross(t, out), out, (15, 14, 41), WINGS)
    c = np.array([0.0, -690.0, 0.0])                                         # and the thing that it is for, with its wings out
    for i in range(-15, 16):
        for z in range(-3, 4):
            x = 60.0 * i
            p = c + np.array([x, 34 * (abs(i) % 2) - 17, 58.0 * z - 40])
            if abs(i) > 2 and fits(p, 470, 1150):
                w.part = "panel"
                w.plate(p, UP + X * 0.55 * (1 if abs(i) % 2 else -1), Z, (62, 13, 53), VALLEY if z else HILL)
    for q in W.fibonacci(64):
        p = c + q * np.array([112.0, 104, 200]) + Z * -40
        if fits(p, 470, 1150):
            w.part = "craft"
            w.plate(p, q / np.array([112.0, 104, 200]), W.tangent_pair(q)[0], (44, 14, 44), HILL if abs(q[2]) < 0.75 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "craft", "panel", "paper", "stalk", "leaf", "roof")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, -60, -1170], [0, 130, 0], 118),
    "opening": eye([-980, -240, -600], [120, -470, -620], 88),
    "roof": eye([260, -120, -900], [-60, 900, 160], 104),
    "wings": eye([760, -900, -340], [-160, -560, 100], 104),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Kites", "cytoplasm": ("Envelope", "even"), "sky": "Smoke"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Acacia", "element": "Space", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ladybird", "Mass", 3), ("Beetle", "Time", 3), ("Crane", "Space", 3), ("Butterfly", "Time", 3))]
HIVES = []
