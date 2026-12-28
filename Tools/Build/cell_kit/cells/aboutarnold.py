"""She has got the right time in her handbag, and you can have a look at it for a pound a year.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "aboutarnold"
SEED = 2899
NAME = "This Is Arnold and He Is Never Wrong"
DESCRIPTION = "There is a house on a hill, and it has got the right time in it. There is a big red ball on the roof, on a pole. And at five to one it goes half way up, and at two minutes to it goes to the top, and at one o'clock it drops. So all the ships down in the river can see it, and they set their clocks. But if you had not got a ship then you could not see it. You only had to guess. So there was a lady, and she had a watch, and the watch was called Arnold. And on a Monday she went up the hill and knocked at the door, and they gave her a cup of tea, and they looked at Arnold and wrote down on a bit of paper how much wrong he was. It was hardly ever anything. And then she went all round London with him in her handbag. She went to the shops, and the banks, and she went to the clock makers, who did not tell anybody. And she took him out and they all had a look. Her mother had done it, and her father had. Then they got a wireless, and the telephone, and a man stood up and he said that it was silly. And everybody read that in the paper, and she got more customers. She did it until she was eighty-six."
SUBJECT = "Ruth Belville the Greenwich Time Lady, Greenwich time ball, selling the time, chronometer watch Arnold, Royal Observatory"
ORIGIN = {
    "maker": "a house on a hill with the right time in it, and a lady with a handbag",
    "today": "it is Monday, and she has been up for him",
    "needs": "nobody to buy a wireless",
}
BALL, SHIP, WATCH = W.TEAMS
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


def hand(w, c, a, long, wide, dom, part):
    """One hand of the watch, pointing at a (from the top, the way that clocks go)."""
    d = np.array([math.sin(a), math.cos(a), 0])
    n = max(3, int(long / 46))
    for m in range(n):
        r = 505 + long * (m + 0.5) / n
        t = m / (n - 1)
        w.part = part
        w.plate(c + d * r, Z, d, (wide * (1.0 if m != n - 2 else 1.9) * (1 - 0.5 * (m == n - 1)), 15, long / n * 0.92), dom)


def build(w):
    zf = 60.0                                                                # Arnold. He is a watch, and the core is the middle of him
    for r, dom, dz, size in ((560, W.BLUE, 0, 58), (624, W.BLUE, 0, 58), (688, W.BLUE, 0, 58), (756, W.BLUE, 0, 62)):
        n = round(math.tau * r / 60)
        for i in range(n):
            g = math.tau * (i + 0.5 * (int(r) // 60 % 2)) / n
            o = np.array([math.sin(g), math.cos(g), 0])
            w.part = "face"
            w.plate(o * r + Z * zf, Z, np.cross(Z, o), (size, 12, math.tau * r / n * 0.93), dom)
    for i in range(60):                                                      # sixty of them, and the twelve
        g = math.tau * i / 60
        o = np.array([math.sin(g), math.cos(g), 0])
        w.part = "mark"
        big = i % 5 == 0
        w.plate(o * (735 if big else 762) + Z * (zf - 26), Z, o, (46 if big else 13, 14, 118 if big else 40), WATCH)
    for k, (r, dz, wide) in enumerate(((815, -30, 62), (846, 20, 62), (850, 75, 60), (815, 130, 60))):
        n = 84
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.sin(g), math.cos(g), 0])
            w.part = "case"
            w.plate(o * r + Z * (zf + dz), o + Z * (-0.9 if k == 0 else 0.9 if k == 3 else 0), np.cross(Z, o), (wide, 12, math.tau * r / n * 0.92), WATCH if k == 0 else W.BLUE)
    front = Z * (zf - 62)
    hand(w, front, math.tau * 0.985, 270, 84, BALL, "hand")                  # it is just going to be one o'clock
    hand(w, front, math.tau * (0.985 / 12 + 0 / 12), 190, 84, BALL, "hand")
    for m in range(4):                                                       # the knob, and the ring, and his chain
        for i in range(10):
            g = math.tau * i / 10
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "knob"
            w.plate(UP * (884 + 26 * m) + Z * (zf + 50) + o * (34 if m < 2 else 47), o, UP, (25, 14, 24), WATCH if m % 2 else W.BLUE)
    for i in range(30):
        t = i / 29
        g = 0.18 + 1.75 * t
        p = np.array([math.sin(g) * 985, math.cos(g) * 985, zf + 40 + 90 * math.sin(5 * t)])
        d = np.array([math.cos(g), -math.sin(g), 0.4 * math.cos(5 * t)])
        n = np.array([math.sin(g), math.cos(g), 0]) if i % 2 else Z
        if fits(p, 470, 1165):
            w.part = "chain"
            for e in (-1, 1):
                w.plate(p + np.cross(W.unit(d), n) * e * 17, n, d, (11, 14, 52), WATCH if i % 2 else W.BLUE)
    base = np.array([-610.0, -760.0, -470.0])                                # the house, on the hill
    for i in range(230):
        g = i * W.GOLDEN
        r = 420 * math.sqrt((i + 0.5) / 230)
        p = base + np.array([r * math.sin(g), -20 - 0.0010 * r * r, r * math.cos(g)])
        if fits(p, 480, 1165):
            w.part = "hill"
            w.plate(p, UP + np.array([math.sin(g), 0, math.cos(g)]) * r * 0.0019, [math.cos(g), 0, -math.sin(g)], (48, 15, 42), SHIP if i % 7 == 0 else W.BLUE)
    for y in range(5):
        for i in range(8):
            g = math.tau * (i + 0.5) / 8
            o = np.array([math.sin(g), 0, math.cos(g)])
            for x in (-1, 1):
                if not (y in (1, 2, 3) and x > 0 and i % 2):
                    w.part = "house"
                    w.plate(base + UP * (24 + 46 * y) + o * 118 + np.cross(UP, o) * x * 24, o, UP, (44, 15, 42), SHIP if y == 4 else W.BLUE)
    for m in range(3):
        for i in range(8):
            g = math.tau * (i + 0.5) / 8
            o = np.array([math.sin(g), 0, math.cos(g)])
            w.part = "roof"
            w.plate(base + UP * (262 + 25 * m) + o * (106 - 36 * m), UP + o * 0.8, np.cross(UP, o), (42, 13, 88 - 27 * m), SHIP)
    for m in range(10):
        w.part = "pole"
        w.plate(base + UP * (345 + 34 * m), Z, UP, (15, 15, 31), W.BLUE if m % 2 else SHIP)
    for q in W.fibonacci(60):                                                # and it is a big red ball, at the top
        w.part = "ball"
        p = base + UP * 590 + q * 86
        if abs(q[1]) < 0.965 and fits(p, 440, 1172):
            w.plate(p, q, W.tangent_pair(q)[0], (38, 14, 38), BALL)
    for k, (x, z, size) in enumerate(((330.0, -640.0, 1.0), (640.0, -420.0, 0.85), (90.0, -860.0, 0.7), (700.0, -40.0, 0.7))):       # the ships, all looking
        c = np.array([x, -815.0 if k != 2 else -760.0, z])
        f = W.unit(np.array([0.9, 0, 0.35]))
        s = np.cross(UP, f)
        for m in range(-4, 5):
            for e in (-1, 1):
                wide = 34 * math.sqrt(max(0.1, 1 - (m / 4.7) ** 2))
                for y in range(2):
                    p = c + (f * 34 * m + s * e * wide * (0.7 + 0.3 * y) + UP * (28 * y + 1.6 * m * m)) * size
                    if fits(p, 440, 1168):
                        w.part = "ship"
                        w.plate(p, s * e - UP * 0.4 * (1 - y), f, (27 * size, 13, 32 * size), SHIP if True else W.BLUE)
        for m in (-2, 0, 2):
            for y in range(6):
                p = c + (f * 34 * m + UP * (60 + 32 * y)) * size
                if fits(p, 440, 1168):
                    w.part = "ship mast"
                    w.plate(p, s, UP, (9, 9, 29 * size), SHIP)
                    if y in (1, 3, 5):
                        for e in (-1, 1):
                            w.part = "sail"
                            w.plate(p + s * e * (26 - 2 * y) * size + f * 11, f, s, (39 * size, 8, 40 * size), W.BLUE if y == 3 else BALL)
    for i in range(330):
        g = i * W.GOLDEN
        r = 790 * math.sqrt((i + 0.5) / 330)
        x, z = r * math.sin(g), r * math.cos(g)
        p = np.array([x, -862.0 + 7 * math.sin(x / 50) * math.cos(z / 40), z])
        if math.hypot(x - base[0], z - base[2]) > 330 and fits(p, 480, 1165):
            w.part = "river"
            w.plate(p, UP, X, (30, 9, 58), SHIP if i % 6 == 0 else W.BLUE)
    c = np.array([-120.0, -830.0, -640.0])
    man(w, c, UP, np.array([0.7, 0, -0.7]), WATCH, 1.75, ((0.9, 0.35), (0.1, -0.5)), stride=0.5, hat=BALL, part="lady")
    for m in range(4):
        for i in range(12):
            g = math.tau * i / 12
            o = np.array([math.cos(g), 0, math.sin(g)])
            r = 40 + 17 * m
            w.part = "skirt"
            w.plate(c + UP * (132 - 32 * m) + o * r, o + UP * 0.45, UP - o * 0.45, (math.tau * r / 12 * 0.9, 9, 30), WATCH if m != 1 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hand", "mark", "lady", "skirt", "ball", "pole", "roof", "house", "ship mast", "sail", "ship", "knob", "chain", "case", "face", "hill", "river")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1175], [0, -20, 0], 122),
    "house": eye([-260, -300, -1080], [-620, -420, -440], 88),
    "lady": eye([260, -620, -960], [-120, -680, -640], 80),
    "side": eye([1020, 200, -540], [0, -100, 0], 108),
}
PARTS = {"nucleus": "Itwassoupwhenhesetoff", "membrane": "Clockwork", "cytoplasm": ("Sprig", "hourglass"), "sky": "Movement"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
