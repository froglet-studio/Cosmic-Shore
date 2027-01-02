"""An egg let go: the ripe follicle on the ovary opening like a volcano, a cloud of small cells like a dandelion round the egg, and the fringed end of the tube reaching over it like a hand with too many fingers.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "everyoneout"
SEED = 2629
NAME = "Up, Up, Not Yet, Now"
DESCRIPTION = "One of them has been chosen, out of about a thousand that started, and nobody knows who does the choosing. It has been getting ready for months. Today the wall over it got thin, and then there was a small hole, and out it came, slowly, it takes a quarter of an hour, in a cloud of its own friends. There is nothing joining the one place to the other. There is only a hand, with a great many fingers, that has come over and is feeling about."
ORIGIN = {
    "maker": "a small almond that has kept its best things since before it was born",
    "today": "the quarter of an hour that it takes, once a month",
    "needs": "one wall to get thin, and a hand that knows roughly where to be",
}
CLOUD, WALL, HAND = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
DOWN = W.unit([-0.42, -0.86, -0.12])                                         # where it has come from
OVER = W.unit([0.52, 0.80, 0.10])                                            # where the hand is


def cloud(w):
    """The friends: rays of small cells standing out all round the core, trailing back towards the hole it came by."""
    for i, d in enumerate(W.fibonacci(150)):
        back = max(0.0, float(d @ DOWN))
        long = 92 + 46 * ((i * 0.7549) % 1) + 190 * back ** 2.4
        if d @ OVER > 0.93:
            continue
        a, b = W.tangent_pair(d)
        bend = DOWN * 0.45 + a * 0.12 * math.sin(i) + b * 0.12 * math.cos(i * 1.7)
        k = max(3, int(long / 40))
        for j in range(k):
            t = (j + 0.6) / k
            p = d * (446 + long * t) + bend * long * t * t
            if not 440 < np.linalg.norm(p) < 760:
                continue
            w.part = "cloud"
            s = 27 - 8 * t
            w.plate(p, a, d + bend * t, (s, s * 0.72, 32), CLOUD if (i + j) % 6 else W.BLUE)
    for i, d in enumerate(W.fibonacci(190)):                                 # the clear coat between them and it
        if d @ OVER < 0.93:
            w.part = "coat"
            w.plate(d * 436, d, W.tangent_pair(d)[0], (30, 8, 62), W.BLUE)


def almond(w):
    """The ovary underneath, in section at the front: a rough skin, the emptied room with its torn rim, and the others still waiting."""
    c = DOWN * 1010 + np.array([60, -120, 90])
    size = np.array([760, 430, 520])
    mouth = DOWN * 640
    for i, d in enumerate(W.fibonacci(620)):
        p = c + d * size * (1 + 0.025 * math.sin(i * 2.7))
        n = W.unit(d / size)
        if not 520 < np.linalg.norm(p) < 1118 or np.linalg.norm(p - mouth) < 190:
            continue
        w.part = "skin"
        w.plate(p, n, W.tangent_pair(n)[0], (62, 19, 62), WALL if i % 8 else W.BLUE)
    a, b = W.tangent_pair(DOWN)
    for j in range(5):                                                       # the torn rim, opened outward like a crater
        r = 128 + 27 * j
        n = int(math.tau * r / 46)
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(f) + b * math.sin(f)
            rag = 24 * math.sin(f * 5) + 13 * math.sin(f * 9 + 1)
            p = DOWN * (590 + 0.55 * (r - 128) + 0.0022 * (r - 128) ** 2 - rag * (1 - j / 5)) + o * r
            w.part = "rim"
            w.plate(p, DOWN * -1 + o * 0.7, o, (math.tau * r / n * 0.93, 17, 34), W.BLUE if j == 0 else WALL)
    for j in range(4):                                                       # the empty room behind it, folding in
        r = 132 + 22 * math.sin(j * 1.1)
        n = 17
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(f) + b * math.sin(f)
            p = DOWN * (640 + 58 * j) + o * (r + 14 * math.sin(f * 4 + j))
            if np.linalg.norm(p) < 1120:
                w.part = "room"
                w.plate(p, o, DOWN, (math.tau * r / n * 0.92, 14, 54), HAND if (i + j) % 5 == 0 else WALL)
    for i in range(9):                                                       # the ones that are waiting: small round rooms, each with somebody in it
        m = np.array([[-900, -470, -330], [-760, -700, -420], [-560, -800, -470], [-330, -830, -500], [-110, -820, -540], [100, -760, -560], [-860, -590, 60], [-650, -430, -640], [-240, -640, -650]][i], float)
        r = 48 + 26 * ((i * 0.7549) % 1)
        if not 480 < np.linalg.norm(m) < 1085:
            continue
        for q in W.fibonacci(26):
            if q[2] < -0.55:
                continue
            w.part = "waiting"
            w.plate(m + q * r, q, W.tangent_pair(q)[0], (r * 0.62, 11, r * 0.62), WALL)
        for q in W.fibonacci(8):
            w.part = "waiting"
            w.plate(m + q * r * 0.36, q, W.tangent_pair(q)[0], (r * 0.36, 9, r * 0.36), HAND)


def hand(w):
    """The end of the tube: a trumpet coming in from above on the right, with a fringe of long soft fingers, one longer than the rest."""
    a, b = W.tangent_pair(OVER)
    if b @ UP < 0:
        b = -b
    def mid(t):
        return OVER * (830 + 230 * t) + np.array([170, -70, 140]) * t * t * 1.4
    for j in range(9):
        t = j / 8
        r = 250 * (1 - t) ** 1.5 + 74
        n = max(9, int(math.tau * r / 58))
        for i in range(n):
            f = math.tau * (i + 0.5 * (j % 2)) / n
            o = a * math.cos(f) + b * math.sin(f)
            p = mid(t) + o * r * (1 + 0.10 * math.sin(f * 6))
            if np.linalg.norm(p) < 1135:
                w.part = "trumpet"
                w.plate(p, o + OVER * 0.5 * (1 - t), OVER - o * 0.8 * (1 - t), (math.tau * r / n * 0.93, 15, 44), HAND if (i + j) % 7 else W.BLUE)
    for i in range(17):
        f = math.tau * i / 17 + 0.1
        o = a * math.cos(f) + b * math.sin(f)
        long = 380 + 90 * math.sin(i * 2.3) + (330 if i == 11 else 0)
        s = np.cross(OVER, o)
        pts = []
        for t in np.linspace(0, 1, 15):
            q = mid(0) + o * (262 + 150 * math.sin(t * 1.9)) - OVER * (long * t) + s * 44 * math.sin(t * 6 + i)
            if np.linalg.norm(q) < 640:
                q = W.unit(q) * 640
            pts.append(q)
        w.part = "fingers"
        for e in (-1, 0, 1):
            w.rod([q + s * e * (30 - 22 * k / 14) + W.unit(q) * (12 if e else 0) for k, q in enumerate(pts) if np.linalg.norm(q) < 1130], 27 if e == 0 else 17, 13, 36, HAND if e else W.BLUE if i % 4 == 0 else HAND)


def build(w):
    cloud(w)
    almond(w)
    hand(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "fingers", "rim", "trumpet", "cloud", "waiting", "room", "skin", "coat")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-130, 60, -1160], [-20, 0, 0], 106),
    "hand": eye([-420, 830, -640], [200, 560, 40], 98),
    "hole": eye([-900, 60, -560], [-250, -500, -60], 98),
    "along": eye([900, -250, -620], [0, 60, 0], 102),
}
PARTS = {"nucleus": "Allthetens", "membrane": "Allthewayup", "cytoplasm": ("Hatchery", "streams"), "sky": "Cygnets"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Mass", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 3), ("Moth", "Space", 4), ("Hare", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
