"""Nobody told the needles about circles.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "droppedthelot"
SEED = 2803
NAME = "She Dropped the Lot and Counted"
DESCRIPTION = "The floor is made of boards, and there is a gap between each of them and the next. She has dropped the needles. Do not pick them up yet. Count how many have landed across a gap and how many have not. If a needle is as long as a board is wide, then you do a very small sum, and what comes out is the number that you use for circles. There is not a circle anywhere. There is a floor and some needles. It is three, and a bit, and it is a little nearer every time you do it, and you have to do it a great many times. An officer who was getting over a wound did it eleven hundred times, in bed, on a tray. A count thought of it. He used to throw loaves of bread over his shoulder onto the tiles, and he counted those as well."
SUBJECT = "Buffon's needle problem, needles dropped on floorboards, estimating pi, geometric probability, crossing the lines between planks, Comte de Buffon, Monte Carlo method, 3.14159"
ORIGIN = {
    "maker": "a count, who threw loaves of bread over his shoulder and then turned round and counted",
    "today": "a hundred and sixty down, and it comes to three and a bit",
    "needs": "a floor, and a great many needles, and nobody to tidy up",
}
BOARD, ACROSS, BETWEEN = W.TEAMS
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
BOARDS = 21
FLOOR = 850.0
TURN = math.tau * 0.80 / BOARDS                 # one board and its gap
WIDE = FLOOR * TURN                             # and a needle is just as long as that


def on(g, x, r=FLOOR):
    """g round the floor, which goes nearly all the way round, and x along the boards."""
    a = math.pi / 2 + g
    o = np.array([0.0, -math.cos(a - math.pi / 2) * 0 + math.sin(a - math.pi / 2), math.cos(a - math.pi / 2)])
    return o * r + np.array([x, 0, 0]), -o, np.array([0.0, math.cos(a - math.pi / 2), -math.sin(a - math.pi / 2)])


def boards(w):
    for i in range(BOARDS):
        g = (i - (BOARDS - 1) / 2) * TURN
        cut = 190 * ((i * 0.618) % 1)
        for k in range(-13, 14):
            x = 62 * k
            c, n, t = on(g, x, FLOOR + 14)
            if not fits(c, 500, 1165):
                continue
            if abs((x + cut) % 372) < 30:                                    # where one plank ends and the next begins
                for e in (-1, 1):
                    w.part = "nail"
                    w.plate(c + t * WIDE * 0.28 * e + n * 8, n, t, (13, 15, 13), W.BLUE)
                continue
            for e in (-1, 0, 1):
                w.part = "board"
                w.plate(c + t * WIDE * 0.285 * e, n, [1, 0, 0], (WIDE * 0.265, 6, 59), BOARD if (i * 5 + e + (x + cut) // 372) % 3 else W.BLUE)


def needles(w):
    """Dropped, and nobody has moved one of them."""
    rng = np.random.default_rng(31415)
    down, over = [], 0
    for _ in range(9000):
        if len(down) >= 172:
            break
        g = rng.uniform(-0.5, 0.5) * TURN * BOARDS
        x = rng.uniform(-700, 700)
        lean = rng.uniform(0, math.pi)
        c, n, t = on(g, x, FLOOR - 26 - 17 * (len(down) % 3))
        d = t * math.sin(lean) + np.array([math.cos(lean), 0, 0])
        if not fits(c, 480, 1105) or any(np.linalg.norm(c - q) < 74 for q in down):
            continue
        down.append(c)
        far = abs(math.sin(lean)) * WIDE / 2 / FLOOR
        a, b = (g - far) / TURN + BOARDS / 2, (g + far) / TURN + BOARDS / 2
        hit = math.floor(a) != math.floor(b)
        over += hit
        dom = ACROSS if hit else BETWEEN
        s = np.cross(n, d)
        fat = 15 if hit else 21
        for m in range(4):
            w.part = "needle"
            w.plate(c + d * WIDE * (-0.36 + 0.19 * m), n, d, (fat - 3 * (m == 3), fat - 3, WIDE * 0.175), dom)
        for e in (-1, 1):                                                    # its eye
            w.part = "eye"
            w.plate(c - d * WIDE * 0.51 + s * 10 * e, n, d, (8, 11, 28), dom)
        w.part = "eye"
        w.plate(c - d * WIDE * 0.51 - d * 20, n, s, (9, 11, 25), W.BLUE)
    assert 0.55 < over / len(down) < 0.72, (over, len(down))                 # two over pi


def loaf(w, c, d, up, k=1.0):
    """A long loaf, with cuts in the top."""
    d, u = W.unit(d), W.unit(up - np.asarray(d) * (up @ W.unit(d)))
    s = np.cross(d, u)
    for m in range(-5, 6):
        r = 38 * math.sqrt(max(0.12, 1 - (m / 5.7) ** 2)) * k
        for j in range(8):
            g = math.tau * j / 8
            o = u * math.cos(g) + s * math.sin(g)
            w.part = "loaf"
            w.plate(c + d * 32 * m * k + o * r, o, d, (r * 0.74, 11, 29 * k), W.BLUE if j in (0, 1, 7) and m % 2 == 0 else ACROSS)


def tin(w):
    """The tin they came in."""
    c = np.array([300.0, 150.0, -700.0])
    d = W.unit(np.array([-0.35, -0.85, 0.42]))
    a, b = W.tangent_pair(d)
    for m in range(5):
        for k in range(16):
            g = math.tau * k / 16
            o = a * math.cos(g) + b * math.sin(g)
            w.part = "tin"
            w.plate(c + o * 96 - d * 37 * m, o, d, (34, 13, 34), BETWEEN if m != 2 else W.BLUE)
    for i in range(11):
        t = i / 10
        p = c + d * (50 + 330 * t) + a * 70 * math.sin(i * 2.4) * (1 + t) + b * 60 * math.cos(i * 3.1) * (1 + t)
        q = W.unit(d + 0.9 * t * (a * math.cos(i * 1.9) + b * math.sin(i * 1.9)))
        for m in range(3):
            if fits(p, 470, 1165):
                w.part = "tin"
                w.plate(p + q * 34 * (m - 1), a, q, (15 - 3 * m, 15 - 3 * m, 31), BETWEEN)


def count(w):
    """The count, who does it with bread."""
    c = np.array([-430.0, -330.0, -800.0])
    man(w, c, UP, np.array([-0.5, 0, -0.86]), ACROSS, 1.75, ((-0.5, 1.2), (-0.7, 1.0)), part="count")
    h = c + UP * 182 * 1.75
    f = W.unit(np.array([-0.5, 0, -0.86]))
    s = np.cross(UP, f)
    for e in (-1, 1):                                                        # his wig
        for m in range(3):
            for q in W.fibonacci(10):
                w.part = "wig"
                w.plate(h + s * 57 * e - f * 14 - UP * (36 * m - 22) + q * 17, q, W.tangent_pair(q)[0], (17, 9, 17), W.BLUE)
    for m, (p, d) in enumerate((((-300, 60, -640), (1, 0.7, 0.4)), ((-120, 480, -500), (0.8, -0.3, 0.9)), ((180, 640, -160), (0.5, -0.9, 0.5)))):
        loaf(w, np.array(p, float), np.array(d, float), np.array([0.2, 1.0, -0.4]), 1.0)


def build(w):
    count(w)
    tin(w)
    needles(w)
    boards(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "count", "wig", "loaf", "tin", "needle", "eye", "nail", "board")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 60, -1174], [0, 0, 0], 118),
    "count": eye([-160, 160, -1130], [-330, 40, -560], 92),
    "floor": eye([460, 420, -480], [-260, -560, 380], 100),
    "side": eye([1160, 80, -60], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Butterflies", "cytoplasm": ("Haberdashery", "even"), "sky": "Allpoints"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
