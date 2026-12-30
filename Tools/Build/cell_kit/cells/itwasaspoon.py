"""It was a spoon when she picked it up, and nobody has done anything to it but be warm.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasaspoon"
SEED = 2787
NAME = "It Was a Spoon When I Gave It to You"
DESCRIPTION = "It is a proper metal. It is shiny, and it rings if you drop it, and it is a spoon. She has only been holding it. Everybody in there stands in a row, with their hands on the ones next to them, and they are all shivering, because everything does. The warmer it gets the more they shiver. There is a moment when somebody lets go, and the one next to that has got nothing to hold on to, and it goes all along the row. They are the same people. There are just as many of them. But they can walk past each other now, and it has gone through her fingers. It only wants thirty degrees, and a hand is thirty-seven. He is keeping his face very straight, and he has got another one for the tea."
SUBJECT = "Gallium melting in a warm hand, a metal crystal lattice coming apart into a liquid, melting point, atoms."
ORIGIN = {
    "maker": "her hand, which was only warm",
    "today": "it is going through her fingers",
    "needs": "a cold plate, and it will be a lump",
}
HAND, ROW, LOOSE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def hand(w0):
    """Her hand, held out flat, with a dip in it. Fingers off to the left, thumb in front."""
    class Turned:
        part = ""

        def plate(self, p, n, a, size, dom):
            w0.part = self.part
            g = lambda v: np.array([-v[2], v[1], v[0]], float)
            w0.plate(g(p), g(n), g(a), size, dom)
        def ring(self, p, n, *rest, **more):
            w0.part = self.part
            radius, wide, _, *rest = rest
            w0.ring(np.array([-p[2], p[1], p[0]], float), np.array([-n[2], n[1], n[0]], float), radius, wide, 3, *rest, **more)
    w = Turned()
    for i in range(-6, 7):
        for j in range(-6, 7):
            x, z = 62.0 * i, 62.0 * j
            if (abs(x) / 400) ** 3 + (abs(z) / 400) ** 3 > 1:
                continue
            y = -640 + 150 * ((x / 400) ** 2 + (z / 400) ** 2)
            n = W.unit([-300 * x / 160000, 1, -300 * z / 160000])
            crease = abs(z + 0.35 * x - 90) < 26 or abs(z - 0.5 * x + 150) < 26
            for lay in (0, 1):
                w.part = "palm"
                w.plate(np.array([x, y, z]) - n * 74 * lay, n if lay == 0 else -n, [0, 0, 1], (58, 4, 58), W.BLUE if crease and not lay else HAND)
    ends = []
    for k in range(4):                                                       # four fingers, round the back
        x = -330 + 215 * k
        long = (1.0, 1.16, 1.10, 0.92)[k]
        pts = [np.array([x * 0.90, -560.0, 400.0]), np.array([x * 1.05, -470.0, 620.0 * (0.6 + 0.4 * long)]), np.array([x * 1.18, -230.0, 760.0 * (0.6 + 0.4 * long)]), np.array([x * 1.24, 60.0 * long, 760.0 * (0.62 + 0.38 * long)]), np.array([x * 1.20, 300.0 * long, 640.0])]
        w.part = "finger"
        T.limb(w, pts, 84, HAND, 40, lambda t: 1 - 0.28 * t)
        ends.append(pts[-1])
        tip = pts[-1]
        for a in range(-1, 2):
            for b in range(2):
                w.part = "nail"
                w.plate(tip + np.array([26.0 * a, -20 - 34 * b, 74.0]), [0.2 * a, 0.1, 1], UP, (25, 13, 32), W.BLUE)
    w.part = "finger"
    T.limb(w, [np.array([-400.0, -600, -170]), np.array([-620.0, -470, -230]), np.array([-740.0, -330, -190]), np.array([-740.0, -170, -110])], 86, HAND, 42, lambda t: 1 - 0.25 * t)
    T.limb(w, [np.array([0.0, -700, -370]), np.array([30.0, -790, -560]), np.array([70.0, -850, -720])], 215, HAND, 54, lambda t: 1 - 0.12 * t)


def spoon(w):
    """The spoon. This end of it is still a spoon: everybody in rows, holding hands. The other end is not."""
    rng = np.random.default_rng(29)
    a = np.array([-640.0, 800.0, -330.0])
    b = np.array([430.0, 560.0, -300.0])
    u = W.unit(b - a)
    n = W.unit(np.cross(u, [0, 0, 1.0]))
    n = n if n[1] > 0 else -n
    s = np.cross(u, n)
    long = np.linalg.norm(b - a)
    step = 88.0
    rows = {}
    for i in range(int(long / step) + 1):
        t = i * step / long
        half = 1 if t < 0.52 else 2 if t < 0.64 else 3 if t < 0.9 else 2
        for j in range(-half, half + 1):
            for k in range(2):
                heat = max(0.0, (t - 0.40) / 0.60)
                p = a + u * step * i + s * step * j + n * step * k - n * (54 * heat * (1 - (j / 3.6) ** 2) if t > 0.6 else 0)
                p = p + rng.normal(size=3) * 46 * heat ** 1.4 - UP * 250 * max(0.0, heat - 0.55) ** 1.5
                if not fits(p, 500, 1130):
                    continue
                rows[i, j, k] = p, heat
    for (i, j, k), (p, heat) in rows.items():
        dom = ROW if heat < 0.36 + 0.10 * rng.normal() else LOOSE
        for q in W.fibonacci(16):
            w.part = "atom"
            w.plate(p + q * 29, q, W.tangent_pair(q)[0], (24, 18, 24), dom)
        for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):                          # hands
            o = rows.get((i + v[0], j + v[1], k + v[2]))
            if o and np.linalg.norm(o[0] - p) < 104 and heat < 0.55:
                d = W.unit(o[0] - p)
                w.part = "hands"
                w.plate((p + o[0]) / 2, W.tangent_pair(d)[0], d, (13, 11, np.linalg.norm(o[0] - p) - 66), W.BLUE)


def drip(w):
    """What has let go: down the front, into the dip, and out between her fingers."""
    rng = np.random.default_rng(30)
    for lane, (x, z, turn) in enumerate(((420, -330, 0.0), (520, -160, 0.7), (330, -430, 1.7))):
        last = None
        for k in range(38):
            t = k / 37
            p = np.array([x + 40 * math.sin(2.2 * t + turn) - 190 * t ** 2, 450 - 930 * t, z + 0 * t])
            d = math.hypot(p[0], p[2])
            if np.linalg.norm(p) < 500:
                p = p * 500 / np.linalg.norm(p)
            r = 20 + 13 * abs(math.sin(4.2 * t + turn)) + 18 * t ** 3
            for i in range(7):
                g = math.tau * i / 7 + 0.4 * k
                o = np.array([math.cos(g), 0, math.sin(g)])
                w.part = "drip"
                w.plate(p + o * r, o, UP, (r * 0.95, 11, 24), LOOSE if (k + i) % 6 else W.BLUE)
            last = p
    for m in range(6):                                                       # the pool
        r = 30 + 48 * m
        n = max(5, int(math.tau * r / 40))
        for i in range(n):
            g = math.tau * i / n
            o = np.array([math.cos(g), 0, math.sin(g)])
            p = o * r + np.array([60.0, -556 + 8 * math.cos(1.6 * m), -60.0])
            if fits(p, 455, 1100):
                w.part = "pool"
                w.plate(p, UP + 0.4 * math.sin(1.6 * m) * o, np.cross(UP, o), (44, 13, math.tau * r / n - 3), LOOSE if m % 3 else W.BLUE)
    for lane, x in enumerate((-215, 0, 215)):
        for k in range(9):
            p = np.array([x * 1.0, -600.0 - 46 * k, 440.0 + 6 * k])
            r = 27 if k % 3 == 2 else 13
            if not fits(p + UP * 0, 460, 1110):
                continue
            for q in W.fibonacci(12):
                w.part = "drip"
                w.plate(p + q * r, q, W.tangent_pair(q)[0], (r * 0.9, 9, r * 0.9), LOOSE)
    put = []
    for _ in range(3000):                                                    # and some who have got right away
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(600, 1040)
        if p[0] < 260 or p[1] > 380 or p[1] < -430 or p[2] > 500 or any(np.linalg.norm(p - q) < 150 for q in put):
            continue
        put.append(p)
        for q in W.fibonacci(16):
            w.part = "atom"
            w.plate(p + q * 29, q, W.tangent_pair(q)[0], (23, 12, 23), LOOSE)


def build(w):
    spoon(w)
    drip(w)
    hand(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "atom", "hands", "drip", "pool", "nail", "finger", "palm")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 240, -1160], [0, -20, 0], 114),
    "spoon": eye([-200, 780, -1040], [-100, 640, -300], 92),
    "hand": eye([-560, 380, -900], [60, -420, 160], 104),
    "above": eye([360, 1060, -360], [0, -100, 0], 106),
}
PARTS = {"nucleus": "Isthistheone", "membrane": "Itisquitesafe", "cytoplasm": ("Snowflake", "layers"), "sky": "Teapots"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
