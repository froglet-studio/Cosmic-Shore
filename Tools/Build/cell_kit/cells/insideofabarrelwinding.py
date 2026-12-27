"""It was the middle of the night, and he was inside of a barrel, winding.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "insideofabarrelwinding"
SEED = 2877
NAME = "Which Way Up Is It Supposed to Be"
DESCRIPTION = "Somebody had an idea. There was a very big ship in the harbour, and nobody could get near it. So they made a sort of a barrel, like two tortoise shells stuck together, out of oak, with tar on. And you got in at the top and they shut the lid. You had a handle for going along, and you had another handle for going up and down. You had a pedal to let the water in, and you had to pump it out again. You had got another thing for steering that you did with your elbow. There was no light. You could not have a candle, because it would eat your air, so they put some funny mushrooms on the dials, that glow. And you had air for half an hour. He went out at midnight and he wound, and he wound. And he got there. He was right underneath it. He had a big screw to screw into the bottom of it, with a bomb on, and it would not go in. He tried over there, and it would not go in. He had been winding for hours. He came up, and it was morning, and they could all see him. So he let go of the bomb, and it went off by itself, very loudly, in the middle of the river. And he went home."
SUBJECT = "Turtle submarine 1776, David Bushnell, Sergeant Ezra Lee, hand cranked screw propeller, HMS Eagle in New York harbour, foxfire glowing fungus on the instruments, ballast tank"
ORIGIN = {
    "maker": "somebody with an idea, and some oak, and some tar",
    "today": "he is right underneath it, and the screw will not go in",
    "needs": "to have got home before it is light",
}
OAK, IRON, SHIP = W.TEAMS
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

S = np.array([0.80, 1.06, 0.92])                 # it is a barrel, only fatter at the top


def skin(a, b):
    """A place on the outside of it: a is round, b is how far up, from -1 to 1."""
    r = 660 * math.sqrt(max(0.0, 1 - b * b)) ** 0.86 * (1 + 0.10 * b)
    return np.array([r * math.sin(a) * S[0], 700 * b * 1.0 - 60, -r * math.cos(a) * S[2]])


def normal(a, b):
    e = 0.004
    n = np.cross(skin(a + e, b) - skin(a - e, b), skin(a, min(0.999, b + e)) - skin(a, max(-0.999, b - e)))
    n = W.unit(n)
    return n if n @ (skin(a, b) + UP * 60) > 0 else -n


def screw(w, c, axis, r, long, turns, dom, part, thin=13):
    """A thing like a corkscrew, for going along with. He has to wind it."""
    a, b = W.tangent_pair(axis)
    n = int(turns * 15)
    for blade in (0, math.pi):
        for i in range(n):
            t = (i + 0.5) / n
            g = math.tau * turns * t + blade
            o = a * math.cos(g) + b * math.sin(g)
            for m in range(2):
                p = c + axis * long * (t - 0.5) + o * r * (0.40 + 0.42 * m)
                if fits(p, 425, 1174):
                    w.part = part
                    w.plate(p, axis + np.cross(axis, o) * 0.6, o, (math.tau * r * (0.4 + 0.42 * m) / 15 * 0.80, thin, r * 0.36), dom if m or i % 2 else W.BLUE)
    for i in range(max(2, int(long / 34)) + 3):
        for j in range(6):
            g = math.tau * j / 6
            o = a * math.cos(g) + b * math.sin(g)
            p = c + axis * (34 * i - long * 0.5 - 50) + o * 15
            if fits(p, 425, 1174):
                w.part = part
                w.plate(p, o, axis, (15, 9, 31), W.BLUE)


def build(w):
    for i in range(44):                                                      # staves
        a = math.tau * i / 44
        for m in range(23):
            b = -0.96 + 1.92 * (m + 0.5) / 23
            front = min(a, math.tau - a)
            if front < 0.86 * math.sqrt(max(0, 1 - ((b - 0.02) / 0.72) ** 2)) if abs(b - 0.02) < 0.72 else False:
                continue                                                     # they have left the side off, so that you can see
            p, q = skin(a, b), skin(a, min(0.99, b + 0.05))
            wide = np.linalg.norm(skin(a + math.tau / 44, b) - p)
            if wide < 13 or (wide < 42 and i % 2) or not fits(p, 425, 1174):
                continue
            hoop = m in (3, 11, 19)
            w.part = "hoop" if hoop else "stave"
            w.plate(p + normal(a, b) * (10 if hoop else 0), normal(a, b), q - p, (wide * (0.92 if wide >= 42 else 1.8), 40 if hoop else 13, 58), IRON if hoop else (OAK if i % 5 == 0 else W.BLUE))
    for i in range(46):                                                      # the edge of the hole
        g = math.tau * i / 46
        b = 0.02 + 0.72 * math.sin(g)
        a = 0.86 * math.cos(g)
        p = skin(a, b)
        g2 = g + 0.05
        q = skin(0.86 * math.cos(g2), 0.02 + 0.72 * math.sin(g2))
        w.part = "rim"
        if fits(p, 425, 1174):
            w.plate(p + normal(a, b) * 14, normal(a, b), q - p, (30, 18, 60), OAK)
    c = np.array([0.0, -360.0, -860.0])                                      # one for along
    for i in range(4):
        g = math.tau * (i + 0.35) / 4
        o = X * math.cos(g) + UP * math.sin(g)
        t = np.cross(Z, o)
        for m in range(5):
            n = W.unit(Z + t * (1.1 - 0.16 * m))
            for e in (-1, 1):
                along = W.unit(np.cross(n, o))
                w.part = "screw"
                w.plate(c + o * (44 + 33 * m) + along * e * (13 + 4 * m), n, o, (24 + 7 * m, 12, 30), IRON if m % 2 or e > 0 else W.BLUE)
    for m in range(7):
        for i in range(8):
            g = math.tau * i / 8
            o = X * math.cos(g) + UP * math.sin(g)
            p = c + Z * (34 * m - 40) + o * 23
            if fits(p, 425, 1174):
                w.part = "screw"
                w.plate(p, o, Z, (16, 10, 31), W.BLUE)
    screw(w, np.array([250.0, 640.0, -130.0]), UP, 92, 150, 1.25, IRON, "screw", 13)       # and one for up and down
    for m in range(9):                                                       # and one to screw into the bottom of the ship. It will not go in
        for i in range(6):
            g = math.tau * i / 6
            p = np.array([-140 + 17 * math.cos(g), 660.0 + 33 * m, -90 + 17 * math.sin(g)])
            if fits(p, 425, 1174):
                w.part = "bolt"
                w.plate(p, [math.cos(g), 0, math.sin(g)], UP, (17, 10, 30), IRON if m % 2 else W.BLUE)
    for m in range(4):                                                       # the lid
        r = 118 - 30 * m
        k = max(5, round(math.tau * r / 44))
        for i in range(k):
            g = math.tau * i / k
            p = np.array([60 + r * math.cos(g), 668 + 24 * m, 80 + r * math.sin(g)])
            w.part = "lid"
            w.plate(p, UP + 0.5 * np.array([math.cos(g), 0, math.sin(g)]), [-math.sin(g), 0, math.cos(g)], (30, 15, math.tau * r / k * 0.9), IRON if m == 0 else OAK if i % 2 else W.BLUE)
    for y in range(5):                                                       # the thing for steering
        for z in range(3):
            p = np.array([0.0, -60 + 52 * y - 104, 800 + 48.0 * z])
            if fits(p, 425, 1174):
                w.part = "rudder"
                w.plate(p, X, UP, (45, 19, 49), OAK if z % 2 == 0 else W.BLUE)
    c = np.array([0.0, 330.0, 760.0])                                        # and the bomb, with a clock in it
    for q in W.fibonacci(90):
        p = c + q * np.array([170.0, 112, 112])
        w.part = "bomb"
        if fits(p, 425, 1174):
            w.plate(p, q / np.array([1.5, 1, 1]), W.tangent_pair(q)[0], (43, 10, 43), SHIP if abs(q[0]) > 0.62 or abs(q[0]) < 0.16 else W.BLUE)
    for x in range(-17, 18):                                                 # the ship. It is a very big one
        for z in range(-9, 10):
            px, pz = 62.0 * x, 62.0 * z
            y = 985 - 0.00052 * px * px * 0.55 + 0.00034 * pz * pz
            p = np.array([px, y, pz])
            if np.linalg.norm(p) > 1140:
                p = p * (1140 / np.linalg.norm(p))
            if abs(pz) < 540 and abs(px) < 830:
                w.part = "ship"
                w.plate(p, -UP + 0.0006 * px * X, X, (54, 12, 59), SHIP if z % 5 == 0 else W.BLUE)
        p = np.array([62.0 * x, 940 - 0.00030 * (62 * x) ** 2, 0.0])
        if fits(p, 425, 1150) and abs(x) < 13:
            w.part = "keel"
            w.plate(p, Z, X, (54, 15, 58), SHIP)
    for e, y, z in ((-1, -330.0, -560.0), (1, -330.0, -560.0)):              # handles, inside
        for m in range(5):
            w.part = "crank"
            w.plate(np.array([e * (30 + 26 * m), y, z - 0]), Z, X, (17, 17, 24), IRON)
        for m in range(4):
            w.plate(np.array([e * 150.0, y + 26 * e * (m + 0.5), z]), Z, UP, (17, 17, 24), IRON)
        for m in range(4):
            w.plate(np.array([e * (162.0 + 24 * m), y + 104 * e, z]), Z, X, (28, 28, 22), OAK)
    for i in range(20):                                                      # funny mushrooms, that glow
        a = -0.75 + 1.5 * i / 19
        p = np.array([430 * math.sin(a), -520 + 30 * abs(math.sin(3 * a)), -430 * math.cos(a) + 40])
        if fits(p, 430, 1165):
            w.part = "mushroom"
            h = 30 + 22 * ((i * 0.7549) % 1)
            w.plate(p + UP * h * 0.5, Z, UP, (12, 12, h), W.BLUE)
            for j in range(6):
                g = math.tau * j / 6
                o = np.array([math.cos(g), 0, math.sin(g)])
                w.plate(p + UP * (h + 10) + o * 17, UP + o * 0.7, o, (19, 10, 26), OAK if i % 2 else SHIP)
    for e in (-1, 1):                                                        # and they could all see him
        for i in range(3):
            pass
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bolt", "screw", "crank", "mushroom", "rim", "lid", "hoop", "bomb", "rudder", "stave", "keel", "ship")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-150, 40, -1172], [0, 60, 0], 122),
    "in": eye([240, -140, -1080], [0, -300, -300], 92),
    "side": eye([-1120, 200, -160], [0, 100, 0], 112),
    "under": eye([420, 620, -900], [0, 640, 0], 100),
}
PARTS = {"nucleus": "Suds", "membrane": "Rigging", "cytoplasm": ("Plankton", "even"), "sky": "Barrel"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
