"""Everybody who was ill had been to the same place.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "takethehandleoff"
SEED = 2840
NAME = "He Took the Handle Off the Pump"
DESCRIPTION = "They said that it was the smell. They all did, and there certainly was one. People were ill in every house, and they burned tar in the road, and kept their windows shut. There was a doctor who did not think it was the smell. He went round and knocked. He asked them what they had to drink. He had a map of the streets, and every time that somebody had died he drew a little black line on it at their door, and he piled them up, and they stood round the one pump like people waiting for a bus. There were two that did not fit. One was an old lady miles off, and she had the water sent to her in a bottle because she liked the taste. And nobody at the brewery had it at all. They only drank beer. So he went to a meeting and asked if he could have the handle off. They did not believe him, but they let him have it. There is a pub there now, with his name on. He never touched a drop."
SUBJECT = "John Snow and the Broad Street pump, cholera outbreak in Soho 1854, dot map of deaths, epidemiology, miasma theory, pump handle removed, contaminated well"
ORIGIN = {
    "maker": "a doctor who did not think that it was the smell",
    "today": "he has asked if he may have the handle",
    "needs": "everybody to drink beer for a week",
}
HOUSE, MARK, PUMP = W.TEAMS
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
FLOOR = -430.0
SPOT = np.array([0.0, FLOOR, -745.0])           # where the pump is


def house(w, c, o, dom, wide, storeys):
    """One of a row. o is the way that its front door looks."""
    s = np.cross(UP, o)
    for y in range(storeys):
        for x in (-1, 0, 1):
            p = c + UP * (34 + 62 * y) + s * wide / 3 * x
            hole = x == 0 and y == 0
            if fits(p, 455, 1165):
                w.part = "house"
                w.plate(p, o, UP, (wide / 3 * 0.95, 7, 59), W.BLUE if hole or (y + x) % 2 else dom)
                if not hole:
                    w.part = "window"
                    w.plate(p + o * 14, o, UP, (17, 11, 29), MARK if (x + y) % 2 else W.BLUE)
        for e in (-1, 1):
            p = c + UP * (34 + 62 * y) + s * wide / 2 * e - o * 45
            if fits(p, 455, 1165):
                w.part = "house"
                w.plate(p, s, UP, (68, 7, 59), W.BLUE if y % 2 else dom)
    top = 62 * storeys + 12
    for e in (-1, 1):
        for x in (-1, 0, 1):
            p = c + UP * (top + 22) - o * (45 + 32 * e) + s * wide / 3 * x
            if fits(p, 455, 1165):
                w.part = "roof"
                w.plate(p, UP * 0.8 - o * e * 0.62, s, (72, 8, wide / 3 * 0.95), W.BLUE if x else PUMP)
    p = c + UP * (top + 66) - o * 45 + s * wide * 0.3
    if fits(p, 455, 1165):
        w.part = "roof"
        w.plate(p, o, UP, (24, 24, 58), PUMP)


def build(w):
    rng = np.random.default_rng(1854)
    door = []
    for r, face, n, storeys in ((560, 1, 17, 3), (905, -1, 27, 2)):          # one street, right round, with a house on either side
        for i in range(n):
            g = -math.pi / 2 + math.tau * (i + 0.5) / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            if face < 0 and abs(i + 0.5 - n * (i >= n / 2)) < 2.4:           # a gap in the front row, to see in by
                continue
            c = o * r + UP * FLOOR
            house(w, c, o * face, HOUSE, math.tau * r / n * 0.9, storeys + (rng.random() < 0.3))
            door.append((c + o * face * 34, o * face, np.cross(UP, o)))
    total = 0
    for c, o, s in door:                                                     # one line for everybody, laid down at their own door
        far = np.linalg.norm(c - SPOT)
        n = max(0, round(17 * math.exp(-(far / 640) ** 1.6) + rng.uniform(-0.8, 0.8)))
        for m in range(n):
            p = c + o * (12 + 14 * (m // 6)) + UP * (12 + 17 * (m % 6))
            if fits(p, 455, 1165):
                total += 1
                w.part = "line"
                w.plate(p, UP, s, (13, 14, 74), MARK)
    assert total > 100
    for m in range(8):                                                       # the pump
        r = 50 if m < 6 else 42
        for k in range(12):
            g = math.tau * (k + 0.5 * (m % 2)) / 12
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "pump"
            w.plate(SPOT + UP * (22 + 41 * m) + o * r, o, UP, (math.tau * r / 12 * 0.94, 13, 38), W.BLUE if m in (2, 6) else PUMP)
    for m in range(3):
        for k in range(12 - 3 * m):
            g = math.tau * k / (12 - 3 * m)
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.part = "pump"
            w.plate(SPOT + UP * (348 + 22 * m) + o * (48 - 17 * m), o + UP * 0.9, np.cross(UP, o), (30, 12, 24), PUMP)
    for m in range(4):                                                       # the spout, and what is coming out of it
        w.part = "pump"
        w.plate(SPOT + UP * (214 - 5 * m * m) + np.array([0, 0, -1.0]) * (62 + 25 * m), UP, Z, (30, 26, 27), PUMP if m < 3 else W.BLUE)
    for m in range(6):
        w.part = "water"
        w.plate(SPOT + UP * (146 - 27 * m) - Z * (146 + 1.5 * m), Z, UP, (15, 12, 24), W.BLUE if m % 2 else MARK)
    c = SPOT + X * 178 + UP * 4                                              # him, with the handle
    f = W.unit(np.array([-0.45, 0, -0.9]))
    man(w, c, UP, f, PUMP, 1.6, ((0.9, 1.0), (0.4, -0.4)), hat=PUMP, part="man")
    s = np.cross(UP, f)
    a = c + (f * 62 + UP * 206 - s * 44) * 1.6
    for m in range(7):
        q = a + (UP * 0.85 - s * 0.5) * (30 * m - 40) + f * 6 * math.sin(m)
        w.part = "handle"
        w.plate(q, f, UP * 0.85 - s * 0.5, (22 if m else 40, 20, 28), PUMP if m % 3 else W.BLUE)
    for i, x in enumerate((-190.0, -290.0, -380.0)):                         # and people who have come with a jug
        man(w, SPOT + X * x + UP * 4 + Z * (30 * i), UP, W.unit(np.array([0.8, 0, -0.55])), (HOUSE, MARK, HOUSE)[i], (1.4, 1.1, 1.35)[i], ((0.7, 0.0), (0.7, 0.0)), part="queue")
        w.part = "jug"
        for k in range(7):
            g = math.tau * k / 7
            o = np.array([math.cos(g), 0, math.sin(g)])
            w.plate(SPOT + X * (x + 78) + Z * (30 * i - 52) + UP * (168, 128, 160)[i] + o * 21, o, UP, (18, 10, 44), W.BLUE)
    for i in range(330):                                                     # the street, in cobbles
        r = 640 + 215 * ((i * 0.7549) % 1)
        g = i * W.GOLDEN
        p = np.array([r * math.cos(g), FLOOR - 12, r * math.sin(g)])
        w.part = "cobble"
        w.plate(p, UP, [math.cos(g), 0, math.sin(g)], (31, 10, 25), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "pump", "man", "handle", "queue", "jug", "water", "line", "window", "house", "roof", "cobble")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1160], [0, -80, 0], 118),
    "pump": eye([-40, -160, -1140], [20, -260, -700], 92),
    "street": eye([700, -250, -200], [620, -340, 500], 104),
    "above": eye([100, 1040, -480], [0, -200, 0], 108),
}
PARTS = {"nucleus": "Falseteeth", "membrane": "CityLights", "cytoplasm": ("Drop", "even"), "sky": "Horizon"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
