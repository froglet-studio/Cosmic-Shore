"""The gulf stream: warm river in the sea with rings breaking off it, cold and warm, and the deep cold water sinking at the top of the world and creeping back along the bottom.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobanks"
SEED = 2631
NAME = "The Short Way Is Shut"
DESCRIPTION = "There is a river in the sea with no banks. It carries more than all the rivers there are, and it is warm, and it goes to visit people who have done nothing to deserve it. It cannot keep straight. It throws a loop, and the loop comes off, and goes round by itself for two years with somebody else's fish in it. At the top it gives away the last of the warm, and it is cold and salt and heavy, and it goes down. The way back is along the bottom, in the dark. It takes a thousand years."
ORIGIN = {
    "maker": "the sun, which is heavier on the middle than on the ends",
    "today": "somewhere in the second week of March",
    "needs": "salt, wind, and a world that will keep turning round",
}
COLD, DEEP, WARM = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def on(lon, lat, r):
    """A place in the sea: degrees along, degrees up, and how far out from the middle of the world."""
    a, b = math.radians(lon), math.radians(lat)
    return r * np.array([math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b)])


def course(t):
    """The river, 0 at the hot end and 1 where it gives up: close to the coast at first, then swinging wider and wider."""
    lon = -92 + 172 * t
    lat = -30 + 84 * t + 15 * min(1, max(0, t - 0.22) * 3) * math.sin(t * 23)
    return lon, lat


def river(w):
    top = lambda t: 905 - 26 * t
    n = 92
    lanes = 7
    for i in range(n):
        t = (i + 0.5) / n
        p, q = (on(*course(u), top(t)) for u in (t - 0.004, t + 0.004))
        c, along = (p + q) / 2, W.unit(q - p)
        out = W.unit(c)
        side = np.cross(along, out)
        wide = 34 * (1 - 0.35 * t)
        for k in range(lanes):
            e = k - lanes // 2
            if t > 0.80 and (i * 5 + k * 3) % 10 < (t - 0.80) * 40:
                continue                                                     # losing its warm
            w.part = "river"
            lift = 34 * (1 - (e / 3.6) ** 2)
            w.plate(c + side * e * wide + out * lift, out + side * e * 0.13, along, (wide * 0.88, 17, 24), WARM if abs(e) < 3 else W.BLUE)
        if i % 5 == 2:                                                       # the fast part, standing up along the inside edge
            w.part = "crests"
            w.rod([c - side * wide * 4.4 + out * h + along * h * 0.5 for h in (-10, 40, 84)], 24, 14, 40, COLD, normal=side)


def ring(w, lon, lat, size, warm, r=890):
    """One that came off: a wheel of sea turning by itself, warm ones humped up and cold ones dished."""
    c = on(lon, lat, r)
    out = W.unit(c)
    a, b = W.tangent_pair(out)
    for arm in range(3):
        for i in range(24):
            f = 0.30 * i + math.tau * arm / 3
            s = size * (0.20 + 0.80 * i / 24)
            o = a * math.cos(f) + b * math.sin(f)
            t = np.cross(out, o) + o * 0.4
            dome = (1 - (s / size) ** 2) * size * 0.42
            w.part = "rings"
            w.plate(c + o * s + out * (dome if warm else -dome), out + o * (0.6 if warm else -0.6) * s / size, t, (size * 0.12, 13, s * 0.27 + 5), (WARM if warm else COLD) if i % 6 else W.BLUE)


def sinking(w):
    """The top of the world, where it stops being warm and goes down: a curtain of cold falling inward, in pleats."""
    for i in range(30):
        lon = 40 + 118 * i / 29
        for j in range(9):
            t = j / 8
            lat = 62 - 16 * t + 5 * math.sin(i * 1.1)
            r = 890 - 400 * t ** 0.85 + 22 * math.cos(i * 1.1)
            p, q = on(lon, lat, r), on(lon, lat - 1.9, r - 47)
            w.part = "the way down"
            w.plate(p, np.cross(q - p, on(lon + 4, lat, r) - p), q - p, (41, 13, 46), COLD if (i + j) % 7 else W.BLUE)


def back(w):
    """The way home along the bottom, close to the middle and going the other way: slow, wide and dark."""
    for i in range(74):
        t = (i + 0.5) / 74
        def at(u):
            return on(98 - 214 * u, 40 - 98 * u + 12 * math.sin(u * 9), 482 + 26 * math.sin(u * 7))
        c, along = at(t), W.unit(at(t + 0.006) - at(t - 0.006))
        out = W.unit(c)
        side = np.cross(along, out)
        for k in range(-3, 4):
            w.part = "the way back"
            w.plate(c + side * k * 41 + out * 5 * k * k * 0.6, out - side * k * 0.10, along, (37, 14, 26), DEEP if (i + k) % 8 else W.BLUE)


def coast(w):
    """The land it runs along: broken steps down into the sea, on the left, with the shelf that ends all at once."""
    for i in range(30):
        t = i / 29
        lon, lat = course(0.62 * t)
        for k in range(4):
            jag = 4 * math.sin(i * 2.1) + 3 * math.sin(i * 0.9)
            p = on(lon - 17 - 6.0 * k + jag * 0.4, lat + 15 + 5.4 * k + jag, 872 + 38 * k)
            if np.linalg.norm(p) > 1120:
                continue
            w.part = "coast"
            w.plate(p, p, on(lon + 3, lat + 3, 900) - on(lon, lat, 900), (72, 26 + 12 * k, 62), DEEP if k else W.BLUE)


def weed(w):
    """The quiet middle, with weed on it, where nothing goes anywhere."""
    for i in range(46):
        a, s = i * W.GOLDEN, 25 * math.sqrt((i + 0.5) / 46)
        c = on(18 + s * math.cos(a) * 1.3, -30 + s * math.sin(a), 860)
        for m in range(3):
            d = W.unit(W.tangent_pair(W.unit(c))[0] * math.cos(m * 2.1 + i) + W.tangent_pair(W.unit(c))[1] * math.sin(m * 2.1 + i) + W.unit(c) * 0.5)
            w.part = "weed"
            w.plate(c + d * 20, W.tangent_pair(d)[0], d, (12, 9, 34), WARM if m == 0 else COLD)


def build(w):
    river(w)
    for lon, lat, size, warm in ((-14, 41, 112, True), (28, 63, 88, True), (-20, -14, 118, False), (32, 6, 104, False), (66, 14, 84, False)):
        ring(w, lon, lat, size, warm)
    sinking(w)
    back(w)
    coast(w)
    weed(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "crests", "rings", "river", "the way down", "weed", "the way back", "coast")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([1010, 560, 60], [240, 270, -40], 100),
    "rings": eye([760, 330, -830], [60, 40, -420], 100),
    "river": eye([330, 60, -1160], [0, 40, 0], 108),
    "bottom": eye([-420, -880, -560], [0, -100, 0], 104),
}
PARTS = {"nucleus": "Paddlefaster", "membrane": "Mantas", "cytoplasm": ("Krill", "streams"), "sky": "Hehasgotone"}
FLORA = [
    {"species": "Dinobryon", "element": "Charge", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.7},
    {"species": "Asterionella", "element": "Space", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Koi", "Time", 4), ("Hippo", "Mass", 2), ("Crab", "Charge", 3))]
HIVES = []
