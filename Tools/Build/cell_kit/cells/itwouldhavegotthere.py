"""It is only a tap and a long tap, and it got to Baltimore before he had let go.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itwouldhavegotthere"
SEED = 2771
NAME = "It Would Have Got There in Time"
DESCRIPTION = "He painted portraits, and he was a long way from home painting somebody important. A letter came to say that his wife was ill. By the time that he had got home she had been buried, and the letter had been as quick as letters were. So he gave up painting, more or less. He thought about a wire. It is a very simple thing. You press a key, and a long way off a bit of iron jumps. A short one and a long one, that is all there is, and you can say anything you like with it. It took him nineteen years. It goes along beside the railway now, from pole to pole, and it goes round the whole world. He was always very quick to answer."
SUBJECT = "The electric telegraph, a Morse key, code of dots and dashes sent along a wire on poles to a sounder with two coils."
ORIGIN = {
    "maker": "a painter who got home too late",
    "today": "somebody at the other end is writing it down",
    "needs": "one more word, and then stop",
}
IRON, SAY, BRASS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
CODE = {"w": ".--", "h": "....", "a": ".-", "t": "-", "g": "--.", "o": "---", "d": "-..", "r": ".-.", "u": "..-"}
WORDS = ("what", "hath", "god", "wrought")


def road(t):
    """Where the wire goes: up and round, from the key at the bottom to the sounder at the top."""
    f = -2.95 + 8.9 * t
    y = -470 + 900 * t
    r = 930 - 250 * abs(2 * t - 1) ** 3
    return np.array([math.cos(f) * r, y, math.sin(f) * r])


def message(w):
    """The first thing that he sent."""
    marks = []
    for word in WORDS:
        for ch in word:
            marks += [(1 if c == "." else 3) for c in CODE[ch]] + [-2]
        marks += [-3]
    total = sum(abs(m) + 1 for m in marks)
    n = 460
    P = [road(k / n) for k in range(n + 1)]
    for k in range(n):
        u = P[k + 1] - P[k]
        for e in (-1, 1):
            w.part = "wire"
            w.plate((P[k] + P[k + 1]) / 2 + UP * 62 * e, UP, u, (12, 12, np.linalg.norm(u) - 1), W.BLUE)
    at = 0
    for m in marks:
        if m > 0:
            for j in range(m * 2):
                a, b = road((at + 0.5 * j + 0.06) / total), road((at + 0.5 * j + 0.5) / total)
                c = (a + b) / 2
                o = W.unit([c[0], 0, c[2]])
                w.part = "say"
                w.plate(c, o, b - a, (62 if m > 1 else 76, 24, np.linalg.norm(b - a)), SAY)
        at += abs(m) + 1


def poles(w):
    for i in range(17):
        t = (i + 0.5) / 17
        p = road(t)
        o = W.unit([p[0], 0, p[2]])
        s = np.cross(UP, o)
        for k in range(9):
            q = p + o * 34 + UP * (105 - 40 * k)
            if fits(q, 450, 1165):
                w.part = "pole"
                w.plate(q, o, UP, (27, 27, 38), IRON)
        for e in (-1, 1):
            q = p + o * 34 + UP * 82 + s * 0 + UP * 0
            w.part = "pole"
            w.plate(q + s * 42 * e, o, s, (22, 22, 54), IRON)
            for k in range(6):
                g = math.tau * k / 6
                a = o * math.cos(g) + s * math.sin(g)
                w.part = "cup"
                w.plate(q + s * 58 * e + UP * 28 + a * 13, a, UP, (13, 9, 26), W.BLUE)


def bar(w, a, b, wide, deep, up, dom, part, step=40):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(1, round(np.linalg.norm(b - a) / step))
    s = W.unit(np.cross(up, b - a))
    m = max(1, round(wide / 44))
    for i in range(n):
        for j in range(m):
            for e in (-1, 1):
                w.part = part
                w.plate(a + (b - a) * (i + 0.5) / n + s * wide * ((j + 0.5) / m - 0.5) + W.unit(up) * e * (deep / 2 - 6), W.unit(up) * e, b - a, (wide / m - 3, 12, np.linalg.norm(b - a) / n - 3), dom)
        for e in (-1, 1):
            w.part = part
            w.plate(a + (b - a) * (i + 0.5) / n + s * e * (wide / 2 + 3), s * e, b - a, (max(12, deep - 4), 10, np.linalg.norm(b - a) / n - 3), W.BLUE if dom != W.BLUE else dom)


def disc(w, c, n, r, h, dom, part):
    a, b = W.tangent_pair(n)
    n = W.unit(n)
    k = int(math.tau * r / 34)
    for i in range(k):
        g = math.tau * i / k
        o = a * math.cos(g) + b * math.sin(g)
        w.part = part
        w.plate(c + o * r, o, n, (math.tau * r / k - 2, 13, h), dom)
        w.plate(c + o * r * 0.62 + n * h * 0.5, n, o, (math.tau * r * 0.6 / k, 13, r * 0.66), dom)


def key(w):
    """The key: a sprung brass arm with a knob to put your finger on."""
    c = np.array([0.0, -850.0, -230.0])
    x = W.unit([1.0, 0, 0.16])
    z = np.cross(x, UP)
    bar(w, c - x * 500, c + x * 500, 400, 40, UP, W.BLUE, "base")
    y = c + UP * 200
    bar(w, y - x * 540 - UP * 30, y + x * 480 + UP * 22, 88, 62, UP, BRASS, "arm")
    for e in (-1, 1):
        bar(w, c + z * 84 * e + UP * 26, c + z * 84 * e + UP * 280, 84, 30, z, IRON, "post")
    disc(w, y - x * 525 + UP * 52, UP, 124, 46, SAY, "knob")
    disc(w, y - x * 525 + UP * 6, UP, 56, 40, BRASS, "knob")
    for q, u in ((-290, 1), (290, 1)):
        disc(w, c + x * q + UP * 74, UP, 46, 90, BRASS, "arm")
    last = None
    for k in range(34):                                                      # the spring
        g = 0.75 * k
        p = c + x * 150 + UP * (36 + 3.6 * k) + (x * math.cos(g) + z * math.sin(g)) * 40
        if last is not None:
            w.part = "spring"
            w.plate((p + last) / 2, UP, p - last, (17, 13, np.linalg.norm(p - last)), W.BLUE)
        last = p


def sounder(w):
    """And the other end of it, two coils and a bit of iron that jumps."""
    c = np.array([40.0, 560.0, -120.0])
    x = W.unit([1.0, 0, 0.16])
    z = np.cross(x, UP)
    bar(w, c - x * 330, c + x * 330, 250, 30, UP, W.BLUE, "base")
    for e in (-1, 1):
        for m in range(9):
            for i in range(14):
                g = math.tau * i / 14
                o = x * math.cos(g) + z * math.sin(g)
                w.part = "coil"
                w.plate(c - x * 110 + z * 66 * e + UP * (32 + 21 * m) + o * 52, o, np.cross(UP, o), (17, 15, 23), IRON if m % 4 else W.BLUE)
    a = c + UP * 262
    bar(w, a - x * 250 - UP * 14, a + x * 250 + UP * 20, 58, 36, UP, BRASS, "arm")
    bar(w, c + x * 210 + UP * 20, c + x * 210 + UP * 238, 90, 26, x, BRASS, "post")
    for m in range(4):                                                       # click
        r = 84 + 46 * m
        for i in range(-3, 4):
            g = 0.24 * i
            o = -x * math.cos(g) + UP * math.sin(g)
            p = a - x * 250 + o * r
            if fits(p, 450, 1165):
                w.part = "say"
                w.plate(p, o, np.cross(z, o), (34, 11, r * 0.22), SAY)


def build(w):
    key(w)
    sounder(w)
    message(w)
    poles(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "knob", "arm", "spring", "post", "coil", "base", "say", "cup", "wire", "pole")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 200, -1165], [0, 0, 0], 114),
    "key": eye([-330, -430, -1080], [-40, -700, -140], 88),
    "sounder": eye([-420, 780, -860], [40, 660, -120], 88),
    "wire": eye([1040, 200, 420], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Almosthamlet", "membrane": "Mobiles", "cytoplasm": ("Waiting", "layers"), "sky": "Attheplugend"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
