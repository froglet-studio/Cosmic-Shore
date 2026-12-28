"""The gold ones have got long legs and they walk straight through. The blue ones bump into everybody.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onlytheblueones"
SEED = 2777
NAME = "It Only Stops for the Blue Ones"
DESCRIPTION = "He asked her why it was blue, and she said that it was the sea, and it isn't. There is every colour in what comes out of the sun. The air is full of very small things, two and two, and the long slow light goes over the top of them and does not notice. The short light bumps into them, and it is knocked off sideways, and then it bumps into another. So it comes at you from everywhere at once, and you look up, and it is all blue. In the evening it has got much more air to come through. All the blue has been knocked out of it on the way, over somebody else's house, where it is still the afternoon, and you get what is left. The dog has never asked."
SUBJECT = "Rayleigh scattering, sunlight and air molecules, nitrogen, why the sky is blue and the sunset is red."
ORIGIN = {
    "maker": "a great many very small things, two and two",
    "today": "it is about four in the afternoon",
    "needs": "somebody to ask the dog",
}
BLUEST, DOG, GOLD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
SUN = np.array([-700.0, 560.0, -60.0])


def sun(w):
    c = SUN
    for q in W.fibonacci(170):
        w.part = "sun"
        w.plate(c + q * 150, q, W.tangent_pair(q)[0], (40, 14, 40), GOLD if (q @ W.unit([1.0, 0.3, -1.0])) < 0.86 else W.BLUE)
    for i in range(18):
        g = math.tau * i / 18
        a, b = W.tangent_pair(W.unit(-c))
        o = a * math.cos(g) + b * math.sin(g)
        for k in range(3 if i % 2 else 2):
            p = c + o * (190 + 42 * k)
            if fits(p, 460, 1165):
                w.part = "sun"
                w.plate(p, W.unit(c), o, (32 - 8 * k, 15, 40), GOLD)


def wave(w, a, b, side, high, turns, wide, dom, part, step=30):
    u = W.unit(b - a)
    long = np.linalg.norm(b - a)
    s = W.unit(side - u * (side @ u))
    n = np.cross(u, s)
    k = int(max(long, 4.0 * high * turns * 1.08) / step)
    last = None
    for i in range(k + 1):
        t = i / k
        p = a + u * long * t + s * high * math.sin(math.tau * turns * t)
        if last is not None and fits(p, 455, 1160) and fits(last, 455, 1160):
            w.part = part
            w.plate((p + last) / 2, np.cross(p - last, n), p - last, (wide, 13, np.linalg.norm(p - last) + 1), dom)
        last = p


def long_ones(w):
    """The gold ones, who walk straight through."""
    for i, (y, z) in enumerate(((610, -420), (660, 330), (420, -640), (380, 640), (-30, -760), (30, 760), (820, -40))):
        a = np.array([-760.0, y + 210, z * 0.75])
        b = np.array([1080.0, y - 330, z])
        wave(w, a, b, np.array([0, 1.0, 0.0]), 46, 2.7, 44, GOLD, "long")


def blues(w):
    """The small things, and what the blue does when it gets to one."""
    rng = np.random.default_rng(1871)
    put = []
    for _ in range(9000):
        p = W.unit(rng.normal(size=3)) * rng.uniform(560, 1010)
        if p[1] < -300 or (p[0] < -150 and p[1] > 150 and p[2] < 0) or (p[2] < -560 and abs(p[0]) < 420) or np.linalg.norm(p - SUN) < 430 or any(np.linalg.norm(p - q) < 390 for q in put):
            continue
        put.append(p)
        d = W.unit(rng.normal(size=3))
        for e in (-1, 1):
            for q in W.fibonacci(16):
                if q @ (d * e) < -0.62:
                    continue
                w.part = "air"
                w.plate(p + d * 31 * e + q * 42, q, W.tangent_pair(q)[0], (31, 13, 31), W.BLUE)
        a, b = W.tangent_pair(d)
        for i in range(9):                                                   # out it goes, any way but on
            q = W.fibonacci(9)[i]
            q = W.unit(q[0] * d + q[1] * a + q[2] * b)
            long = 88 + 24 * (i % 3)
            wave(w, p + q * 84, p + q * (90 + 1.35 * long), W.tangent_pair(q)[0], 17, 3.0, 19, BLUEST, "blue", 21)


def tuft(w, x, z):
    p = np.array([x, -700 - 0.00022 * (x * x + z * z), z])
    return p


def hill(w):
    """A hill to lie on, and the two of them, and the dog."""
    for m in range(13):
        r = 26 + 55 * m
        n = max(5, int(math.tau * r / 60))
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = tuft(w, *(o * r)[[0, 2]])
            if fits(p, 470, 1160):
                w.part = "hill"
                w.plate(p, W.unit(UP + 0.00044 * r * o), o, (math.tau * r / n - 4, 14, 51), W.BLUE if (m + i) % 6 else DOG)


def folk(w):
    up = UP
    for j, (x, z, turn, dom) in enumerate(((-210, -330, 0.15, DOG), (40, -400, -0.12, DOG))):
        f = W.unit([math.sin(turn), 0.0, 1.0])                               # lying on their backs, feet to us
        s = np.cross(up, f)
        g = tuft(w, x, z)
        h = lambda a, b, c=0.0: g + f * a + up * (b + 26) + s * c
        w.part = "folk"
        T.limb(w, [h(-10, 12), h(62, 16), h(126, 14)], 42, dom, 26)
        T.ball(w, h(192, 26), 44, up, lambda o: W.BLUE if o[1] > 0.1 else dom, 23, 11)
        for e in (-1, 1):
            T.limb(w, [h(-16, 8, 22 * e), h(-84, 44 if e > 0 else 8, 27 * e), h(-150, 6, 27 * e)], 18, dom, 26)
            T.limb(w, [h(112, 14, 44 * e), h(164, 26, 92 * e), h(214, 16, 52 * e)], 13, W.BLUE, 24)
        if j == 0:
            T.limb(w, [h(112, 40, -40), h(120, 110, -56), h(112, 186, -52)], 13, W.BLUE, 24)     # that bit, up there
    g = tuft(w, 300, -330)
    f = W.unit([-0.8, 0, -0.6])
    s = np.cross(up, f)
    h = lambda a, b, c=0.0: g + f * a + up * b + s * c
    w.part = "dog"
    T.limb(w, [h(-70, 40), h(-20, 96), h(24, 148)], 39, DOG, 24)
    T.ball(w, h(48, 208), 41, up, lambda o: DOG, 22, 11)
    T.limb(w, [h(74, 202), h(118, 196)], 21, W.BLUE, 18)
    T.limb(w, [h(-92, 30), h(-146, 38), h(-182, 82)], 11, DOG, 22)
    for e in (-1, 1):
        T.limb(w, [h(38, 118, 20 * e), h(48, 60, 22 * e), h(56, 12, 22 * e)], 13, DOG, 23)
        w.plate(h(34, 214, 43 * e), s * e, up, (28, 10, 56), W.BLUE)


def build(w):
    folk(w)
    sun(w)
    blues(w)
    long_ones(w)
    hill(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "folk", "dog", "sun", "air", "blue", "long", "hill")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([120, 60, -1150], [0, 20, 0], 116),
    "folk": eye([90, -330, -960], [30, -680, -260], 72),
    "sun": eye([-180, 420, -1080], [-560, 440, 0], 92),
    "above": eye([-300, 1080, -420], [0, 0, 0], 106),
}
PARTS = {"nucleus": "Dodgems", "membrane": "Steam", "cytoplasm": ("Snowflake", "layers"), "sky": "Controlroom"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
