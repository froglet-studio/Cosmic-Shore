"""A tank for catching neutrinos, a mile down under a mountain: a round wall and two round ends covered in glass bulbs that all look in at the core, still water, one ring of light on the wall from the only thing that has happened since Thursday, and two people in a rubber boat polishing the bulbs before it is filled to the top.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "tenthousandeyes"
SEED = 2597
NAME = "Ten Thousand Eyes and Nothing Yet"
DESCRIPTION = "Hold up your thumb. A hundred thousand million of them went through it just then, and did not notice it. They come from the middle of the sun and they go through the world as if it was not there. So somebody dug a hole a mile down, where it is quiet, and filled it with the cleanest water there has ever been, and put ten thousand glass eyes round the walls, and turned the light off. Then they waited. Now and again, about as often as you sneeze, one of them does hit something, and there is a small blue ring on the wall for a hundred millionth of a second. That is it. That is all there is. Find the ring and fly back down the light to where it started. The two in the boat are polishing. One of them has dropped the cloth. It is not a hard job but you must not breathe on anything."
ORIGIN = {
    "maker": "patient people, who wanted to look at the sun from underneath",
    "today": "three quarters full, on a Monday, nothing since Thursday",
    "needs": "a mountain, some very clean water, and ten thousand eyes that do not blink",
}
STEEL, LIGHT, GLASS = (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])
R, H = 836, 655
WATER = 452
START = np.array([330.0, -330.0, -330.0])                                    # where it happened
AIM = W.unit([-1.0, 0.30, 0.10])


def lit(p):
    """Whether a bulb is on the ring: the light goes out in a cone, not quite forty degrees wide."""
    d = W.unit(p - START)
    return abs(math.degrees(math.acos(max(-1, min(1, d @ AIM)))) - 38) < 7.0


def open_(a):
    return abs((a + math.pi / 2 + math.pi) % math.tau - math.pi) < 0.66


def bulb(w, p, n, y, size):
    """A glass bulb: a round dome looking in, with a pale eye, in a steel collar."""
    x = np.cross(n, y)
    on = lit(p)
    for t, k, long in ((1.18, 11, 0.50), (0.62, 7, 0.52)):
        for i in range(k):
            f = math.tau * (i + 0.5) / k
            e = x * math.cos(f) + y * math.sin(f)
            d = n * math.cos(t) + e * math.sin(t)
            w.part = "lit bulb" if on else "bulb"
            w.plate(p + d * size, d, np.cross(n, e), (math.tau * size * math.sin(t) / k * 0.92, 10, size * long), LIGHT if on else GLASS)
    w.plate(p + n * size, n, y, (size * 0.52, 14, size * 0.52), W.BLUE)
    for i in range(11):
        f = math.tau * i / 11
        e = x * math.cos(f) + y * math.sin(f)
        w.part = "collar"
        w.plate(p - n * 2 + e * size * 1.22, n, e, (math.tau * size * 1.22 / 11 * 0.93, 11, 17), STEEL if not on else W.BLUE)


def tank(w):
    m, rows = 22, 6
    far = math.tau * R / m
    for j in range(rows):
        y = -H + 108 + (2 * H - 216) * j / (rows - 1)
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            if open_(a):
                continue
            n = np.array([-math.cos(a), 0, -math.sin(a)])
            bulb(w, -n * R + UP * y, n, UP, 76)
    for e in (-1, 1):                                                        # the two ends
        for q in range(-4, 5):
            for s in range(-4, 5):
                x, z = 222 * (q + s / 2), 192 * s
                if math.hypot(x, z) > 720 or e > 0:
                    continue
                bulb(w, np.array([x, e * (H + 40), z]), -UP * e, np.array([0, 0, 1.0]), 76)
    for y, col in ((-H - 6, STEEL), (H + 12, STEEL)):                        # rims
        for i in range(74):
            a = math.tau * i / 74
            d = np.array([math.cos(a), 0, math.sin(a)])
            w.part = "rim"
            w.plate(d * (R + 26) + UP * y, d, UP, (math.tau * R / 74 * 0.96, 11, 44), W.BLUE if i % 6 == 0 else col)
    for a in (-math.pi / 2 - 0.70, -math.pi / 2 + 0.70):                     # and the edge of the piece left off
        d = np.array([math.cos(a), 0, math.sin(a)])
        w.part = "rim"
        w.rod([d * R + UP * y for y in np.linspace(-H + 40, H - 30, 22)], 44, 44, 56, W.BLUE)


def ring_of_light(w):
    """What happened: a spark, the short track it knocked out, and the cone of light going off from it to the wall."""
    x, y = W.tangent_pair(AIM)
    for d in W.fibonacci(18):
        w.part = "spark"
        w.rod([START + d * 24, START + d * 50, START + d * (78 + 30 * math.sin(d[0] * 20))], 11, 11, 28, W.BLUE)
    w.part = "track"
    w.rod([START + AIM * t for t in (90, 130, 170)], 19, 19, 38, LIGHT)
    for k in range(15):
        f = math.tau * k / 15
        d = W.unit(AIM * math.cos(math.radians(38)) + (x * math.cos(f) + y * math.sin(f)) * math.sin(math.radians(38)))
        ts = [t for t in np.arange(130, 1900, 62)]
        for i, t in enumerate(ts):
            p = START + d * t
            if math.hypot(p[0], p[2]) > R - 60 or abs(p[1]) > H - 50 or np.linalg.norm(p) < 450:
                if np.linalg.norm(p) < 450:
                    continue
                break
            if (i + k) % 2:
                w.part = "cone"
                w.plate(p, W.tangent_pair(d)[0], d, (15, 15, 54), LIGHT)


def person(w, c, face, reach, col):
    """Somebody small in overalls and a hat with a lamp on it."""
    g = W.unit(face)
    s = W.unit(np.cross(UP, g))
    for t, r in ((-6, 32), (24, 34), (54, 30)):
        for j in range(8):
            f = math.tau * j / 8
            d = s * math.cos(f) + g * math.sin(f)
            w.part = "person"
            w.plate(c + UP * t + d * r, d, UP, (math.tau * r / 8 * 0.92, 11, 28), col)
    h = c + UP * 104
    for d in W.fibonacci(16):
        w.part = "person"
        w.plate(h + d * 28, d, W.tangent_pair(d)[0], (24, 10, 24), STEEL if d[1] > 0.15 else W.BLUE)
    w.plate(h + g * 34 + UP * 18, g, UP, (15, 15, 15), GLASS)
    for e in (-1, 1):
        q = c + UP * 60 + s * 36 * e
        w.part = "arm"
        w.rod([q, q + (reach - q) * 0.45 + UP * 12 * e, reach + s * 14 * e], 17, 17, 30, col)
    w.part = "cloth"
    w.plate(reach + g * 12, g, UP, (40, 11, 40), W.BLUE)


def boat(w):
    c = np.array([330.0, WATER + 34.0, -240.0])
    a = 0.5
    x, z = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
    m = 30
    for i in range(m):
        f = math.tau * i / m
        p = lambda f: c + x * 176 * math.copysign(abs(math.cos(f)) ** 0.75, math.cos(f)) + z * 96 * math.copysign(abs(math.sin(f)) ** 0.75, math.sin(f))
        g = W.unit(p(f + 0.05) - p(f - 0.05))
        far = np.linalg.norm(p(f + math.pi / m) - p(f - math.pi / m))
        o = np.cross(g, UP)
        for j in range(7):
            b = math.tau * j / 7
            d = o * math.cos(b) + UP * math.sin(b)
            w.part = "boat"
            w.plate(p(f) + d * 31, d, g, (27, 10, far * 0.92), LIGHT if i % 10 else W.BLUE)
    for i in (-1, 0, 1):
        w.plate(c + x * 74 * i - UP * 16, UP, x, (120, 11, 70), W.BLUE)
    person(w, c + x * 80 + UP * 24, x + z * 0.4, c + x * 196 + z * 60 + UP * 130, STEEL)
    person(w, c - x * 78 + UP * 24, -z - x * 0.3, c - x * 106 - z * 112 + UP * 66, STEEL)
    d = c - x * 150 - z * 210 - UP * 96                                      # the cloth, on its way down
    for i in range(3):
        for j in range(3):
            w.part = "cloth"
            w.plate(d + x * (i - 1) * 27 + z * (j - 1) * 27 + UP * 12 * math.sin(i * 1.7 + j), UP + x * 0.4 * math.cos(i * 1.7 + j), x, (25, 9, 25), W.BLUE)


def water(w):
    """The top of the water, three quarters of the way up: only the ripples going out from the boat."""
    c = np.array([330.0, WATER, -240.0])
    for k, r in enumerate((250, 370, 510, 670, 850, 1040)):
        m = int(math.tau * r / 66)
        for j in range(m):
            f = math.tau * j / m
            p = c + np.array([math.cos(f) * r, 0, math.sin(f) * r])
            if math.hypot(p[0], p[2]) < R - 70 and np.linalg.norm(p) > 470 and (j + k) % 7:
                w.part = "ripple"
                w.plate(p, UP, [-math.sin(f), 0, math.cos(f)], (16 - k, 8, 60), W.BLUE)


def build(w):
    boat(w)
    ring_of_light(w)
    tank(w)
    water(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "person", "boat", "cloth", "arm", "spark", "track", "lit bulb", "bulb", "collar", "rim", "cone", "ripple")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([260, 190, -1110], [-60, 20, 0], 104),
    "boat": eye([0, 610, -640], [340, 500, -230], 80),
    "ring": eye([480, 150, -560], [-700, 0, 120], 104),
    "up": eye([-430, -520, 380], [120, 260, 0], 104),
}
PARTS = {"nucleus": "Betterorworse", "membrane": "Spacestation", "cytoplasm": ("Nightshift", "layers"), "sky": "Giantrise"}
FLORA = [
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 5), ("Koi", "Space", 4), ("Gecko", "Time", 3), ("Crab", "Mass", 3))]
HIVES = []
