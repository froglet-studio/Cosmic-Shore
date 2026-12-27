"""It is somebody's telephone number, or it is a joke.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "threebigsquares"
SEED = 2846
NAME = "It Is Looking for the Three Big Squares"
DESCRIPTION = "It is a square, and it is full of little squares, and they are black or they are not. It looks as if somebody dropped it. But hold it up, and the telephone goes ping, and there is a menu. It looks for the three big ones first, in the corners, and then it knows which way up you have got it. There is a little one in the fourth corner, and that is so it can tell if you are holding it crooked. Then it goes up and down in stripes like somebody mowing a lawn, and it reads them off, yes, no, no, yes. And you can spill something on it. You can lose nearly a third. It was all said more than once, in a clever way, and it works out what must have been under the jam. The man who thought of it was playing a game at his lunch, with black stones and white stones on a board. They let everybody have it for nothing. This one says that the lift is out of order."
SUBJECT = "A QR code, two dimensional barcode, Masahiro Hara, Denso Wave, three finder patterns, alignment pattern, Reed-Solomon error correction, scanning modules, Go board"
ORIGIN = {
    "maker": "a man with a box of black stones and white stones, at his lunch",
    "today": "somebody has got some jam on it",
    "needs": "a telephone, and somebody to hold it nearly straight",
}
SQUARE, CODE, JAM = W.TEAMS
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

R = 720.0
STEP = 0.057
ROWS = ("#######...####.#..#######",
        "#.....#.##..##....#.....#",
        "#.###.#.#.#.....#.#.###.#",
        "#.###.#....#..#...#.###.#",
        "#.###.#...##..#...#.###.#",
        "#.....#..#.#.#.##.#.....#",
        "#######.#.#.#.#.#.#######",
        ".........###....#........",
        ".###.##..#...#........##.",
        "#.##.........###.###...#.",
        "#....####.#..#..#####..#.",
        ".....#..#..##..##.##.#.#.",
        "#.....##.###..###..#..###",
        "..#..#.##...####....#..##",
        ".#..#.#.#....##..####.#.#",
        "#.##...####.#..#......#..",
        "....#.##.#.##.########.#.",
        "........#..##.###...####.",
        "#######..##...###.#.#####",
        "#.....#.###...###...#..#.",
        "#.###.#...##.#.######.###",
        "#.###.#.##....##.#..#...#",
        "#.###.#.#.##.#.###....##.",
        "#.....#.###.##.#.#.####.#",
        "#######..#..#.#...##.##.#")                            # it is a real one: hold a telephone up to it


def on(a, b, r=R):
    o = np.array([math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b)])
    return o * r, o


def build(w):
    n = len(ROWS)
    half = (n - 1) / 2
    for y, row in enumerate(ROWS):
        for x, dot in enumerate(row):
            a, b = (x - half) * STEP, (half - y) * STEP
            p, o = on(a, b)
            up = W.unit(UP - o * (UP @ o))
            corner = (x < 7 or x > n - 8) and y < 7 or x < 7 and y > n - 8
            jam = math.hypot(x - 19.5, (y - 19.0) * 0.9) < 3.6 + 0.7 * math.sin(3 * math.atan2(y - 19, x - 19.5))
            if jam:
                w.part = "jam"
                q = p + o * (34 + 9 * math.sin(x * 1.7 + y))
                w.plate(q, o, up, (R * STEP * 0.98 * math.cos(b), 20, R * STEP * 0.98), JAM)
            if dot == "#":
                w.part = "corner" if corner else "code"
                w.plate(p + o * (30 if corner else 0), o, up, (R * STEP * 0.92 * math.cos(b), 40 if corner else 15, R * STEP * 0.92), SQUARE if corner else CODE)
    for m in range(7):                                                       # it is still running down
        p, o = on(6.4 * STEP, -10.6 * STEP - 0.05 * m, R + 34)
        w.part = "jam"
        w.plate(p, o, UP - o * (UP @ o), (44 - 4 * m, 18, 31), JAM)
    c, o = on(-0.30, -0.12, 850)                                              # up and down, like somebody with a lawn to do
    u = W.unit(np.array([0.0, 0.2, -1.0]) + o * 0.6)
    f = UP
    man(w, c, W.unit(o), f, JAM, 0.72, ((0.8, -0.3), (0.8, -0.3)), stride=0.8, hat=JAM, part="man")
    s = np.cross(W.unit(o), f)
    w.part = "mower"
    for i in range(12):
        g = math.tau * i / 12
        d = f * math.cos(g) + o * math.sin(g)
        for e in (-1, 0, 1):
            w.plate(c + f * 104 + o * 40 + d * 28 + s * 34 * e, d, s, (15, 10, 31), JAM if e else W.BLUE)
    for m in range(4):
        w.plate(c + f * (56 + 13 * m) + o * (78 - 12 * m), s, f - o, (13, 13, 18), W.BLUE)
    FLOOR = -690.0                                                           # his board. He was winning
    for x in range(-7, 8):
        for z in range(-7, 8):
            p = np.array([62.0 * x, FLOOR, 62.0 * z + 120])
            if not fits(p, 480, 1140):
                continue
            w.part = "board"
            w.plate(p, UP, X, (57, 12, 57), W.BLUE)
            v = (x * 7 + z * 11 + x * z) % 9
            if v < 5:
                w.part = "stone"
                for k in range(3):
                    g = math.tau * k / 3
                    w.plate(p + UP * 24 + np.array([math.cos(g), 0, math.sin(g)]) * 9, UP, [math.cos(g), 0, math.sin(g)], (31, 17, 23), CODE if v < 2 else SQUARE if v == 2 else W.BLUE)
    for x, dom, e in ((-560.0, CODE, 1), (560.0, SQUARE, -1)):
        man(w, np.array([x, FLOOR - 60, 220.0]), UP, X * e, dom, 1.7, ((0.95, -0.35), (0.3, 0.55)), part="player")
    for k in range(6):                                                       # telephones, all going ping
        g = 2.0 + 0.46 * k
        p = np.array([860 * math.sin(g), 300.0 + 150 * math.sin(k * 2.1), -860 * math.cos(g)])
        o = -W.unit(p)
        s = W.unit(np.cross(UP, o))
        v = np.cross(o, s)
        for x in range(4):
            for y in range(7):
                rim = x in (0, 3) or y in (0, 6)
                w.part = "phone"
                w.plate(p + s * 37 * (x - 1.5) + v * 37 * (y - 3), o, v, (34, 16 if rim else 10, 34), (JAM if k % 2 else SQUARE) if rim else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "corner", "code", "jam", "man", "mower", "player", "stone", "phone", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1172], [0, 0, 0], 122),
    "jam": eye([760, -420, -760], [320, -330, -480], 96),
    "board": eye([420, -240, 1050], [-60, -600, 200], 104),
    "side": eye([-1000, 260, -560], [-200, 60, -400], 104),
}
PARTS = {"nucleus": "Puzzlecube", "membrane": "Circuit", "cytoplasm": ("Sherd", "even"), "sky": "Edge"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
