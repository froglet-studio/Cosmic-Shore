"""A salad spinner going round: a slotted basket, leaves thrown flat against its side, a gear train in the lid, and the water leaving in straight lines.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "stillwet"
SEED = 1997
NAME = "One More Go, It Is Still Wet"
DESCRIPTION = "It was dry about two minutes ago. Everybody knows that it was. But it has got a cord, and you pull it, and it hums, and when you let go it goes the other way, and there is a person of forty-six in this kitchen who has been told that dinner is ready. The core is in the middle, where it is calm. All the leaves have gone to the outside and lain down flat. The water is not going round at all. It only looks that way from in here. It goes in a straight line, out of the slots, the second that it is let go. Get in with the leaves and go round. There was a caterpillar. He is having the time of his life. One more go."
ORIGIN = {
    "maker": "a person who was only asked to wash the lettuce",
    "today": "the pasta has been on the table for some time",
    "needs": "a road that goes round, and a straight one off it at every slot",
}
LEAF, BASKET, WATER = W.TEAMS
AX = W.unit([0.20, 0.86, 0.47])
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
if T[2] < 0:
    T = -T
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=448, hi=1130):
    return lo < np.linalg.norm(p) < hi


def basket(w):
    """The basket: upright bars with a gap at every one, three hoops, and a floor of rings below the core."""
    for j in range(48):
        a = math.tau * j / 48
        for i in range(8):
            h = -350 + 88 * i
            r = 770 + 0.10 * (h + 350)
            p = at(a, r, h)
            if ok(p) and not (h > -60 and math.cos(a) > 0.62):               # lower in front, to see in over the edge
                w.part = "bar"
                w.plate(p, at(a, 1.0), AX, (44, 12, 83), W.BLUE if j % 6 == 0 else BASKET)
    for h, r in ((-400, 765), (-90, 800), (320, 842)):
        for j in range(60):
            a = math.tau * (j + 0.5) / 60
            p = at(a, r + 12, h)
            if ok(p) and not (h > 0 and math.cos(a) > 0.62):
                w.part = "hoop"
                w.plate(p, at(a, 1.0), np.cross(AX, at(a, 1.0)), (46, 16, math.tau * r / 60 * 0.94), W.BLUE)
    for i in range(7):
        r = 90 + 108 * i
        m = max(8, int(math.tau * r / 82))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = at(a, r, -520 + 0.00020 * r * r)
            if ok(p):
                w.part = "floor"
                w.plate(p, AX, np.cross(AX, at(a, 1.0)), (62, 11, math.tau * r / m * 0.80), BASKET if i % 2 else W.BLUE)


def leaves(w):
    """Leaves pressed to the inside of the basket: each a wide curled sheet with a pale rib and a frilled edge, all leaning back from the turn."""
    rng = np.random.default_rng(SEED)
    for k in range(13):
        a0 = math.tau * (k + 0.5) / 13 + rng.normal() * 0.05
        h0 = -110 + 190 * math.sin(k * 2.1)
        if math.cos(a0) > 0.86:
            h0 = min(h0, -210)
        turn = 0.55 + rng.normal() * 0.35
        big = rng.uniform(1.05, 1.4)
        for i in range(-4, 6):
            for j in range(-3, 4):
                t = (i + 4) / 9
                wide = 0.62 + 0.75 * math.sin(math.pi * min(1.0, 0.18 + 0.80 * t))
                x, y = i * 46 * big, j * 40 * big * wide
                edge = abs(j) / 3
                ru = 34 * edge ** 2 * math.sin(i * 1.9 + j) + 60 * edge ** 2 + 16 * max(0, i) * 0.8
                c, s = math.cos(turn), math.sin(turn)
                u, v = x * c - y * s, x * s + y * c
                r = 706 - ru
                p = at(a0 + u / 720, r, h0 + v)
                if not ok(p):
                    continue
                gx = W.unit((at(a0 + (u + 5 * c) / 720, r, h0 + v + 5 * s) - at(a0 + (u - 5 * c) / 720, r, h0 + v - 5 * s)))
                n = W.unit(at(a0 + u / 720, 1.0) + rng.normal(size=3) * 0.05 + (AX * c - gx * s) * 0.6 * edge * (1 if j > 0 else -1) * -0.6)
                w.part = "leaf"
                w.plate(p, n, gx, (40 * big * wide * 0.93, 9, 43 * big), W.BLUE if j == 0 else LEAF)


def drops(w):
    """The water: streaks leaving each slot in a straight line along the way it was going, longer and thinner the further they are."""
    rng = np.random.default_rng(SEED + 1)
    for k in range(330):
        a = math.tau * (int(rng.integers(0, 48)) + 0.5) / 48
        h = rng.uniform(-380, 330)
        r0 = 792 + 0.10 * (h + 350)
        g = W.unit(np.cross(AX, at(a, 1.0)) + at(a, 0.12))
        t = rng.uniform(20, 900) * rng.random() ** 0.5
        p = at(a, r0, h) + g * t - UP * 0.00012 * t * t
        if ok(p, 700, 1115) and not (p[2] > 640 and np.linalg.norm(p[:2]) < 520):
            z = 34 + 0.10 * t
            w.part = "drop"
            w.plate(p, W.tangent_pair(g)[0], g, (20, 14, z), WATER if k % 5 else W.BLUE)


def lid(w):
    """The works in the lid, tipped back and up out of the way: a big toothed ring, three small wheels inside it, and the cord."""
    def wheel(c, r, teeth, colour, rim=54):
        m = teeth
        for j in range(m):
            f = math.tau * j / m
            d = S * math.sin(f) + T * math.cos(f)
            e = np.cross(AX, d)
            for q, (rr, u, v) in enumerate(((r - rim / 2, math.tau * (r - rim / 2) / m * 0.92, rim), (r + 17, math.tau * r / m * 0.5, 30))):
                p = c + d * rr
                if ok(p):
                    w.part = "gear"
                    w.plate(p, AX, d, (u, 24, v), W.BLUE if q == 0 and j % 4 == 0 else colour)
    c = AX * 640
    m = 44
    for j in range(m):
        f = math.tau * j / m
        for q, (rr, u, v) in enumerate(((470, math.tau * 470 / m * 0.93, 60), (422, math.tau * 422 / m * 0.5, 30))):
            p = c + at(f, rr)
            if ok(p):
                w.part = "gear"
                w.plate(p, AX, at(f, 1.0), (u, 24, v), WATER if q or j % 4 else W.BLUE)
    wheel(c, 110, 12, WATER)
    for k in range(3):
        wheel(c + at(math.tau * k / 3 + 0.4, 262), 122, 13, WATER)
    last = None
    for t in np.linspace(0, 1, 34):
        q = c + at(2.0 + 0.25 * t, 480 + 380 * t, 30 + 60 * math.sin(4 * t)) - UP * 220 * t * t
        if last is not None:
            p, d = (q + last) / 2, q - last
            if ok(p):
                w.part = "cord"
                g = W.unit(d)
                w.plate(p, W.tangent_pair(g)[0], g, (24, 20, np.linalg.norm(d) * 0.92), BASKET)
        last = q


def build(w):
    leaves(w)
    basket(w)
    lid(w)
    drops(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "leaf", "gear", "bar", "cord", "hoop", "floor", "drop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([260, 560, 900], [0, -90, -40], 108),
    "in": eye([-420, 330, 860], [120, -60, 0], 104),
    "leaves": eye(at(0.25, 560, 380), at(2.4, 600, -80), 106),
    "drops": eye([-1000, -120, 460], [-200, 0, 0], 108),
}
PARTS = {"nucleus": "Itkeepstherainoff", "membrane": "Restaurant", "cytoplasm": ("Bubbles", "layers"), "sky": "Veil"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Ladybird", "Charge", 4), ("Hare", "Time", 2), ("Isopod", "Mass", 3), ("Swift", "Space", 4))]
HIVES = []
