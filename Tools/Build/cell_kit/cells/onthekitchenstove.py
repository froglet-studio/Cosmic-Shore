"""It was an accident, and she had told him not to do it in the kitchen.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onthekitchenstove"
SEED = 2853
NAME = "He Dropped It on the Stove"
DESCRIPTION = "There was some stuff that came out of a tree, and it bounced, and you could make boots of it. And in the winter the boots went like wood and cracked. In the summer they ran away down your leg, and they smelled so bad that people buried them in the garden. So there was a man who thought that he could make it behave. He put salt in it. He put pepper in it, and cream cheese, and soup. He sold the children's school books to buy some more. He wore a coat of it, and a hat, and he had been in prison for what he owed so often that he called it his hotel. His wife had said not in the kitchen. She came home early one day, and he put it quickly out of the way, and it was the stove. And it did not melt. There was a bit in the middle that had gone just right, and he nailed it outside the door in the cold all night, and in the morning you could still bend it. Everybody else got rich. It goes round on every car, with his name on."
SUBJECT = "Charles Goodyear, vulcanisation of rubber, sulphur and heat, hot stove accident 1839, latex, tyres, cross-linked polymer, rubber boots"
ORIGIN = {
    "maker": "a man who had tried it with soup",
    "today": "he has heard her on the stairs",
    "needs": "a hot stove, and nowhere else to put it",
}
RUBBER, STOVE, HOME = W.TEAMS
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

TIP = W.unit(np.array([0.16, 0.20, -1.0]))       # the wheel faces you, or very nearly
A = W.unit(np.cross(UP, TIP))
B = np.cross(TIP, A)


def build(w):
    n = 60                                                                   # it goes round on every car
    for i in range(n):
        g = math.tau * i / n
        o = A * math.cos(g) + B * math.sin(g)
        t = np.cross(TIP, o)
        for m in range(11):
            a = -1.95 + 3.90 * m / 10
            q = o * math.cos(a) + TIP * math.sin(a)
            p = o * 650 + q * 128
            if p[1] < -430 and p[2] < -40:
                continue                                                     # there is somebody standing here
            r = 650 + 128 * math.cos(a)
            tread = abs(m - 5) < 3
            if tread and (i + abs(m - 5)) % 3 == 0:
                continue
            w.part = "tyre"
            w.plate(p + (q * 13 if tread else 0), q, t, (47, 10 if tread else 7, math.tau * r / n * 0.93), RUBBER if (tread and m != 5) or m in (0, 10) else W.BLUE)
    FLOOR = -800.0
    c = np.array([110.0, FLOOR, -640.0])                                     # the stove
    f, s = np.array([0.0, 0, -1.0]), X
    for x in range(-3, 4):
        for y in range(5):
            for z in (-1, 1):
                door = z < 0 and abs(x) < 2 and 1 <= y <= 2
                if door and False:
                    continue
                w.part = "fire" if door else "stove"
                w.plate(c + s * 44 * x + UP * (62 + 44 * y) - f * 88 * z * -1 * -1, Z, UP, (40, 16 if not door else 20, 40), HOME if door else STOVE if (x + y) % 3 else W.BLUE)
        for z in range(-2, 3):
            w.part = "stove"
            w.plate(c + s * 44 * x + UP * 288 + Z * 40 * z, UP, X, (37, 16, 41), W.BLUE if (x + z) % 2 else STOVE)
    for x in (-1, 1):
        for y in range(4):
            for z in range(-1, 2):
                w.part = "stove"
                w.plate(c + s * 160 * x + UP * (84 + 44 * y) + Z * 50 * z, X, UP, (46, 16, 40), STOVE)
        for z in (-1, 1):
            w.plate(c + s * 124 * x + UP * 20 + Z * 66 * z, Z, UP, (24, 24, 36), W.BLUE)
    for m in range(9):                                                       # its chimney
        for i in range(8):
            g = math.tau * i / 8
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = c + np.array([118.0, 318.0 + 42 * m, 50.0]) + o * 34 + X * max(0, m - 4) * 40
            if fits(p, 445, 1160):
                w.part = "pipe"
                w.plate(p, o, UP, (25, 14, 39), STOVE if m % 3 else W.BLUE)
    b = c + np.array([-70.0, 318.0, -20.0])                                  # and there it is, on the top
    for i, q in enumerate(W.fibonacci(60)):
        r = np.array([92, 38, 62]) * (1 + 0.12 * math.sin(5 * math.atan2(q[2], q[0])))
        w.part = "blob"
        w.plate(b + q * r, q / r * 60, W.tangent_pair(q)[0], (25, 14, 25), RUBBER if i % 5 else W.BLUE)
    man(w, np.array([-190.0, FLOOR, -800.0]), UP, np.array([0.75, 0, -0.35]), RUBBER, 1.6, ((0.7, 1.0), (0.7, 0.95)), hat=RUBBER, part="man")
    man(w, np.array([-480.0, FLOOR + 40, -640.0]), UP, np.array([0.9, 0, -0.3]), HOME, 1.55, ((0.35, 0.1), (0.35, 0.1)), hat=HOME, part="wife")
    for i in range(13):                                                      # boots, from the summer and from the winter
        g = 1.05 + (math.tau - 2.10) * (i + 0.5) / 13
        o = np.array([math.sin(g), 0, -math.cos(g)])
        t = np.cross(UP, o)
        y = -600.0
        c = o * 850 + UP * y
        sag = i % 2
        for e in (-1, 1):
            for m in range(6):
                bend = o * (0 if not sag else 7 * m * m * 0.6)
                w.part = "boot"
                h = 36 * (m if not sag else m * 0.72)
                w.plate(c + t * 46 * e + UP * h + bend, o, UP, (50, 22, 33 if not sag else 24), RUBBER if m < 5 else HOME)
            for m in range(2):
                w.plate(c + t * 46 * e - o * (40 + 32 * m) - UP * 4, UP, o, (46 - 6 * m, 24 - 6 * m, 30), RUBBER if m else W.BLUE)
        for m in range(5):
            w.part = "drip"
            if sag and i % 4 == 1:
                w.plate(c + UP * (-36 - 25 * m) + t * 46, o, UP, (26 - 4 * m, 14, 23), HOME)
    for k, (x, y, r) in enumerate(((-640.0, 330.0, 46), (-560.0, 520.0, 40), (640.0, 330.0, 44), (560.0, 520.0, 42))):     # salt, and pepper, and soup, and cream cheese
        c = np.array([x, y, -560.0])
        for m in range(4):
            for i in range(9):
                g = math.tau * i / 9
                o = np.array([math.cos(g), 0, math.sin(g)])
                w.part = "pot"
                w.plate(c + o * r * (1.25 - 0.1 * m) + UP * 33 * m, o, UP, (r * 0.85 * (1.2 - 0.1 * m), 11, 30), HOME if m % 2 else W.BLUE)
        for m in range(5):
            w.part = "shelf"
            w.plate(c + X * 40 * (m - 2) - UP * 24, UP, X, (110, 13, 37), HOME if m % 2 else W.BLUE)
    for i in range(300):                                                     # the kitchen floor
        x, z = (i % 20 - 9.5) * 84, (i // 20 - 9) * 84
        p = np.array([x, FLOOR - 14, z])
        if fits(p, 480, 1130):
            w.part = "floor"
            w.plate(p, UP, X, (77, 15, 77), HOME if (i + i // 20) % 2 and i % 4 < 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "blob", "man", "wife", "fire", "stove", "pipe", "boot", "drip", "pot", "shelf", "tyre", "floor")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1165], [0, -90, 0], 118),
    "stove": eye([-60, -400, -1080], [40, -560, -640], 96),
    "boots": eye([-900, -300, 640], [100, -500, 300], 100),
    "side": eye([1040, 240, -420], [200, -60, -200], 104),
}
PARTS = {"nucleus": "Itisanutroast", "membrane": "Longspoon", "cytoplasm": ("Kitchen", "even"), "sky": "Notontheboilnow"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
