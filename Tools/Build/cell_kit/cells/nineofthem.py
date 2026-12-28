"""There is a town, and it is standing on a town, and that is standing on another one.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nineofthem"
SEED = 2911
NAME = "He Dug Straight Through It"
DESCRIPTION = "There is a poem, and it has got a town in it, with a big wall and a horse. And everybody said, it is only a poem. But there was a man who had read it when he was seven, and he had said, I will go and find it. So he sold a lot of blue paint, and got rich, and he went. And there was a hill. And he dug a great big ditch right through the middle of the hill, as fast as he could, because he wanted to get to the bottom, where the old things would be. And he found a town. And there was a town under it. There were nine, one on top of the other like pancakes, because every time that it burned down they had just made it flat and begun again. And at the bottom he found a pot full of gold, and he sent all the men off for their dinner so that they would not see, and his wife took it away in her shawl. And he said, this is it, I have found it, these are the king's. But he had gone too far. That was a thousand years before the poem. The one in the poem was up there, near the top. He had dug straight through it to get to the other one, and he had thrown most of it over his shoulder."
SUBJECT = "Heinrich Schliemann at Troy, Hisarlik excavation 1871, nine cities archaeological strata, Priam's treasure"
ORIGIN = {
    "maker": "nine lots of people, and a great many fires",
    "today": "he has sent all the men off for their dinner",
    "needs": "him to slow down",
}
WALL, BURNT, TREASURE = W.TEAMS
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

TRENCH = 0.40                                    # half of how wide he dug it


def house(w, c, o, k, dom, y):
    s = np.cross(UP, o)
    for a, b in ((o, s), (s, o)):
        for e in (-1, 1):
            for i in (-1, 0, 1):
                if a is o and e < 0 and i == 0:
                    continue
                p = c + a * e * 46 * k + b * 32 * i * k + UP * 24 * k
                if fits(p, 470, 1168):
                    w.part = "house"
                    w.plate(p, a * e, b, (46 * k, 12 * k, 29 * k), dom if i else W.BLUE)


def build(w):
    for n in range(9):                                                       # there were nine, one on top of the other, like pancakes
        y = -905 + 92.0 * n
        big = min(860 - 34 * n - 60 * (n > 6), math.sqrt(1125.0 ** 2 - y * y) - 45)
        own = (WALL, W.BLUE, TREASURE, WALL, W.BLUE, BURNT, W.BLUE, WALL, TREASURE)[n]
        inner = math.sqrt(max(0.0, 500.0 ** 2 - y * y)) if abs(y) < 500 else 0
        burnt = n in (1, 5, 6)
        for k in range(12):                                                  # the floor of each one
            r = big - 58 * k
            if r < max(60, inner):
                break
            m = max(6, round(math.tau * r / 72))
            for i in range(m):
                g = math.tau * (i + 0.5 * (k % 2)) / m
                a = (g + math.pi) % math.tau - math.pi
                if abs(a) * r < TRENCH * 560 or abs(a) < 0.22:               # and he dug a great big ditch, right through the middle
                    continue
                o = np.array([math.sin(g), 0, -math.cos(g)])
                p = o * r + UP * (y + 7 * math.sin(3 * g + n) * math.cos(r / 90))
                if fits(p, 470, 1168) and (k < 3 or (i + k) % 3):
                    w.part = "burnt" if burnt else "floor"
                    w.plate(p, UP, np.cross(UP, o), (54, 19 if k else 34, math.tau * r / m * 0.9), own if k == 0 else W.BLUE)
        k = round(math.tau * (big - 12) / 64)                                # each of them had a wall
        for i in range(k):
            g = math.tau * i / k
            a = (g + math.pi) % math.tau - math.pi
            if abs(a) * big < TRENCH * 560 + 20 or abs(a) < 0.22:
                continue
            o = np.array([math.sin(g), 0, -math.cos(g)])
            for h in range(2 if n == 5 or i % 2 else 1):
                p = o * (big - 14 + 7 * h * 0) + UP * (y + 33 + 25 * h)
                if fits(p, 470, 1168):
                    w.part = "wall"
                    w.plate(p, o, np.cross(UP, o), (25, 34, math.tau * big / k * 0.88), own if h == 0 or n == 5 else W.BLUE)
        for i in range(11):
            g = 0.62 + (math.tau - 1.24) * (i + 0.5) / 11 + 0.15 * math.sin(3 * n + i)
            o = np.array([math.sin(g), 0, -math.cos(g)])
            r = big - 96 - 40 * (i % 2)
            if r > inner + 60 and (i + n) % 3:
                house(w, o * r + UP * (y + 14), o, 0.82, WALL if not burnt else BURNT, y)
    top = -905 + 92.0 * 9
    for i in range(16):                                                      # and the top one is only some grass, and a goat
        g = 0.5 + (math.tau - 1.0) * i / 15
        o = np.array([math.sin(g), 0, -math.cos(g)])
        for m in range(3):
            p = o * (545 + 14 * m) + UP * (top + 8 + 40 * m)
            if fits(p, 470, 1168) and (i * 7) % 5 > m:                       # some posts, that are still standing up
                w.part = "post"
                w.plate(p, o, UP, (34, 34, 37), WALL if m == 2 else W.BLUE)
    for m in range(13):                                                      # planks to run the barrows on, going down
        p = np.array([0.0, -330 - 44.0 * m, -500.0 - 24 * m * (1 if m < 8 else 0.2)])
        if fits(p, 440, 1165):
            w.part = "plank"
            w.plate(p, UP + Z * -0.4, X, (30, 14, 150), TREASURE if m % 4 == 0 else W.BLUE)
    man(w, np.array([-150.0, -868.0, -560.0]), UP, np.array([0.9, 0, -0.1]), WALL, 1.35, ((0.8, 0.1), (0.8, 0.0)), hat=BURNT, part="man")
    man(w, np.array([150.0, -868.0, -590.0]), UP, np.array([-0.9, 0, -0.2]), BURNT, 1.3, ((0.7, 0.0), (0.7, 0.1)), part="wife")
    c = np.array([0.0, -862.0, -600.0])                                      # and at the bottom he found a pot, full of gold
    for m in range(5):
        r = (26, 42, 50, 46, 34)[m]
        for i in range(12):
            g = math.tau * i / 12
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "pot"
            w.plate(c + UP * (17 * m) + o * r, o, np.cross(UP, o), (15.5, 9, math.tau * r / 12 * 0.9), TREASURE)
    for i in range(110):
        g = i * W.GOLDEN
        t = (i * 0.7549) % 1
        s = (i * 0.5698) % 1
        p = c + UP * (88 + 330 * t) + np.array([math.cos(g), 0, math.sin(g)]) * (16 + 230 * t * s) - Z * 90 * t
        if fits(p, 440, 1165):
            w.part = "gold"
            w.plate(p, [math.cos(2 * i), 0.5, math.sin(3 * i)], UP, (17, 7, 17) if i % 3 else (11, 11, 34), TREASURE)
    for i in range(70):                                                     # he had thrown most of it over his shoulder
        g = i * W.GOLDEN
        e = 1 if i % 2 else -1
        t = (i * 0.7549) % 1
        s = (i * 0.5698) % 1
        p = np.array([e * (330 + 420 * t), -850 + 150 * s * (1 - t), -640 + 330 * t + 90 * s])
        if fits(p, 470, 1165):
            w.part = "rubble"
            w.plate(p, [math.sin(i), math.cos(3 * i), math.sin(5 * i)], W.tangent_pair(W.unit(np.array([math.sin(i), math.cos(3 * i), math.sin(5 * i)])))[0], (24 * (0.5 + s), 18, 28 * (0.5 + s)), BURNT if i % 5 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pot", "man", "wife", "gold", "plank", "post", "wall", "house", "burnt", "floor", "rubble")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1160], [0, -200, 0], 122),
    "pot": eye([40, -640, -1010], [0, -800, -580], 92),
    "layers": eye([-860, -160, -760], [-300, -520, 0], 100),
    "above": eye([300, 1080, -340], [0, -200, 0], 106),
}
PARTS = {"nucleus": "Nightbus", "membrane": "Walkingtown", "cytoplasm": ("Sherd", "even"), "sky": "Trilithons"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
