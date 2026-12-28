"""It has come up through the whole world, and it did not touch the sides.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itdidnottouchthesides"
SEED = 2906
NAME = "It Went Through You as Well"
DESCRIPTION = "There are some very little things that go through everything. There are a great many of them, there are more going through your thumb now than you could ever count, and you will not feel it, and nor will the floor. They go through the world as though it was not there. And if you want to catch one, then you have got to have something very big, and very clear, and very dark, and you have got to wait. So they went to the bottom of the world, where there is a lot of ice. And they made holes in it with hot water, eighty-six of them, a mile and a half deep. And they let down strings, and there are glass balls on the strings, and every one is an eye. There are five thousand of them, and then the ice went hard again. So nobody can ever go and get them out. And they look. And now and then, one of those little things does bump into something. And there is a blue flash. This eye sees it, and then that one does, and then that one. So you can draw a line, and see where it was coming from. And it was coming from underneath. It had come in at the North Pole. One of them had set off four thousand million years ago, and it was in a hurry, and it hit a bit of ice."
SUBJECT = "IceCube Neutrino Observatory, South Pole, digital optical modules on strings, Cherenkov light, blazar TXS 0506+056"
ORIGIN = {
    "maker": "a great deal of ice, and eighty-six holes in it",
    "today": "this one saw it, and then that one did, and then that one",
    "needs": "one little thing, out of all of them, to bump into something",
}
FLASH, EARLY, LATE = W.TEAMS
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

A = np.array([-820.0, -640.0, -330.0])            # it came in down here
D = W.unit(np.array([0.78, 0.62, 0.05]))        # and it went that way
TOP = 560.0


def build(w):
    for a in range(-5, 6):                                                   # strings, with glass balls on
        for b in range(-5, 6):
            x, z = 206.0 * (a + 0.5 * b), 178.4 * b
            r = math.hypot(x, z)
            if r > 960 or (z < -420 and abs(x) < 240):
                continue
            low = -math.sqrt(max(0.0, 1115.0 ** 2 - r * r))
            y = min(TOP - 40, math.sqrt(max(0.0, 1115.0 ** 2 - r * r)) - 30)
            m = 0
            while y > low:
                p = np.array([x, y, z])
                if fits(p, 470, 1160):
                    if m % 3 == 1:                                           # and every one is an eye
                        s = (p - A) @ D
                        off = np.linalg.norm(p - A - D * s)
                        lit = off < 400 and s > -40
                        size = 12 + (52 * (1 - off / 400) ** 0.8 if lit else 0)
                        dom = W.BLUE if not lit else EARLY if s < 560 else FLASH if s < 1040 else LATE
                        w.part = "seen" if lit else "eye"
                        for q in W.fibonacci(22 if size > 34 else 14) if lit else [X, -X, Z, -Z, UP, -UP]:
                            w.plate(p + q * size, q, W.tangent_pair(q)[0], (size * (0.72 if size > 34 else 0.88), 8 if lit else 6, size * (0.72 if size > 34 else 0.88)) if lit else (12, 5, 12), dom)
                    else:
                        w.part = "string"
                        w.plate(p, Z, UP, (5, 5, 42), W.BLUE)
                y -= 50
                m += 1
    last = None
    for i in range(46):                                                      # it had come up through the whole world, and it did not touch the sides
        p = A + D * (-160 + 47.0 * i)
        if fits(p, 440, 1168):
            w.part = "track"
            w.plate(p, W.tangent_pair(D)[0], D, (22, 22, 36), FLASH if i % 2 else W.BLUE)
    e1, e2 = W.tangent_pair(D)
    for k in range(4):                                                       # and there is a blue flash
        tip = A + D * (560 + 330.0 * k)
        for m in range(1, 5):
            n = 8 + 5 * m
            for i in range(n):
                g = math.tau * i / n
                o = e1 * math.cos(g) + e2 * math.sin(g)
                p = tip - D * 41 * m + o * 47 * m
                if fits(p, 450, 1165):
                    w.part = "flash"
                    w.plate(p, o + D * 0.87, np.cross(D, o), (16, 9, 21), FLASH)
    for x in range(-13, 14):                                                 # the top of the ice, and nobody about
        for z in range(-13, 14):
            px, pz = 74.0 * (x + 0.5 * (z % 2)), 64.0 * z
            r = math.hypot(px, pz)
            a = round(pz / 178.4)
            hole = math.hypot(px - 206.0 * (round(px / 206.0 - 0.5 * a) + 0.5 * a), pz - 178.4 * a) < 40
            p = np.array([px, TOP + 24 + 10 * math.sin(px / 90 + pz / 140), pz])
            if r < 960 and not hole and fits(p, 540, 1160) and not (pz < -300 and (x * 3 + z) % 4 == 0):
                w.part = "snow"
                w.plate(p, UP + 0.08 * np.array([math.sin(x), 0, math.cos(z)]), X, (60, 14, 69), LATE if (x * 5 + z * 7) % 17 == 0 else W.BLUE)
    c = np.array([60.0, TOP + 100, 60.0])                                    # there is a hut, on legs, with a tower each side of it
    for y in range(4):
        for i in range(-3, 4):
            for e in (-1, 1):
                w.part = "hut"
                w.plate(c + np.array([48.0 * i, 62 + 40 * y, e * 118]), Z, X, (37, 15, 45), EARLY if y == 3 or (y == 1 and i % 2) else W.BLUE)
                if abs(i) < 3:
                    w.plate(c + np.array([e * 172.0, 62 + 40 * y, 46.0 * i]), X, Z, (37, 15, 43), EARLY if y == 3 else W.BLUE)
    for i in range(-3, 4):
        for j in range(-2, 3):
            w.part = "hut"
            w.plate(c + np.array([48.0 * i, 212.0, 47.0 * j]), UP, X, (44, 14, 45), W.BLUE)
    for e in (-1, 1):
        for y in range(7):
            for i in range(9):
                g = math.tau * i / 9
                o = np.array([math.cos(g), 0, math.sin(g)])
                p = c + X * e * 232 + UP * (10 + 37 * y) + o * 43
                if fits(p, 600, 1168):
                    w.part = "hut"
                    w.plate(p, o, UP, (27, 13, 34), EARLY if y == 6 else W.BLUE)
    man(w, np.array([-190.0, TOP + 36, -330.0]), UP, np.array([0.5, 0, -0.8]), LATE, 1.15, ((0.3, 1.2), (0.6, 0.4)), hat=EARLY, part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "track", "seen", "flash", "man", "hut", "eye", "string", "snow")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1175], [0, 0, 0], 122),
    "track": eye([-760, -520, -640], [120, 0, 0], 108),
    "top": eye([-420, 900, -640], [40, 620, 40], 92),
    "below": eye([120, -1060, -380], [0, 100, 0], 112),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Constellation", "cytoplasm": ("Needles", "even"), "sky": "Abyss"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
